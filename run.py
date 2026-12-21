from __future__ import annotations

import argparse
import logging
import tempfile
from pathlib import Path

import pandas as pd

from aero import features, ingest, model

log = logging.getLogger("aero")

ROOT = Path(__file__).parent
SQL_PATH = ROOT / "sql" / "metric.sql"
DEFAULT_SOURCE = ROOT / "data" / "edb-emissions-databank_v32B__web_.xlsx"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Aircraft engine fuel efficiency pipeline")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE, help="databank .xlsx/.csv")
    parser.add_argument("--project", help="GCP project id")
    parser.add_argument("--bucket", help="GCS landing bucket")
    parser.add_argument("--dataset", default="aero")
    parser.add_argument("--local", action="store_true", help="skip GCP entirely")
    args = parser.parse_args(argv)
    if not args.local and not (args.project and args.bucket):
        parser.error("--project and --bucket are required unless --local is set")
    return args


def run_local(df: pd.DataFrame) -> pd.DataFrame:
    return features.add_metric(df)


def run_gcp(df: pd.DataFrame, args: argparse.Namespace) -> pd.DataFrame:
    from aero.gcp import Warehouse

    wh = Warehouse(args.project)
    table = f"{args.dataset}.engines_clean"
    raw_uri = wh.upload(args.bucket, args.source, f"raw/{args.source.name}")
    with tempfile.TemporaryDirectory() as tmp:
        clean_csv = Path(tmp) / "engines_clean.csv"
        df.to_csv(clean_csv, index=False)
        clean_uri = wh.upload(args.bucket, clean_csv, "clean/engines_clean.csv")
    rows = wh.load_csv(clean_uri, table)
    log.info("raw -> %s | %s: %d rows", raw_uri, table, rows)
    wh.run_sql_file(SQL_PATH, dataset=args.dataset)
    return wh.read_table(f"{args.dataset}.engine_features")


def main(argv: list[str] | None = None) -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    args = parse_args(argv)

    clean = ingest.clean(ingest.load_raw(args.source))
    log.info("clean rows: %d", len(clean))

    df = run_local(clean) if args.local else run_gcp(clean, args)

    result = model.fit_eval(df)
    log.info("train R2: %.3f | test R2: %.3f", result.r2_train, result.r2_test)
    log.info("strongest coefficients:\n%s", result.top_coefficients.round(3).to_string())


if __name__ == "__main__":
    main()
