# Aero Analytics
Aircraft engine fuel efficiency analysis (Python, GCP BigQuery + Cloud Storage, linear regression).

Pipeline: local file -> Cloud Storage (raw/ and clean/) -> BigQuery load job -> SQL view computing the
efficiency metric -> model trained on data read from BigQuery.

1. Download the ICAO Aircraft Engine Emissions Databank (hosted by EASA) into `data/`.
2. `pip install -r requirements.txt` (use `requirements-gcp.txt` once you move to GCP)
3. (GCP only) `bash setup_gcp.sh <PROJECT_ID> <BUCKET>` (auth, enable APIs, create bucket + `aero` dataset)
4. Local: `python run.py --source data/<file> --local`
   GCP: `python run.py --source data/<file> --project <PROJECT_ID> --bucket <BUCKET>`
   (add `--local` to skip GCP)

Metric: LTO fuel burn (ICAO times-in-mode x fuel flow) per kN rated thrust, log-transformed.
