from __future__ import annotations

import argparse
import tempfile

from app.config_manager import ConfigManager
from app.etl_processor import ETLProcessor
from app.logger_manager import LoggerManager
from app.models import SourceType
from app.sftp_client import SFTPClient
from app.source_discovery import discover_network_files, filter_supported


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Configurable BigQuery ETL pipeline")
    p.add_argument("--config", required=True, help="Path to config.yaml")
    p.add_argument("--default-project", required=True, help="Fallback BigQuery project for auto-created objects")
    p.add_argument("--download-dir", default=tempfile.gettempdir(), help="Local temp dir for sFTP downloads")
    return p


def main() -> None:
    args = build_parser().parse_args()
    cfg_mgr = ConfigManager(args.config)
    logger = LoggerManager(cfg_mgr.config.log_file, cfg_mgr.config.log_level)
    etl = ETLProcessor(cfg_mgr, logger, args.default_project)

    if cfg_mgr.config.source.type == SourceType.NETWORK:
        files = discover_network_files(cfg_mgr.config.source.network_path or "")
    else:
        sftp_cfg = cfg_mgr.config.source.sftp
        if sftp_cfg is None:
            raise ValueError("sFTP source selected but sftp config is missing")
        files = filter_supported(SFTPClient(sftp_cfg).download_files(args.download_dir))

    for file_path in files:
        etl.process_file(file_path)


if __name__ == "__main__":
    main()
