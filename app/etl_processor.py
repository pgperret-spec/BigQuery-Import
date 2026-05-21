from __future__ import annotations

import traceback
from datetime import datetime
from pathlib import Path

import pandas as pd

from app.bigquery_manager import BigQueryManager
from app.config_manager import ConfigManager
from app.file_parser import parse_to_frames
from app.logger_manager import LoggerManager
from app.models import ImportAuditRecord, ImportMode
from app.schema_inference import infer_schema
from app.utils import dataset_name_from_filename, sanitize_bq_name, table_name_from_filename


class ETLProcessor:
    def __init__(self, cfg_mgr: ConfigManager, logger: LoggerManager, default_project: str) -> None:
        self.cfg_mgr = cfg_mgr
        self.logger = logger
        self.default_project = default_project

    def process_file(self, path: Path) -> ImportAuditRecord:
        obj_name = dataset_name_from_filename(path.name)
        obj = self.cfg_mgr.find_object_config(path.name)
        if obj is None and self.cfg_mgr.config.auto_create_missing_object_config:
            obj = self.cfg_mgr.add_default_object_config(obj_name, path.name, self.default_project)
        if obj is None:
            raise ValueError(f"No object config for {path.name}")

        dataset = sanitize_bq_name(obj.target_dataset or dataset_name_from_filename(path.name))
        table = sanitize_bq_name(obj.target_table or table_name_from_filename(path.name))
        audit = ImportAuditRecord(
            started_at=datetime.utcnow(),
            source_file=str(path),
            object_name=obj.object_name,
            target_project=obj.target_project,
            target_dataset=dataset,
            target_table=table,
            import_mode=obj.import_mode.value,
        )

        bq = BigQueryManager(obj.target_project)
        try:
            audit.dataset_created = bq.ensure_dataset(dataset)
            staging = f"{table}_staging"

            for idx, frame in enumerate(parse_to_frames(path, obj)):
                frame.columns = [sanitize_bq_name(c) for c in frame.columns]
                schema = infer_schema(frame)
                tc, added = bq.ensure_table(dataset, table, schema)
                audit.table_created = audit.table_created or tc
                audit.schema_changes.extend(added)
                bq.ensure_table(dataset, staging, schema)
                bq.load_dataframe(frame, dataset, staging, write_disposition="WRITE_TRUNCATE" if idx == 0 else "WRITE_APPEND")
                audit.records_read += len(frame)

            if obj.import_mode == ImportMode.PURGE_AND_INSERT:
                bq.query(f"TRUNCATE TABLE `{obj.target_project}.{dataset}.{table}`")
                bq.query(f"INSERT INTO `{obj.target_project}.{dataset}.{table}` SELECT * FROM `{obj.target_project}.{dataset}.{staging}`")
                audit.records_inserted = audit.records_read
            elif obj.primary_key_columns:
                merge = bq.build_merge_sql(
                    dataset, table, staging, [sanitize_bq_name(x) for x in obj.primary_key_columns], list(frame.columns), obj.import_mode == ImportMode.UPSERT
                )
                bq.query(merge)
                audit.records_inserted = audit.records_read
                audit.records_updated = -1 if obj.import_mode == ImportMode.UPSERT else 0
            else:
                bq.query(f"INSERT INTO `{obj.target_project}.{dataset}.{table}` SELECT * FROM `{obj.target_project}.{dataset}.{staging}`")
                audit.records_inserted = audit.records_read
                audit.errors.append("Primary key missing; used append fallback.")
        except Exception as exc:
            audit.status = "FAILED"
            audit.errors.append(str(exc))
            audit.stack_trace = traceback.format_exc()
            self.logger.error(f"Failed processing {path}: {exc}")
        finally:
            audit.finished_at = datetime.utcnow()
            self.logger.write_audit(audit)
        return audit
