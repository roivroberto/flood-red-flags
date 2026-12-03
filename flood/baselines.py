"""Baseline scores over the scoring pool. No labels are used here.

Each function takes the pool DataFrame and returns a Series of scores with the
same index. Higher means rank earlier.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from flood.families import contractor_family


def family_series(pool: pd.DataFrame) -> pd.Series:
    return pool["contractor"].fillna("").map(contractor_family)


def rounded_budget(pool: pd.DataFrame) -> pd.Series:
    return (pool["budget"] / 100_000).round() * 100_000


def random_score(pool: pd.DataFrame, seed: int = 0) -> pd.Series:
    rng = np.random.default_rng(seed)
    return pd.Series(rng.random(len(pool)), index=pool.index)


def budget(pool: pd.DataFrame) -> pd.Series:
    return pool["budget"].astype(float).fillna(0.0)


def repeat_budget(pool: pd.DataFrame) -> pd.Series:
    """Other pool projects in the same office with the same budget, rounded to the nearest 100,000 PHP."""
    key = pd.DataFrame({"office": pool["province"], "b": rounded_budget(pool)})
    return (key.groupby(["office", "b"], dropna=False)["b"].transform("size") - 1).astype(float)


def contractor_list(pool: pd.DataFrame) -> pd.Series:
    """Stand-in for a list of the biggest contractors: pool projects held by the contractor family."""
    fam = family_series(pool)
    return fam.map(fam.value_counts()).astype(float)


def repeat_budget_exact(pool: pd.DataFrame) -> pd.Series:
    """Other pool projects in the same office with exactly the same budget (the analysis plan's version)."""
    key = pd.DataFrame({"office": pool["province"], "b": pool["budget"]})
    return (key.groupby(["office", "b"], dropna=False)["b"].transform("size") - 1).astype(float)
