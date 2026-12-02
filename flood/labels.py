"""Labels: DPWH contracts named in COA fraud audit reports.

data/coa_labels.csv has one row per COA-named project. When the lookup
found two or three candidate contracts, `contract_id` holds them separated
by `|` and the row is `ambiguous`. We keep one long row per candidate and a
`group_id` so an eval can count a group as found if any candidate is found.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from flood.families import contractor_family


def load_labels(path: str | Path) -> pd.DataFrame:
    raw = pd.read_csv(path, dtype=str)
    raw = raw.rename(columns={"status": "match_status"})
    rows = []
    for _, r in raw.iterrows():
        ids = [] if pd.isna(r["contract_id"]) else [i.strip() for i in r["contract_id"].split("|") if i.strip()]
        for cid in ids:
            rows.append(
                {
                    "group_id": int(r["row"]),
                    "contract_id": cid,
                    "n_candidates": len(ids),
                    "match_status": r["match_status"],
                    "project": r["project"],
                    "contractor": r["contractor"],
                    "family": contractor_family(r["contractor"]),
                    "coa_amount_m": float(r["coa_amount_m"]),
                }
            )
    return pd.DataFrame(rows)


def unmatched_groups(path: str | Path) -> list[int]:
    """Row numbers with no contract ID at all (not_found)."""
    raw = pd.read_csv(path, dtype=str)
    return [int(r) for r in raw.loc[raw["contract_id"].isna(), "row"]]
