from __future__ import annotations

from typing import NamedTuple

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

NUMERIC = ["bypass_ratio", "pressure_ratio", "rated_thrust_kn"]
CATEGORICAL = ["manufacturer", "engine_type"]
TARGET = "log_fuel_per_kn"
LOG = FunctionTransformer(np.log, feature_names_out="one-to-one")


class FitResult(NamedTuple):
    pipeline: Pipeline
    r2_train: float
    r2_test: float
    top_coefficients: pd.Series


def build_pipeline() -> Pipeline:
    preprocess = ColumnTransformer(
        [
            ("num", make_pipeline(LOG, StandardScaler()), NUMERIC),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ]
    )
    return Pipeline([("pre", preprocess), ("lr", LinearRegression())])


def fit_eval(df: pd.DataFrame, seed: int = 42, top_n: int = 10) -> FitResult:
    # BigQuery returns rows in no fixed order; sort so the split is reproducible.
    df = df.sort_values("engine").reset_index(drop=True)
    X_train, X_test, y_train, y_test = train_test_split(
        df[NUMERIC + CATEGORICAL], df[TARGET], test_size=0.2, random_state=seed
    )
    pipe = build_pipeline().fit(X_train, y_train)
    coefs = pd.Series(pipe["lr"].coef_, index=pipe["pre"].get_feature_names_out())
    return FitResult(
        pipeline=pipe,
        r2_train=r2_score(y_train, pipe.predict(X_train)),
        r2_test=r2_score(y_test, pipe.predict(X_test)),
        top_coefficients=coefs.reindex(coefs.abs().nlargest(top_n).index),
    )
