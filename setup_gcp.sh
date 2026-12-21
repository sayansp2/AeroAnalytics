#!/usr/bin/env bash
# Usage: bash setup_gcp.sh <PROJECT_ID> <BUCKET_NAME>
# Safe to rerun: skips logins, bucket and dataset that already exist.
set -euo pipefail
if [ $# -ne 2 ]; then echo "Usage: bash setup_gcp.sh <PROJECT_ID> <BUCKET_NAME>" >&2; exit 1; fi
PROJECT=$1; BUCKET=$2

# Two separate logins: one for the gcloud/bq tools, one for the Python code.
gcloud auth print-access-token >/dev/null 2>&1 || gcloud auth login
gcloud config set project "$PROJECT"
gcloud auth application-default print-access-token >/dev/null 2>&1 || gcloud auth application-default login

gcloud services enable bigquery.googleapis.com storage.googleapis.com
gcloud storage buckets describe "gs://$BUCKET" >/dev/null 2>&1 \
  || gcloud storage buckets create "gs://$BUCKET" --location=US
bq --project_id="$PROJECT" --location=US mk --force --dataset "$PROJECT:aero"
echo "Setup done."
