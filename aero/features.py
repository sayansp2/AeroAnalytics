"""Custom performance metric: LTO fuel burn per kN of rated thrust."""
import numpy as np
import pandas as pd

# ICAO standard times-in-mode (minutes): takeoff, climb-out, approach, idle
LTO_MINUTES = {"ff_takeoff": 0.7, "ff_climb": 2.2, "ff_approach": 4.0, "ff_idle": 26.0}

def add_metric(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["lto_fuel_kg"] = sum(df[c] * m * 60 for c, m in LTO_MINUTES.items())
    # Lower = more efficient. Log-transformed target for a better-behaved linear fit.
    df["fuel_per_kn"] = df["lto_fuel_kg"] / df["rated_thrust_kn"]
    df["log_fuel_per_kn"] = np.log(df["fuel_per_kn"])
    return df
