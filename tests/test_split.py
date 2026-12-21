from __future__ import annotations

import numpy as np
import pandas as pd

from aero import features, model


def test_score_ignores_row_order() -> None:
    rng = np.random.default_rng(0)
    n = 200
    columns = ["bypass_ratio", "pressure_ratio", "rated_thrust_kn", *features.LTO_MINUTES]
    df = pd.DataFrame({col: rng.uniform(1, 50, n) for col in columns}).assign(
        engine=[f"E{i}" for i in range(n)],
        manufacturer=rng.choice(["CFM", "GE", "RR"], n),
        engine_type=rng.choice(["TF", "MTF"], n),
    )
    df = features.add_metric(df)
    shuffled = df.sample(frac=1, random_state=1)
    assert np.isclose(model.fit_eval(df).r2_test, model.fit_eval(shuffled).r2_test)
