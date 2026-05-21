from __future__ import annotations

import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from app.models import ImportAuditRecord


class LoggerManager:
    def __init__(self, log_file: str, level: str = "INFO") -> None:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger("bq_etl")
        self.logger.setLevel(level)
        self.logger.handlers.clear()
        handler = RotatingFileHandler(log_file, maxBytes=100 * 1024 * 1024, backupCount=5)
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        self.logger.addHandler(handler)

    def info(self, msg: str) -> None:
        self.logger.info(msg)

    def error(self, msg: str) -> None:
        self.logger.error(msg)

    def write_audit(self, record: ImportAuditRecord) -> None:
        self.logger.info("AUDIT %s", json.dumps(record.to_dict()))
