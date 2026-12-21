# Aero Analytics

Which aircraft engines burn the least fuel for the thrust they make? This project cleans the ICAO engine emissions data, scores each engine, and fits a simple model to see what drives the score.

The score is fuel burned in a standard landing and takeoff cycle, divided by rated thrust (kN), then log-transformed. Lower is better.

## Quick start

1. Download the [ICAO Aircraft Engine Emissions Databank](https://www.easa.europa.eu/en/domains/environment/icao-aircraft-engine-emissions-databank) from EASA and put the `.xlsx` file in `data/`. It is not included in this repo. The project was built with v32B (`edb-emissions-databank_v32B__web_.xlsx`), which is the file name `run.py` looks for. If yours is named differently, add `--source data/<file>` to the run commands below.
2. `pip install -r requirements.txt`
3. `python run.py --local`

## Running on Google Cloud

1. `pip install -r requirements-gcp.txt`
2. `bash setup_gcp.sh <PROJECT_ID> <BUCKET>`
3. `python run.py --project <PROJECT_ID> --bucket <BUCKET>`

The file goes to Cloud Storage, loads into BigQuery, gets scored by `sql/metric.sql`, and the model trains on the result.

## Tests

`python -m pytest -q`
