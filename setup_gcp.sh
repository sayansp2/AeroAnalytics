#!/usr/bin/env bash
set -euo pipefail

PROJECT=${1:?usage: setup_gcp.sh <PROJECT_ID> <BUCKET_NAME> [DATASET]}
BUCKET=${2:?usage: setup_gcp.sh <PROJECT_ID> <BUCKET_NAME> [DATASET]}
DATASET=${3:-aero}

gcloud auth application-default login
gcloud config set project "$PROJECT"
gcloud services enable bigquery.googleapis.com storage.googleapis.com
gcloud storage buckets create "gs://$BUCKET" --location=US
bq --project_id="$PROJECT" mk --dataset "$DATASET"
