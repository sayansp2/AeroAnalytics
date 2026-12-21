from __future__ import annotations

import pandas as pd
import pytest

from aero import features, ingest, model
from run import DEFAULT_SOURCE, parse_args

pytestmark = pytest.mark.skipif(not DEFAULT_SOURCE.exists(), reason="databank not in data/")


@pytest.fixture(scope="module")
def raw() -> pd.DataFrame:
    return ingest.load_raw(DEFAULT_SOURCE)


@pytest.fixture(scope="module")
def featured(raw: pd.DataFrame) -> pd.DataFrame:
    return features.add_metric(ingest.clean(raw))


def test_clean_gives_one_positive_row_per_engine(featured: pd.DataFrame) -> None:
    assert len(featured) > 400
    assert featured["engine"].is_unique
    assert featured["fuel_per_kn"].gt(0).all()


def test_clean_drops_invalid_rows(raw: pd.DataFrame) -> None:
    thrust = "Rated Thrust (kN)"
    unique_engine = raw.loc[~raw["Engine Identification"].duplicated(keep=False)].index[0]
    name = raw.loc[unique_engine, "Engine Identification"].strip()
    dirty = raw.assign(**{thrust: raw[thrust].where(raw.index != unique_engine, -1)})
    assert name in ingest.clean(raw)["engine"].values
    assert name not in ingest.clean(dirty)["engine"].values


def test_missing_column_raises(raw: pd.DataFrame) -> None:
    with pytest.raises(ValueError, match="bypass_ratio"):
        ingest.clean(raw.drop(columns="B/P Ratio"))


def test_metric_matches_databank_lto_total(raw: pd.DataFrame, featured: pd.DataFrame) -> None:
    official = raw.drop_duplicates("Engine Identification").set_index("Engine Identification")
    official.index = official.index.str.strip()
    both = featured.set_index("engine").join(official["Fuel LTO Cycle (kg)  "]).dropna()
    relative_error = (both["lto_fuel_kg"] / both["Fuel LTO Cycle (kg)  "] - 1).abs()
    assert relative_error.median() < 0.01
    assert (relative_error < 0.05).mean() > 0.95


def test_model_generalises(featured: pd.DataFrame) -> None:
    result = model.fit_eval(featured)
    assert result.r2_test > 0.9
    assert 0 < len(result.top_coefficients) <= 10


@pytest.mark.parametrize("argv", [[], ["--project", "p"]])
def test_gcp_mode_requires_project_and_bucket(argv: list[str]) -> None:
    with pytest.raises(SystemExit):
        parse_args(argv)
