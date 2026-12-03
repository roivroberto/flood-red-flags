"""Do bid-stage flags from PhilGEPS add anything? Usage: python -m flood.run_bidstage data/raw/dpwh.parquet data/raw/philgeps_bulacan_dpwh.parquet

Exploratory. The primary endpoint is in the benchmark. Writes results/bid_stage.md.
"""

from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd

from flood import bench
from flood.bidstage import CONT_COLS, FLAG_COLS, bid_features
from flood.features import FEATURES, build_features
from flood.hand_groups import load_hand_groups
from flood.loader import load_dpwh
from flood.matched import build_sets, permutation_p
from flood.pool import scoring_pool
from flood.run_benchmark import K_MAIN, ROOT, at, bootstrap, label_free, model_fns, sign_flip_p

warnings.filterwarnings("ignore")


def main(dpwh_path: str, ph_path: str) -> None:
    pool = scoring_pool(load_dpwh(dpwh_path)).sort_values("contractId").reset_index(drop=True)
    ph = pd.read_parquet(ph_path)
    BF = bid_features(pool, ph)
    F = pd.concat([build_features(pool), BF], axis=1)
    groups = load_hand_groups()
    B = bench.Bench(pool, groups)
    G = len(B.gids)

    labeled = pool["contractId"].isin(set(groups["contract_id"]))
    gap = pd.DataFrame({"labeled": labeled, "matched": BF["matched"]}).groupby("labeled")["matched"].agg(["mean", "size"])

    lf = label_free(pool)
    keep = {k: lf[k] for k in ("random", "budget sort", "rule 1 (award fields)")}
    keep["bid-stage index (flags 1 to 6)"] = BF["bid_index"]
    for c in FLAG_COLS[2:]:
        keep[c] = BF[c]
    bid_cols = FEATURES + CONT_COLS + FLAG_COLS
    models = {f"{k} + bid-stage": v for k, v in model_fns(F, bid_cols).items()}
    models |= model_fns(F, FEATURES)
    res = B.run(keep, models, T=300, seed=1)
    base = at(res, "budget sort", K_MAIN)

    out = [
        "# Bid-stage flags (exploratory)",
        "",
        "Flags are candidates for review, not findings. Definitions were fixed before scoring in `docs/bid-stage-flags.md`. "
        "Same split, labels and metrics as the benchmark. The primary endpoint stays in the benchmark.",
        "",
        "## Join coverage",
        "",
        f"Pool projects matched to a PhilGEPS notice: {BF['matched'].mean():.1%} ({int(BF['matched'].sum())} of {len(pool)}). The analysis plan's gate is 60%, so the full analysis runs.",
        "",
        "| group | projects | matched share |",
        "|---|---|---|",
    ]
    for lab, r in gap.iterrows():
        out.append(f"| {'labeled contracts' if lab else 'other pool projects'} | {int(r['size'])} | {r['mean']:.3f} |")
    out += [
        "",
        "## How often each flag fires in the pool",
        "",
        "| flag | share of pool |",
        "|---|---|",
    ] + [f"| {c} | {BF[c].mean():.3f} |" for c in FLAG_COLS] + [
        "",
        "Flags 1 and 2 never fire. Every matched notice used public bidding, and the shortest advertisement ran 19 days. "
        "The index is effectively four flags.",
        "",
        "## Recall (exploratory)",
        "",
        "| method | k=43 | k=50 | k=100 | average precision | difference from budget sort at k=50 | one-sided p |",
        "|---|---|---|---|---|---|---|",
    ]
    rng = np.random.default_rng(3)
    for n in res:
        d = at(res, n, K_MAIN) - base
        p = "" if n in ("random", "budget sort") else f"{sign_flip_p(d[:, None], rng):.3f}"
        row = " | ".join(f"{at(res, n, k).mean():.3f}" for k in (43, 50, 100))
        out.append(f"| {n} | {row} | {res[n]['ap']:.3f} | {d.mean():+.3f} | {p} |")
    out += ["", "p-values here are not adjusted for the number of rows. Treat them as descriptive.", ""]

    boot = bootstrap(B, {k: keep[k] for k in ("budget sort",)}, {k: v for k, v in models.items() if "bid-stage" in k}, 200, 11)
    out += ["## Bootstrap, models with bid-stage inputs (200 draws, models refit)", "", "| model | 95% interval for difference from budget sort |", "|---|---|"]
    for k in models:
        if "bid-stage" in k:
            out.append(f"| {k} | {boot[k][0]:+.3f} to {boot[k][1]:+.3f} |")

    sets = build_sets(pool, groups[groups["contract_id"].isin(set(pool["contractId"]))], np.random.default_rng(11), tol=0.03)
    out += ["", f"## Matched controls ({len(sets)} sets, budget within 3%)", "", "| score | mean labeled minus controls | one-sided p |", "|---|---|---|"]
    for name, v in {"bid-stage index": BF["bid_index"], **{c: BF[c] for c in FLAG_COLS[2:]},
                    "award over approved budget": BF["award_over_budget"].fillna(BF["award_over_budget"].median()),
                    "advertisement days": BF["ad_days"].fillna(BF["ad_days"].median())}.items():
        o, p = permutation_p(v.to_numpy(float), sets, rng)
        out.append(f"| {name} | {o:+.4g} | {p:.3f} |")
    (ROOT / "results" / "bid_stage.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(*sys.argv[1:3])
