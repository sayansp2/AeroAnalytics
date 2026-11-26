#!/usr/bin/env bash
# Usage: ./setup_gcp.sh <PROJECT_ID> <BUCKET_NAME>
set -e
PROJECT=$1; BUCKET=$2
gcloud auth application-default login
gcloud config set project "$PROJECT"
gcloud services enable bigquery.googleapis.com storage.googleapis.com
gcloud storage buckets create "gs://$BUCKET" --location=US
bq --project_id="$PROJECT" mk --dataset aero
