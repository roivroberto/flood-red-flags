"""Print the scoring pool size and how many labels fall inside it.

Usage: python -m flood.build data/raw/dpwh.parquet
"""

from __future__ import annotations

import sys
from pathlib import Path

from flood.labels import load_labels, unmatched_groups
from flood.loader import load_dpwh
from flood.pool import scoring_pool

LABELS = Path(__file__).resolve().parent.parent / "data" / "coa_labels.csv"


def main(parquet_path: str) -> None:
    df = load_dpwh(parquet_path)
    pool = scoring_pool(df)
    labels = load_labels(LABELS)

    print(f"All projects:        {len(df):>8,}")
    print(f"Scoring pool:        {len(pool):>8,}")

    in_pool_ids = set(pool["contractId"])
    labels["in_pool"] = labels["contract_id"].isin(in_pool_ids)
    in_df = labels["contract_id"].isin(set(df["contractId"]))

    groups = labels.groupby("group_id").agg(
        contractor=("contractor", "first"),
        family=("family", "first"),
        status=("match_status", "first"),
        any_in_pool=("in_pool", "any"),
        any_in_dataset=("contract_id", lambda s: s.isin(set(df["contractId"])).any()),
    )
    print(f"Label groups:        {len(groups) + len(unmatched_groups(LABELS)):>8} (including not_found)")
    print(f"  with contract ID:  {len(groups):>8}")
    print(f"  inside the pool:   {int(groups['any_in_pool'].sum()):>8}")

    outside = groups[~groups["any_in_pool"]]
    if len(outside):
        print("\nLabel groups with an ID that is NOT in the pool (check the window rule):")
        for gid, row in outside.iterrows():
            where = "in dataset, outside pool" if row["any_in_dataset"] else "ID missing from dataset"
            print(f"  row {gid:>2}  {row['family']:<40} {where}")

    print("\nLabel groups in the pool, by contractor family (these are your folds):")
    print(groups[groups["any_in_pool"]].groupby("family").size().sort_values(ascending=False).to_string())
    print(f"\nNot found rows (no contract ID): {unmatched_groups(LABELS)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
