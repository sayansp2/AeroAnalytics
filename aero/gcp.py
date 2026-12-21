from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import pandas as pd
from google.cloud import bigquery, storage


@dataclass
class Warehouse:
    project: str

    @cached_property
    def _gcs(self) -> storage.Client:
        return storage.Client(project=self.project)

    @cached_property
    def _bq(self) -> bigquery.Client:
        return bigquery.Client(project=self.project)

    def upload(self, bucket: str, local_path: str | Path, blob_path: str) -> str:
        self._gcs.bucket(bucket).blob(blob_path).upload_from_filename(str(local_path))
        return f"gs://{bucket}/{blob_path}"

    def load_csv(self, gcs_uri: str, table: str) -> int:
        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.CSV,
            skip_leading_rows=1,
            autodetect=True,
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        )
        destination = f"{self.project}.{table}"
        self._bq.load_table_from_uri(gcs_uri, destination, job_config=job_config).result()
        return self._bq.get_table(destination).num_rows

    def run_sql_file(self, sql_path: str | Path, **params: str) -> None:
        sql = Path(sql_path).read_text().format(project=self.project, **params)
        self._bq.query(sql).result()

    def read_table(self, table: str) -> pd.DataFrame:
        return self._bq.query(f"SELECT * FROM `{self.project}.{table}`").to_dataframe()
