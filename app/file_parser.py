from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable

import pandas as pd
from lxml import etree

from app.models import ObjectConfig


def parse_delimited(path: Path, config: ObjectConfig, chunksize: int = 50000) -> Iterable[pd.DataFrame]:
    header = 0 if config.header_row else None
    names = None if config.header_row else [f"col_{i}" for i in range(1000)]
    yield from pd.read_csv(
        path,
        sep=config.delimiter,
        header=header,
        names=names,
        encoding=config.encoding,
        dtype=str,
        keep_default_na=False,
        chunksize=chunksize,
    )


def parse_xml(path: Path, config: ObjectConfig) -> Iterable[pd.DataFrame]:
    tree = etree.parse(str(path))
    rows = []
    for elem in tree.xpath(config.xml_row_element_path):
        row: Dict[str, str] = {}
        for child in elem.iterchildren():
            row[child.tag] = child.text or ""
        rows.append(row)
    yield pd.DataFrame(rows, dtype=str)


def parse_to_frames(path: Path, config: ObjectConfig) -> Iterable[pd.DataFrame]:
    if path.suffix.lower() in {".txt", ".csv"}:
        yield from parse_delimited(path, config)
    elif path.suffix.lower() == ".xml":
        yield from parse_xml(path, config)
    else:
        raise ValueError(f"Unsupported file type: {path}")
