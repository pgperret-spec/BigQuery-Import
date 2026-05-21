from __future__ import annotations

import time
from typing import Dict, List, Tuple

from google.api_core.exceptions import NotFound, ServiceUnavailable, TooManyRequests
from google.cloud import bigquery


class BigQueryManager:
    def __init__(self, project: str, retries: int = 3) -> None:
        self.project = project
        self.client = bigquery.Client(project=project)
        self.retries = retries

    def _retry(self, fn):
        for i in range(self.retries):
            try:
                return fn()
            except (ServiceUnavailable, TooManyRequests):
                if i == self.retries - 1:
                    raise
                time.sleep(2**i)

    def ensure_dataset(self, dataset: str) -> bool:
        ds_id = f"{self.project}.{dataset}"
        try:
            self.client.get_dataset(ds_id)
            return False
        except NotFound:
            self.client.create_dataset(bigquery.Dataset(ds_id))
            return True

    def ensure_table(self, dataset: str, table: str, schema: Dict[str, str]) -> Tuple[bool, List[str]]:
        tid = f"{self.project}.{dataset}.{table}"
        fields = [bigquery.SchemaField(k, v) for k, v in schema.items()]
        try:
            t = self.client.get_table(tid)
            existing = {f.name for f in t.schema}
            added = [k for k in schema if k not in existing]
            if added:
                t.schema = list(t.schema) + [bigquery.SchemaField(k, schema[k]) for k in added]
                self.client.update_table(t, ["schema"])
            return False, added
        except NotFound:
            self.client.create_table(bigquery.Table(tid, schema=fields))
            return True, []

    def load_dataframe(self, df, dataset: str, table: str, write_disposition: str = "WRITE_APPEND"):
        tid = f"{self.project}.{dataset}.{table}"
        cfg = bigquery.LoadJobConfig(write_disposition=write_disposition)
        return self._retry(lambda: self.client.load_table_from_dataframe(df, tid, job_config=cfg).result())

    def query(self, sql: str):
        return self._retry(lambda: self.client.query(sql).result())

    def build_merge_sql(self, dataset: str, table: str, staging: str, pks: List[str], cols: List[str], upsert: bool) -> str:
        on = " AND ".join([f"T.{k}=S.{k}" for k in pks])
        upd = ", ".join([f"{c}=S.{c}" for c in cols if c not in pks])
        ins_cols = ", ".join(cols)
        ins_vals = ", ".join([f"S.{c}" for c in cols])
        sql = f"MERGE `{self.project}.{dataset}.{table}` T USING `{self.project}.{dataset}.{staging}` S ON {on}\n"
        if upsert and upd:
            sql += f"WHEN MATCHED THEN UPDATE SET {upd}\n"
        sql += f"WHEN NOT MATCHED THEN INSERT ({ins_cols}) VALUES ({ins_vals})"
        return sql
