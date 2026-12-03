"""The primary answer key for version 2: the 42 hand-built COA groups.

Rows from data/coa_labels.csv (37 groups) and data/coa_labels_holdout.csv (H1 to H5 with a
contract ID). Each group has one to three candidate contracts. Group ids are strings.
The pipeline output in data/labels_v2.csv confirms 39 of these and is not used as a label source.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from flood.families import contractor_family

ROOT = Path(__file__).resolve().parent.parent


def load_hand_groups() -> pd.DataFrame:
    rows = []
    for name in ("coa_labels.csv", "coa_labels_holdout.csv"):
        raw = pd.read_csv(ROOT / "data" / name, dtype=str)
        for _, r in raw.iterrows():
            if pd.isna(r["contract_id"]):
                continue
            ids = [i.strip() for i in r["contract_id"].split("|") if i.strip()]
            for cid in ids:
                rows.append(
                    {
                        "group_id": r["row"],
                        "contract_id": cid,
                        "n_candidates": len(ids),
                        "family": contractor_family(r["contractor"].split(" / ")[0]),
                        "source_file": name,
                    }
                )
    return pd.DataFrame(rows)
