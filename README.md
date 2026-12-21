# Aero Analytics

Which aircraft engines burn the least fuel for the thrust they make? This project cleans the ICAO engine emissions data, scores each engine, and fits a simple model to see what drives the score.

The score is fuel burned in a standard landing and takeoff cycle, divided by rated thrust (kN), then log-transformed. Lower is better.

## Quick start

1. The ICAO Aircraft Engine Emissions Databank (v32B, from EASA) is already in `data/`.
2. `pip install -r requirements.txt`
3. `python run.py --local`

## Running on Google Cloud

1. `pip install -r requirements-gcp.txt`
2. `bash setup_gcp.sh <PROJECT_ID> <BUCKET>`
3. `python run.py --project <PROJECT_ID> --bucket <BUCKET>`

The file goes to Cloud Storage, loads into BigQuery, gets scored by `sql/metric.sql`, and the model trains on the result.

## Tests

`python -m pytest -q`
