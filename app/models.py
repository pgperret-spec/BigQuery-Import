from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Literal, Optional


class ImportMode(str, Enum):
    INSERT_NEW = "insert_new"
    UPSERT = "upsert"
    PURGE_AND_INSERT = "purge_and_insert"


class SourceType(str, Enum):
    NETWORK = "network"
    SFTP = "sftp"


@dataclass
class SFTPConfig:
    host: str
    port: int = 22
    username: str = ""
    password: Optional[str] = None
    private_key_path: Optional[str] = None
    private_key_passphrase: Optional[str] = None
    remote_path: str = "/"
    file_pattern: str = "*"


@dataclass
class SourceConfig:
    type: SourceType
    network_path: Optional[str] = None
    sftp: Optional[SFTPConfig] = None


@dataclass
class ObjectConfig:
    object_name: str
    source_pattern: str
    target_project: str
    target_dataset: Optional[str] = None
    target_table: Optional[str] = None
    primary_key_columns: List[str] = field(default_factory=list)
    import_mode: ImportMode = ImportMode.INSERT_NEW
    delimiter: str = ","
    header_row: bool = True
    encoding: str = "utf-8"
    xml_row_element_path: str = ".//record"
    default_column_type: str = "STRING"
    enabled: bool = True


@dataclass
class AppConfig:
    source: SourceConfig
    objects: List[ObjectConfig]
    log_file: str = "logs/pipeline.log"
    log_level: str = "INFO"
    auto_create_missing_object_config: bool = True
    bq_audit_table: Optional[str] = None


@dataclass
class ImportAuditRecord:
    started_at: datetime
    source_file: str
    object_name: str
    target_project: str
    target_dataset: str
    target_table: str
    import_mode: str
    status: Literal["SUCCESS", "FAILED"] = "SUCCESS"
    finished_at: Optional[datetime] = None
    records_read: int = 0
    records_inserted: int = 0
    records_updated: int = 0
    dataset_created: bool = False
    table_created: bool = False
    schema_changes: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    stack_trace: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "started_at": self.started_at.isoformat(),
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
            "source_file": self.source_file,
            "object_name": self.object_name,
            "target_project": self.target_project,
            "target_dataset": self.target_dataset,
            "target_table": self.target_table,
            "import_mode": self.import_mode,
            "status": self.status,
            "records_read": self.records_read,
            "records_inserted": self.records_inserted,
            "records_updated": self.records_updated,
            "dataset_created": self.dataset_created,
            "table_created": self.table_created,
            "schema_changes": self.schema_changes,
            "errors": self.errors,
            "stack_trace": self.stack_trace,
        }
