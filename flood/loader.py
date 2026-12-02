"""Load the DPWH transparency parquet into a flat pandas DataFrame."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def _location_field(value, key):
    """Read one key from the `location` struct, which may be a dict or a JSON string."""
    if value is None:
        return None
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except ValueError:
            return None
    if isinstance(value, dict):
        return value.get(key)
    return None


def read_parquet(path: str | Path) -> pd.DataFrame:
    """Read the parquet with pandas, falling back to duckdb.

    Some copies of the file use an Arrow JSON extension type that pandas
    cannot read. duckdb reads it as a plain column.
    """
    try:
        return pd.read_parquet(path)
    except Exception:
        import duckdb

        safe = str(path).replace("'", "''")
        return duckdb.sql(f"SELECT * FROM read_parquet('{safe}')").df()


def load_dpwh(path: str | Path) -> pd.DataFrame:
    """Load the dataset and flatten `location` into `province` and `region`."""
    df = read_parquet(path)
    if "location" in df.columns:
        df["province"] = df["location"].map(lambda v: _location_field(v, "province"))
        df["region"] = df["location"].map(lambda v: _location_field(v, "region"))
        df = df.drop(columns=["location"])
    for col in ("startDate", "completionDate"):
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    if "contractor" in df.columns:
        df["contractor"] = df["contractor"].str.replace("[REVOKED] ", "", regex=False)
    df["contractId"] = df["contractId"].astype(str)
    return df
