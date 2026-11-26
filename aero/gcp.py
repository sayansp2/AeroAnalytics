"""GCP layer: Cloud Storage landing zone -> BigQuery load -> SQL transforms."""
from pathlib import Path
import pandas as pd
from google.cloud import bigquery, storage

def upload_to_gcs(project: str, bucket: str, local_path: str, blob_path: str) -> str:
    blob = storage.Client(project=project).bucket(bucket).blob(blob_path)
    blob.upload_from_filename(local_path)
    return f"gs://{bucket}/{blob_path}"

def load_gcs_csv_to_bq(project: str, gcs_uri: str, table: str) -> int:
    """table = 'dataset.table'. Load job runs inside BigQuery, reading straight from GCS."""
    client = bigquery.Client(project=project)
    cfg = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.CSV, skip_leading_rows=1,
        autodetect=True, write_disposition="WRITE_TRUNCATE")
    client.load_table_from_uri(gcs_uri, f"{project}.{table}", job_config=cfg).result()
    return client.get_table(f"{project}.{table}").num_rows

def run_sql_file(project: str, sql_path: str, **fmt) -> None:
    sql = Path(sql_path).read_text().format(project=project, **fmt)
    bigquery.Client(project=project).query(sql).result()

def read_table(project: str, table: str) -> pd.DataFrame:
    return bigquery.Client(project=project).query(
        f"SELECT * FROM `{project}.{table}`").to_dataframe()
