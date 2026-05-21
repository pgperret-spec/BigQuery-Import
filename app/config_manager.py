from __future__ import annotations

from pathlib import Path
from typing import Optional

import yaml

from app.models import AppConfig, ImportMode, ObjectConfig, SFTPConfig, SourceConfig, SourceType
from app.utils import sanitize_bq_name


class ConfigManager:
    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self.data = yaml.safe_load(self.path.read_text()) if self.path.exists() else {}
        self.config = self._parse(self.data)

    def _parse(self, data: dict) -> AppConfig:
        source_data = data.get("source", {})
        source = SourceConfig(
            type=SourceType(source_data.get("type", "network")),
            network_path=source_data.get("network_path"),
            sftp=SFTPConfig(**source_data["sftp"]) if source_data.get("sftp") else None,
        )
        objects = [self._parse_object(o) for o in data.get("objects", [])]
        return AppConfig(
            source=source,
            objects=objects,
            log_file=data.get("log_file", "logs/pipeline.log"),
            log_level=data.get("log_level", "INFO"),
            auto_create_missing_object_config=data.get("auto_create_missing_object_config", True),
            bq_audit_table=data.get("bq_audit_table"),
        )

    def _parse_object(self, o: dict) -> ObjectConfig:
        return ObjectConfig(
            object_name=sanitize_bq_name(o["object_name"]),
            source_pattern=o.get("source_pattern", "*"),
            target_project=o["target_project"],
            target_dataset=o.get("target_dataset"),
            target_table=o.get("target_table"),
            primary_key_columns=o.get("primary_key_columns", []),
            import_mode=ImportMode(o.get("import_mode", "insert_new")),
            delimiter=o.get("delimiter", ","),
            header_row=o.get("header_row", True),
            encoding=o.get("encoding", "utf-8"),
            xml_row_element_path=o.get("xml_row_element_path", ".//record"),
            default_column_type=o.get("default_column_type", "STRING"),
            enabled=o.get("enabled", True),
        )

    def find_object_config(self, filename: str) -> Optional[ObjectConfig]:
        import fnmatch

        for obj in self.config.objects:
            if obj.enabled and fnmatch.fnmatch(filename, obj.source_pattern):
                return obj
        return None

    def add_default_object_config(self, object_name: str, file_pattern: str, target_project: str) -> ObjectConfig:
        obj = ObjectConfig(
            object_name=sanitize_bq_name(object_name),
            source_pattern=file_pattern,
            target_project=target_project,
        )
        self.config.objects.append(obj)
        self.data.setdefault("objects", []).append({
            "object_name": obj.object_name,
            "source_pattern": obj.source_pattern,
            "target_project": obj.target_project,
            "import_mode": obj.import_mode.value,
            "primary_key_columns": [],
            "default_column_type": "STRING",
            "enabled": True,
        })
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(yaml.safe_dump(self.data, sort_keys=False))
        return obj
