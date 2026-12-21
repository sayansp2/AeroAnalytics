from __future__ import annotations

from types import MappingProxyType

import numpy as np
import pandas as pd

LTO_MINUTES = MappingProxyType(
    {"ff_takeoff": 0.7, "ff_climb": 2.2, "ff_approach": 4.0, "ff_idle": 26.0}
)


def add_metric(df: pd.DataFrame) -> pd.DataFrame:
    lto_fuel_kg = sum(df[col] * minutes for col, minutes in LTO_MINUTES.items()) * 60
    return (
        df.assign(lto_fuel_kg=lto_fuel_kg)
        .assign(fuel_per_kn=lambda d: d["lto_fuel_kg"] / d["rated_thrust_kn"])
        .assign(log_fuel_per_kn=lambda d: np.log(d["fuel_per_kn"]))
    )
