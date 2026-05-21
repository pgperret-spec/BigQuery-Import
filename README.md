# BigQuery ETL Pipeline (XML/TXT/CSV)

Production-ready, configuration-driven ETL pipeline for importing XML, TXT, and CSV files from either network paths or sFTP into BigQuery.

## Features
- Source support: network share/local path and sFTP.
- Auto-discovery of `.xml`, `.txt`, `.csv` files.
- Dataset naming from filename: remove extension, remove all digits, remove trailing underscores, sanitize.
- Configuration-driven object behavior with auto-creation of missing object configs.
- Import modes: `insert_new`, `upsert`, `purge_and_insert`.
- Staging-table based merge/load logic.
- Auto dataset/table creation and additive schema evolution.
- Rotating local log file at 100MB.
- Structured audit records with failure stack traces.

## Project structure
- `app/main.py` CLI entry point.
- `app/config_manager.py` configuration loading and auto-object creation.
- `app/source_discovery.py` network/local file discovery.
- `app/sftp_client.py` sFTP downloader.
- `app/file_parser.py` CSV/TXT/XML parsers.
- `app/schema_inference.py` schema type inference.
- `app/bigquery_manager.py` BigQuery wrapper (datasets, tables, load, merge).
- `app/etl_processor.py` orchestration.
- `app/logger_manager.py` rotating logs + structured audit entries.

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Authentication
Use Google Application Default Credentials or service account path:
```bash
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
```

## Configuration
Use `config/config.yaml` as a template.

## Run
```bash
python -m app.main --config ./config/config.yaml --default-project your-gcp-project --download-dir ./tmp
```

## Example merge behavior
- `insert_new`: only `WHEN NOT MATCHED` branch is active.
- `upsert`: includes `WHEN MATCHED THEN UPDATE` plus `WHEN NOT MATCHED THEN INSERT`.
- `purge_and_insert`: truncate target then insert all from staging.

## Testing
```bash
pytest -q
```
