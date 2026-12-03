"""Rule 2: rule 1 A ranked within budget quartiles.

Fixed in advance in git before any new label was collected or scored. Rule 2 is rule 1
variant A (award fields only) turned into a within-price-band percentile: the
pool is cut at its own budget quartiles (no labels used), and each project's
score is its percentile of rule 1 A inside its band (average rank for ties).
Higher means flagged more than its price peers.

It was motivated by the within-band test on the first 37 label groups, so
those groups may not be used to confirm it. It is evaluated only on new labels.
Flags are candidates for review, not findings.
"""

from __future__ import annotations

import pandas as pd

from flood.rules import rule1_a


def budget_band(pool: pd.DataFrame) -> pd.Series:
    q = pool["budget"].quantile([0.25, 0.5, 0.75]).to_numpy()
    b = pool["budget"]
    band = pd.Series(3, index=pool.index)
    band[b <= q[2]] = 2
    band[b <= q[1]] = 1
    band[b <= q[0]] = 0
    return band


def rule2(pool: pd.DataFrame) -> pd.Series:
    score = rule1_a(pool)
    return score.groupby(budget_band(pool)).rank(pct=True, method="average")
