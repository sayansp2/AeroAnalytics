import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUM = ["bypass_ratio", "pressure_ratio", "rated_thrust_kn"]
CAT = ["manufacturer", "engine_type"]
TARGET = "log_fuel_per_kn"

def build_pipeline() -> Pipeline:
    pre = ColumnTransformer([
        ("num", StandardScaler(), NUM),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT),
    ])
    return Pipeline([("pre", pre), ("lr", LinearRegression())])

def fit_eval(df: pd.DataFrame, seed: int = 42):
    # BigQuery returns rows in no fixed order; sort so the split is reproducible.
    df = df.sort_values("engine").reset_index(drop=True)
    X, y = df[NUM + CAT], df[TARGET]
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=seed)
    pipe = build_pipeline().fit(Xtr, ytr)
    r2_train = r2_score(ytr, pipe.predict(Xtr))
    r2_test = r2_score(yte, pipe.predict(Xte))
    names = pipe.named_steps["pre"].get_feature_names_out()
    coefs = pd.Series(pipe.named_steps["lr"].coef_, index=names)
    top = coefs.reindex(coefs.abs().sort_values(ascending=False).index).head(10)
    return pipe, r2_train, r2_test, top
