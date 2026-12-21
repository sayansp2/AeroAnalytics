import pandas as pd

SHEET = "Gaseous Emissions and Smoke"

COLUMNS = {
    "Manufacturer": "manufacturer",
    "Engine Identification": "engine",
    "Eng Type": "engine_type",
    "B/P Ratio": "bypass_ratio",
    "Pressure Ratio": "pressure_ratio",
    "Rated Thrust (kN)": "rated_thrust_kn",
    "Fuel Flow T/O (kg/sec)": "ff_takeoff",
    "Fuel Flow C/O (kg/sec)": "ff_climb",
    "Fuel Flow App (kg/sec)": "ff_approach",
    "Fuel Flow Idle (kg/sec)": "ff_idle",
}
TEXT = ["manufacturer", "engine", "engine_type"]
NUMBERS = [name for name in COLUMNS.values() if name not in TEXT]


def load_raw(path):
    path = str(path)
    if path.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(path, sheet_name=SHEET)
    return pd.read_csv(path)


def clean(raw):
    missing = [name for col, name in COLUMNS.items() if col not in raw.columns]
    if missing:
        raise ValueError(f"missing columns: {missing}")
    df = raw[list(COLUMNS)].rename(columns=COLUMNS)
    for col in NUMBERS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in TEXT:
        df[col] = df[col].astype(str).str.strip()
    df = df.dropna(subset=NUMBERS)
    df = df[(df[NUMBERS] > 0).all(axis=1)]
    df = df.drop_duplicates(subset="engine")
    return df.reset_index(drop=True)
