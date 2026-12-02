"""Rule 1: additive red-flag score over the scoring pool.

The indicators come from general procurement red flag practice (repeated
amounts, supplier concentration, batch awards, status and progress
inconsistency). They were written after the label file existed (its notes
mention repeated amounts and progress oddities), but before any rule was scored
against the labels. This is a docstring correction only; the logic is unchanged.

Variant A, "award fields only" (budget, contractor, startDate):
  (a) +1 if the budget, rounded to 100,000 PHP, is shared by at least 3 other pool projects.
  (b) +1 if the contractor family holds more than 10 percent of the pool.
  (c) +1 if at least 3 other pool projects of the same family share the exact same startDate.
  (d) +1 if startDate is missing.

Variant B, "A plus progress fields":
  (e) +1 if status is "On-Going" and progress is 100 or more.
  (f) +1 if status is "Completed" and completionDate is missing.
  (g) +1 if status is "On-Going", progress is 0 and startDate is more than 180 days before 2025-05-30.

Flags are candidates for review, not findings.
"""

from __future__ import annotations

import pandas as pd

from flood.baselines import family_series, rounded_budget

REFERENCE_DATE = pd.Timestamp("2025-05-30")


def _indicators_a(pool: pd.DataFrame) -> pd.DataFrame:
    fam = family_series(pool)
    rb = rounded_budget(pool)
    same_budget = rb.groupby([pool["province"], rb], dropna=False).transform("size") - 1
    share = fam.map(fam.value_counts()) / len(pool)
    start = pool["startDate"]
    same_start = (
        pd.DataFrame({"f": fam, "s": start}).groupby(["f", "s"], dropna=True)["s"].transform("size") - 1
    ).reindex(pool.index).fillna(0)
    return pd.DataFrame(
        {
            "a": (same_budget >= 3).astype(int),
            "b": (share > 0.10).astype(int),
            "c": ((same_start >= 3) & start.notna()).astype(int),
            "d": start.isna().astype(int),
        },
        index=pool.index,
    )


def _indicators_b(pool: pd.DataFrame) -> pd.DataFrame:
    status = pool["status"]
    progress = pool["progress"]
    old = (REFERENCE_DATE - pool["startDate"]).dt.days > 180
    return pd.DataFrame(
        {
            "e": ((status == "On-Going") & (progress >= 100)).astype(int),
            "f": ((status == "Completed") & pool["completionDate"].isna()).astype(int),
            "g": ((status == "On-Going") & (progress == 0) & old.fillna(False)).astype(int),
        },
        index=pool.index,
    )


def rule1_a(pool: pd.DataFrame) -> pd.Series:
    return _indicators_a(pool).sum(axis=1).astype(float)


def rule1_b(pool: pd.DataFrame) -> pd.Series:
    return (_indicators_a(pool).sum(axis=1) + _indicators_b(pool).sum(axis=1)).astype(float)
