import argparse, tempfile, os
from aero import ingest, features, model

p = argparse.ArgumentParser()
p.add_argument("--source", required=True, help="path to databank .xlsx/.csv")
p.add_argument("--project", help="GCP project id")
p.add_argument("--bucket", help="GCS bucket for the landing zone")
p.add_argument("--dataset", default="aero")
p.add_argument("--local", action="store_true", help="skip GCP, run fully local")
a = p.parse_args()

df = ingest.clean(ingest.load_raw(a.source))
print(f"Clean rows: {len(df)}")

if a.local:
    df = features.add_metric(df)
else:
    from aero import gcp
    raw_uri = gcp.upload_to_gcs(a.project, a.bucket, a.source, f"raw/{os.path.basename(a.source)}")
    with tempfile.TemporaryDirectory() as d:
        clean_path = os.path.join(d, "engines_clean.csv")
        df.to_csv(clean_path, index=False)
        clean_uri = gcp.upload_to_gcs(a.project, a.bucket, clean_path, "clean/engines_clean.csv")
    n = gcp.load_gcs_csv_to_bq(a.project, clean_uri, f"{a.dataset}.engines_clean")
    print(f"Raw -> {raw_uri} | BigQuery {a.dataset}.engines_clean: {n} rows")
    gcp.run_sql_file(a.project, "sql/metric.sql", dataset=a.dataset)
    df = gcp.read_table(a.project, f"{a.dataset}.engine_features")

_, r2_tr, r2_te, top = model.fit_eval(df)
print(f"Train R2: {r2_tr:.3f} | Test R2: {r2_te:.3f}")
print("Strongest coefficients:\n", top.round(3).to_string())
