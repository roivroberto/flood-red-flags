"""Build the version 2 answer key candidates from the cached extractions.

Steps: read every cached extraction, drop rows whose quote is not in the source,
match each row to DPWH contract IDs, merge rows that describe one project, assign a tier.

Tier 1: the document says people inspected the site and found the project missing or wrong.
Tier 2: named in a COA finding without a stated inspection.
Tier 3: any other source or finding.

Usage: python -m flood.extract.build_labels data/raw/dpwh.parquet
Writes data/labels_v2_candidates.csv
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import pandas as pd

from flood.extract import schema
from flood.extract.extractor import ROOT, source_text
from flood.extract.matcher import candidates, merge
from flood.loader import load_dpwh


def all_rows() -> tuple[list[schema.Row], int]:
    kept, dropped = [], 0
    for r in csv.DictReader((ROOT / "data" / "label_sources.csv").open()):
        if not schema.cache_path(r["source_id"]).exists():
            continue
        k, d = schema.validate(schema.load(r["source_id"]), source_text(r["source_id"]))
        kept += k
        dropped += len(d)
    return kept, dropped


def tier(group: list[schema.Row]) -> int:
    if any(r.inspected and r.who_found in ("COA", "DPWH", "NBI", "ICI", "DOJ") for r in group):
        return 1
    if any(r.who_found == "COA" for r in group):
        return 2
    return 3


def build(dpwh: pd.DataFrame) -> pd.DataFrame:
    rows, dropped = all_rows()
    out = []
    for i, g in enumerate(merge(rows), start=1):
        best = max(g, key=lambda r: r.amount_php is not None)
        cands = candidates(best, dpwh)
        out.append(
            {
                "group_id": i,
                "title": best.project_title,
                "barangay": best.barangay,
                "municipality": best.municipality,
                "province": best.province,
                "amount_php": best.amount_php,
                "contractor": best.contractor,
                "finding_types": "|".join(sorted({r.finding_type for r in g})),
                "n_sources": len({r.source_id for r in g}),
                "sources": "|".join(sorted({r.source_id for r in g})),
                "tier": tier(g),
                "contract_ids": "|".join(c.contract_id for c in cands),
                "n_candidates": len(cands),
            }
        )
    print(f"{len(rows)} rows kept, {dropped} dropped by the quote check, {len(out)} merged groups")
    return pd.DataFrame(out)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    df = build(load_dpwh(sys.argv[1]))
    df.to_csv(Path(ROOT) / "data" / "labels_v2_candidates.csv", index=False)
    print(df["n_candidates"].value_counts().sort_index().to_string())
    print(df["tier"].value_counts().sort_index().to_string())
