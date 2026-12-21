import numpy as np
import pandas as pd
from aero import ingest, features, model

def fake_databank(n=200, seed=0):
    r = np.random.default_rng(seed)
    return pd.DataFrame({
        "Manufacturer": r.choice(["CFM", "GE", "RR", "PW"], n),
        "Engine Identification": [f"E{i}" for i in range(n)],
        "Engine Type": r.choice(["TF", "TJ"], n),
        "BP Ratio": r.uniform(0.5, 12, n),
        "Pressure Ratio (SLS)": r.uniform(10, 50, n),
        "Rated Thrust (kN)": r.uniform(50, 500, n),
        "Fuel Flow T/O (kg/sec)": r.uniform(.3, 3, n),
        "Fuel Flow C/O (kg/sec)": r.uniform(.3, 2.5, n),
        "Fuel Flow App (kg/sec)": r.uniform(.1, .9, n),
        "Fuel Flow Idle (kg/sec)": r.uniform(.05, .3, n),
    })

def test_clean_and_metric():
    df = features.add_metric(ingest.clean(fake_databank()))
    assert len(df) == 200
    assert (df["fuel_per_kn"] > 0).all()

def test_model_runs():
    df = features.add_metric(ingest.clean(fake_databank()))
    _, r2_train, r2_test, top = model.fit_eval(df)
    assert r2_train <= 1 and len(top) > 0

def test_score_ignores_row_order():
    df = features.add_metric(ingest.clean(fake_databank()))
    shuffled = df.sample(frac=1, random_state=1)
    assert np.isclose(model.fit_eval(df)[2], model.fit_eval(shuffled)[2])
