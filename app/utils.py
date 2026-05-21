from __future__ import annotations

import re
from pathlib import Path


def sanitize_bq_name(name: str, max_len: int = 1024) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_]", "_", name.strip().lower())
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    if not cleaned:
        cleaned = "unnamed"
    if cleaned[0].isdigit():
        cleaned = f"n_{cleaned}"
    return cleaned[:max_len]


def dataset_name_from_filename(filename: str) -> str:
    stem = Path(filename).stem
    no_digits = re.sub(r"\d", "", stem)
    no_trailing = re.sub(r"_+$", "", no_digits)
    return sanitize_bq_name(no_trailing)


def table_name_from_filename(filename: str) -> str:
    return sanitize_bq_name(Path(filename).stem)
