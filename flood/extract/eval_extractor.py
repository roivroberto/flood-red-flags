"""Consistency check: does the frozen extractor and matcher reproduce the hand-built answer key?

This is not a validation. The extractor was written after the hand labels were made,
and the sources are the articles behind those labels. It shows that the pipeline finds
the known rows. Only new sources test it.

Usage: python -m flood.extract.eval_extractor
Writes results/extractor_check.md
"""

from __future__ import annotations

import pandas as pd

from flood.extract.extractor import ROOT


def load_hand(path) -> pd.DataFrame:
    """One row per candidate contract. Row ids may be numbers or H1, H2."""
    raw = pd.read_csv(path, dtype=str)
    rows = [
        {"group_id": r["row"], "contract_id": c.strip()}
        for _, r in raw.iterrows()
        if isinstance(r["contract_id"], str)
        for c in r["contract_id"].split("|")
        if c.strip()
    ]
    return pd.DataFrame(rows)


def split_ids(s) -> set[str]:
    return set() if pd.isna(s) or not str(s) else set(str(s).split("|"))


def check(cands: pd.DataFrame, hand: pd.DataFrame) -> dict:
    pipe = {str(r.group_id): split_ids(r.contract_ids) for r in cands.itertuples()}
    hand_groups = hand.groupby("group_id")["contract_id"].apply(set).to_dict()
    found, top_ok = 0, 0
    for gid, ids in hand_groups.items():
        hits = [p for p, c in pipe.items() if c & ids]
        found += bool(hits)
        for p in hits:
            first = str(cands.loc[cands.group_id == p, "contract_ids"].iloc[0]).split("|")[0]
            top_ok += first in ids
    all_hand = set().union(*hand_groups.values())
    prec_ok = sum(1 for c in pipe.values() if c & all_hand)
    return {
        "hand_groups": len(hand_groups),
        "recovered": found,
        "top_candidate_correct": top_ok,
        "pipeline_groups": len(pipe),
        "pipeline_groups_with_hand_match": prec_ok,
        "pipeline_groups_no_candidates": sum(1 for c in pipe.values() if not c),
    }


def main() -> None:
    cands = pd.read_csv(ROOT / "data" / "extracted_candidates.csv", dtype=str)
    hand = load_hand(ROOT / "data" / "coa_labels.csv")
    hold = load_hand(ROOT / "data" / "coa_labels_holdout.csv")
    res = {"original 37 groups": check(cands, hand), "5 holdout groups": check(cands, hold)}
    lines = ["# Extractor consistency check", "", "A consistency check, not a validation. The extractor was written after the hand labels, so a pass shows only that known rows reappear.", ""]
    for name, r in res.items():
        lines.append(f"## {name}")
        lines += [f"- {k.replace('_', ' ')}: {v}" for k, v in r.items()]
        lines.append("")
    (ROOT / "results" / "extractor_check.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
