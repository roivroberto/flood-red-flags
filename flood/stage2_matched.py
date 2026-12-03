"""Run the matched-control test for the simple flag scores. Usage: python -m flood.stage2_matched data/raw/dpwh.parquet"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from flood import baselines, rule2, rules
from flood.features import build_features
from flood.labels_v2 import load_hand_groups
from flood.loader import load_dpwh
from flood.matched import build_sets, permutation_p
from flood.pool import scoring_pool

ROOT = Path(__file__).resolve().parent.parent


def main(path: str) -> None:
    pool = scoring_pool(load_dpwh(path)).sort_values("contractId").reset_index(drop=True)
    F = build_features(pool)
    groups = load_hand_groups()
    groups = groups[groups["contract_id"].isin(set(pool["contractId"]))]
    scores = {
        "rule 1 (award fields)": rules.rule1_a(pool),
        "rule 2 (within budget band)": rule2.rule2(pool),
        "repeated budget": baselines.repeat_budget(pool),
        "biggest contractor (family share)": F["family_share"],
        "same start date count": F["same_start_other"],
        "budget (check: matching should remove it)": pool["budget"].astype(float),
    }
    rng = np.random.default_rng(5)
    variants = {
        "all candidates, weight 1 per group": (groups, 0.10),
        "unambiguous groups only": (groups[groups["n_candidates"] == 1], 0.10),
        "all candidates, budget within 3%": (groups, 0.03),
    }
    out = [
        "# Stage 5, analysis 1: matched controls",
        "",
        "Flags are candidates for review, not findings. Unlabeled does not mean clean.",
        "",
        "Each labeled contract is matched to up to 5 unlabeled pool projects of the same infra year with a budget within 10% (3% in the last table). "
        "The test asks whether the labeled project scores higher than its matches. One-sided permutation test inside matched sets, 20,000 draws. "
        "Exploratory: the author chose these scores after seeing version 1 results. "
        "The 10% tolerance was run first. Its budget check row showed labeled projects at slightly higher budgets, so the 3% tolerance was added and is the one the paper uses. Both are reported.",
        "",
    ]
    for name, (g, tol) in variants.items():
        sets = build_sets(pool, g, np.random.default_rng(11), tol=tol)
        out += [f"## {name} ({len(sets)} matched sets, {g['group_id'].nunique()} groups)", "",
                "| score | mean labeled minus controls | one-sided p |", "|---|---|---|"]
        for s, v in scores.items():
            obs, p = permutation_p(v.to_numpy(float), sets, rng)
            out.append(f"| {s} | {obs:+.4g} | {p:.3f} |")
        out.append("")
    (ROOT / "results" / "stage2_matched.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
