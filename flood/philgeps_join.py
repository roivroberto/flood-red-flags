"""Join DPWH projects to PhilGEPS notices and awards.

The PhilGEPS mirror (BetterGov, Hugging Face `bettergovph/philgeps-v2`,
typed layer) has no DPWH contract ID. Three keys are tried, strongest first:

  T. the DPWH contract ID is the first token of the notice or award title
     (titles read "25CC0016-Construction of ..."). Found in the pilot to cover 96%.
  A. contract number equals the DPWH contract ID
  B. amount within 1% and title words overlap (Jaccard 0.3 or more)
  C. amount within 1% only (weak, counted but reported apart)

The pilot reports match rates for labeled groups and for random pool
projects separately. A gap between them is a possible leak, because a
project's match status could track its irregularity.

Usage:
  python -m flood.philgeps_join data/raw/dpwh.parquet PATH_TO_philgeps-2000-2025-typed.parquet
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from flood.labels import load_labels
from flood.loader import load_dpwh
from flood.pool import scoring_pool

ROOT = Path(__file__).resolve().parent.parent
STOP = {"CONSTRUCTION", "PROJECT", "FLOOD", "CONTROL", "STRUCTURE", "STRUCTURES", "BARANGAY", "BRGY", "BULACAN", "THE", "AND", "OF", "AT", "IN", "ALONG", "RIVER"}


def norm_id(x) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(x).upper())


def title_id(text) -> str | None:
    m = re.match(r"\s*(\d{2}[A-Z]{2}\d{4})", str(text).upper())
    return m.group(1) if m else None


def tokens(text) -> set[str]:
    words = re.findall(r"[A-Z0-9]{4,}", str(text).upper())
    return {w for w in words if w not in STOP}


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def match_projects(dpwh: pd.DataFrame, phil: pd.DataFrame, tol: float = 0.01) -> pd.DataFrame:
    """Return one row per DPWH project with the best match type: A, B, C or none.

    `phil` needs: contract_no, notice_title, award_title, approved_budget, contract_amount.
    """
    p = phil.copy()
    p["_cno"] = p["contract_no"].map(norm_id)
    p["_tok"] = (p["notice_title"].fillna("") + " " + p["award_title"].fillna("")).map(tokens)
    amounts = np.sort(np.concatenate([p["approved_budget"].dropna().astype(float).to_numpy(), p["contract_amount"].dropna().astype(float).to_numpy()]))
    by_cno = p.groupby("_cno").size()
    title_ids = set(p["notice_title"].fillna("").map(title_id).dropna()) | set(p["award_title"].fillna("").map(title_id).dropna())
    rows = []
    for _, r in dpwh.iterrows():
        cid = norm_id(r["contractId"])
        kind = "none"
        if cid and cid in title_ids:
            kind = "T"
        elif cid and cid in by_cno.index:
            kind = "A"
        else:
            lo, hi = r["budget"] * (1 - tol), r["budget"] * (1 + tol)
            cand = p[
                (p["approved_budget"].astype(float).between(lo, hi))
                | (p["contract_amount"].astype(float).between(lo, hi))
            ]
            if len(cand):
                kind = "C"
                dt = tokens(r["description"])
                if any(jaccard(dt, t) >= 0.3 for t in cand["_tok"]):
                    kind = "B"
        rows.append({"contractId": r["contractId"], "match": kind})
    return pd.DataFrame(rows)


def main(dpwh_path: str, phil_path: str) -> None:
    import duckdb

    df = load_dpwh(dpwh_path)
    pool = scoring_pool(df)
    labels = load_labels(ROOT / "data" / "coa_labels.csv")
    labeled_ids = set(labels["contract_id"])
    lab = pool[pool["contractId"].isin(labeled_ids)]
    rnd = pool[~pool["contractId"].isin(labeled_ids)].sample(200, random_state=0)

    safe = phil_path.replace("'", "''")
    phil = duckdb.sql(
        f"""SELECT procuring_entity_name, contract_no, notice_title, award_title,
                   approved_budget::DOUBLE AS approved_budget, contract_amount::DOUBLE AS contract_amount
            FROM read_parquet('{safe}')
            WHERE lower(procuring_entity_name) LIKE '%bulacan%'
              AND (lower(procuring_entity_name) LIKE '%public works%' OR lower(procuring_entity_name) LIKE '%dpwh%' OR lower(procuring_entity_name) LIKE '%engineering%')"""
    ).df()
    print(f"PhilGEPS rows kept (Bulacan DPWH entities): {len(phil):,}")
    print(phil["procuring_entity_name"].value_counts().head(10).to_string())

    out = ["# PhilGEPS join pilot", "", f"Run on {len(lab)} labeled pool projects and {len(rnd)} random unlabeled pool projects.", "", "| Group | n | T | A | B | C | none |", "|---|---|---|---|---|---|---|"]
    for name, part in (("labeled", lab), ("random", rnd)):
        m = match_projects(part, phil)["match"].value_counts()
        out.append(f"| {name} | {len(part)} | " + " | ".join(str(int(m.get(k, 0))) for k in ("T", "A", "B", "C", "none")) + " |")
    out += ["", "T: contract ID is the first token of a title. A: contract number equals contract ID. B: amount within 1% and title overlap. C: amount within 1% only.", ""]
    (ROOT / "results" / "philgeps_pilot.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
