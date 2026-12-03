"""Features for the benchmark. Only fields known at award (see docs/field-audit.md).

Counts of "earlier" projects use only projects whose start date is strictly before the
project's own start date. The one exception is `same_start_other`, which counts other
projects with the same start date, because a same-day start cannot be earlier.
Labels never enter a feature. Status and progress appear only in `leaky_features`,
for the leakage demonstration.

Planned duration is not here. The file records only the completion date, which is set
at completion, so it is not known at award (docs/field-audit.md).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from flood.baselines import family_series, rounded_budget

FEATURES = [
    "log_budget",
    "budget_rel_year",
    "infra_year",
    "start_month",
    "start_missing",
    "family_share",
    "same_budget_earlier",
    "same_budget_rounded_earlier",
    "same_start_other",
    "same_coord_earlier",
    "contractor_missing",
]
LEAKY = ["status_ongoing", "status_completed", "progress"]


def _earlier_count(keys: pd.DataFrame, start: pd.Series) -> pd.Series:
    """For each row: rows with the same key and a strictly earlier start date."""
    out = np.zeros(len(keys))
    df = keys.copy()
    df["start"] = start.to_numpy()
    df["pos"] = np.arange(len(df))
    for _, g in df.dropna(subset=["start"]).groupby(list(keys.columns), dropna=True):
        if len(g) < 2:
            continue
        s = g["start"].to_numpy()
        out[g["pos"].to_numpy()] = (s[:, None] > s[None, :]).sum(axis=1)
    return pd.Series(out, index=keys.index)


def build_features(pool: pd.DataFrame, leaky: bool = False) -> pd.DataFrame:
    f = pd.DataFrame(index=pool.index)
    b = pool["budget"].astype(float)
    f["log_budget"] = np.log(b.clip(lower=100_000))
    year = pool["infraYear"].astype(float)
    f["budget_rel_year"] = f["log_budget"] - f["log_budget"].groupby(year).transform("median")
    f["infra_year"] = year
    f["start_month"] = pool["startDate"].dt.month.fillna(0)
    f["start_missing"] = pool["startDate"].isna().astype(float)
    fam = family_series(pool)
    f["family_share"] = fam.map(fam.value_counts()) / len(pool)
    start = pool["startDate"]
    f["same_budget_earlier"] = _earlier_count(pd.DataFrame({"b": b}), start)
    f["same_budget_rounded_earlier"] = _earlier_count(pd.DataFrame({"b": rounded_budget(pool)}), start)
    same_start = pd.DataFrame({"s": start}).dropna().groupby("s")["s"].transform("size") - 1
    f["same_start_other"] = same_start.reindex(pool.index).fillna(0)
    coords = pd.DataFrame({"la": pool["latitude"].round(5), "lo": pool["longitude"].round(5)})
    has = coords.notna().all(axis=1)
    cnt = _earlier_count(coords[has], start[has])
    f["same_coord_earlier"] = cnt.reindex(pool.index).fillna(0)
    f["contractor_missing"] = pool["contractor"].isna().astype(float)
    if leaky:
        f["status_ongoing"] = (pool["status"] == "On-Going").astype(float)
        f["status_completed"] = (pool["status"] == "Completed").astype(float)
        f["progress"] = pool["progress"].astype(float)
    return f
