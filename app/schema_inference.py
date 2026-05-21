from __future__ import annotations

from datetime import datetime
from typing import Dict

import pandas as pd


def infer_type(series: pd.Series) -> str:
    vals = [str(v).strip() for v in series.dropna().tolist() if str(v).strip() != ""]
    if not vals:
        return "STRING"

    def all_int() -> bool:
        try:
            for v in vals:
                int(v)
            return True
        except Exception:
            return False

    def all_float() -> bool:
        try:
            for v in vals:
                float(v)
            return True
        except Exception:
            return False

    def all_ts() -> bool:
        try:
            for v in vals:
                datetime.fromisoformat(v.replace("Z", "+00:00"))
            return True
        except Exception:
            return False

    if all_int():
        return "INT64"
    if all_float():
        return "FLOAT64"
    if all(v.lower() in {"true", "false", "1", "0"} for v in vals):
        return "BOOL"
    if all_ts():
        return "TIMESTAMP"
    return "STRING"


def infer_schema(frame: pd.DataFrame) -> Dict[str, str]:
    return {col: infer_type(frame[col]) for col in frame.columns}
