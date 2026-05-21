from __future__ import annotations

from pathlib import Path
from typing import List

SUPPORTED_EXTENSIONS = {".xml", ".txt", ".csv"}


def filter_supported(files: List[Path]) -> List[Path]:
    return [f for f in files if f.suffix.lower() in SUPPORTED_EXTENSIONS]


def discover_network_files(network_path: str) -> List[Path]:
    base = Path(network_path)
    if not base.exists():
        return []
    return filter_supported([p for p in base.iterdir() if p.is_file()])
