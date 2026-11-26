"""Load + clean the EASA/ICAO engine emissions databank export (xlsx or csv)."""
import re
import pandas as pd

# Canonical name -> regex matched against the source column headers.
COLUMN_MAP = {
    "manufacturer": r"manufacturer",
    "engine": r"engine.*ident|^engine$|engine name",
    "engine_type": r"eng(ine)?\.? ?type|^type$",
    "bypass_ratio": r"b/?p ratio|bypass",
    "pressure_ratio": r"pressure ratio|pr ratio|^pr$|pr \(",
    "rated_thrust_kn": r"rated (thrust|output)",
    "ff_takeoff": r"fuel flow.*(t/?o|take)",
    "ff_climb": r"fuel flow.*(c/?o|climb)",
    "ff_approach": r"fuel flow.*app",
    "ff_idle": r"fuel flow.*idle",
}

def _score(headers) -> int:
    return sum(any(re.search(p, str(h), re.I) for h in headers) for p in COLUMN_MAP.values())

def load_raw(path: str) -> pd.DataFrame:
    if not path.lower().endswith((".xlsx", ".xls")):
        return pd.read_csv(path)
    sheets = pd.read_excel(path, sheet_name=None, header=None)
    best = (-1, None, 0)
    for name, s in sheets.items():
        for i in range(min(15, len(s))):
            n = _score(s.iloc[i])
            if n > best[0]:
                best = (n, name, i)
    n, name, i = best
    print(f"Using sheet '{name}', header row {i} ({n}/{len(COLUMN_MAP)} columns matched)")
    s = sheets[name]
    df = s.iloc[i + 1:].copy()
    df.columns = s.iloc[i].astype(str).str.strip()
    return df.reset_index(drop=True)

def clean(raw: pd.DataFrame) -> pd.DataFrame:
    found = {}
    for canon, pat in COLUMN_MAP.items():
        for col in raw.columns:
            if canon not in found and re.search(pat, str(col), re.I):
                found[canon] = col
    missing = set(COLUMN_MAP) - set(found)
    if missing:
        raise ValueError(f"Could not find columns for {sorted(missing)}. Headers: {list(raw.columns)}")
    df = raw[[found[k] for k in COLUMN_MAP]].copy()
    df.columns = list(COLUMN_MAP)
    num = [c for c in df.columns if c not in ("manufacturer", "engine", "engine_type")]
    for c in num:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    for c in ("manufacturer", "engine", "engine_type"):
        df[c] = df[c].astype(str).str.strip()
    df = df.dropna(subset=num).drop_duplicates(subset=["engine"])
    df = df[(df[num] > 0).all(axis=1)]
    return df.reset_index(drop=True)
