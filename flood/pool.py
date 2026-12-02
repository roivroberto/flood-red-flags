"""The scoring pool: which projects rules are ranked over.

COA audited DPWH flood control projects of the Bulacan 1st District
Engineering Office from 1 July 2022 to 30 May 2025. Every COA label sits
in this office, so scoring all 247,000 projects would let a simple
"is it in Bulacan 1st DEO" check look like a detector. The pool keeps the
comparison honest.

Rule for the window: a project is in the pool if it started on or before
30 May 2025 and had not finished before 1 July 2022 (no completion date
counts as not finished). Projects with no start date are kept, because Not Yet Started contracts have none.
"""

from __future__ import annotations

import pandas as pd

AUDIT_START = pd.Timestamp("2022-07-01")
AUDIT_END = pd.Timestamp("2025-05-30")
OFFICE = "Bulacan 1st DEO"


def scoring_pool(df: pd.DataFrame) -> pd.DataFrame:
    in_office = df["province"] == OFFICE
    is_flood = df["category"].fillna("").str.contains("Flood Control", case=False)
    started_in_time = (df["startDate"] <= AUDIT_END) | df["startDate"].isna()
    not_finished_before = df["completionDate"].isna() | (df["completionDate"] >= AUDIT_START)
    return df[in_office & is_flood & started_in_time & not_finished_before].copy()
