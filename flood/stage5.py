"""Stage 5, analysis 2: Rosenbaum bounds on the matched-control test. Usage: python -m flood.stage5 data/raw/dpwh.parquet data/raw/philgeps_bulacan_dpwh.parquet

Writes results/stage5.md. Exploratory: the scores were chosen after seeing version 1 results.
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from flood import rule2, rules
from flood.bidstage import bid_features
from flood.features import build_features
from flood.labels_v2 import load_hand_groups
from flood.loader import load_dpwh
from flood.matched import build_sets
from flood.network import network_features
from flood.pool import scoring_pool
from flood.rosenbaum import critical_gamma
from flood.stage2 import ROOT


def main(dpwh_path: str, ph_path: str) -> None:
    df = load_dpwh(dpwh_path)
    pool = scoring_pool(df).sort_values("contractId").reset_index(drop=True)
    F = build_features(pool)
    BF = bid_features(pool, pd.read_parquet(ph_path))
    N = network_features(pool, df)
    scores = {
        "contractor share of the pool": F["family_share"],
        "same start date count": F["same_start_other"],
        "rule 1 (award fields)": rules.rule1_a(pool),
        "rule 2 (within budget band)": rule2.rule2(pool),
        "dominant winner flag": BF["f_dominant_winner"],
        "bid-stage index": BF["bid_index"],
        "office dependence on contractor": N["net_office_dependence"].fillna(N["net_office_dependence"].median()),
        "budget (check)": pool["budget"].astype(float),
    }
    groups = load_hand_groups()
    groups = groups[groups["contract_id"].isin(set(pool["contractId"]))]
    variants = {
        "unambiguous groups, budget within 3%": (groups[groups["n_candidates"] == 1], 0.03),
        "all candidates, budget within 3%": (groups, 0.03),
    }
    rng = np.random.default_rng(8)
    out = [
        "# Stage 5, analysis 2: Rosenbaum bounds (exploratory)",
        "",
        "Flags are candidates for review, not findings. Unlabeled does not mean clean.",
        "",
        "Gamma is the odds by which a hidden factor could make one project in a matched set more likely to be the labeled one than another. "
        "The table gives the p-value if matching is perfect (Gamma = 1) and the smallest Gamma where the result stops being significant at 5%, one-sided. "
        "'never' means it stays significant up to Gamma = 10. A Gamma near 1 means a small hidden bias would erase the result. "
        "This bounds selection on unobserved factors. It cannot separate being named from being fraudulent.",
        "",
    ]
    for name, (g, tol) in variants.items():
        sets = build_sets(pool, g, np.random.default_rng(11), tol=tol)
        out += [f"## {name} ({len(sets)} matched sets)", "", "| score | p at Gamma = 1 | Gamma where p passes 0.05 |", "|---|---|---|"]
        for s, v in scores.items():
            p1, gc = critical_gamma(v.to_numpy(float), sets, rng)
            out.append(f"| {s} | {p1:.3f} | {'never' if np.isinf(gc) else gc} |")
        out.append("")
    out.append("The 'budget (check)' row should show no effect, because matching holds budget nearly fixed.")
    (ROOT / "results" / "stage5.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(*sys.argv[1:3])
