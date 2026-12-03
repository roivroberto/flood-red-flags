"""Benchmark on the audited pool, contractor-family split.

Usage: python -m flood.run_benchmark data/raw/dpwh.parquet
Writes results/benchmark.md, results/benchmark_groups.csv and assets/gain_curve.png.

Primary endpoint (fixed in advance, see docs/analysis-plan.md): the paired difference in tie-aware recall at
k=50 between the better fitted model and budget sort, under the contractor-family split.
One-sided sign-flip test over label groups. Every other number is exploratory.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from flood import baselines, bench, rule2, rules
from flood.features import FEATURES, LEAKY, build_features
from flood.hand_groups import load_hand_groups
from flood.loader import load_dpwh
from flood.pool import scoring_pool

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
K_MAIN = 50
N_FLIPS = 200_000
N_BOOT = 500
N_PLACEBO = 200
BUDGET_ONLY = ["log_budget", "budget_rel_year", "infra_year"]


def label_free(pool: pd.DataFrame) -> dict:
    return {
        "random": pd.Series(0.0, index=pool.index),  # one big tie: the tie-aware value is the random expectation
        "budget sort": baselines.budget(pool),
        "repeated budget": baselines.repeat_budget(pool),
        "biggest contractor": baselines.contractor_list(pool),
        "rule 1 (award fields)": rules.rule1_a(pool),
        "rule 2 (within budget band)": rule2.rule2(pool),
    }


def model_fns(F: pd.DataFrame, cols: list[str], tag: str = "") -> dict:
    X = F[cols].to_numpy(float)
    return {
        f"logistic{tag}": lambda tm, X=X: bench.fit_score(bench.make_lr, X, tm.astype(int)),
        f"boosted trees{tag}": lambda tm, X=X: bench.fit_score(bench.make_gbt, X, tm.astype(int)),
    }


def at(res: dict, name: str, k: int) -> np.ndarray:
    ks = list(res[name]["ks"])
    return res[name]["found"][:, ks.index(k)]


def sign_flip_p(d: np.ndarray, rng, n=N_FLIPS) -> float:
    """One-sided p for max over columns of mean(d). d is groups x models. Same flips for all models."""
    obs = d.mean(axis=0).max()
    signs = rng.choice([-1.0, 1.0], size=(n, d.shape[0]))
    null = (signs @ d / d.shape[0]).max(axis=1)
    return float((null >= obs - 1e-12).mean())


def bootstrap(B: bench.Bench, lf: dict, models: dict, n: int, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    out = {m: [] for m in models}
    for _ in range(n):
        draw = list(rng.choice(B.gids, size=len(B.gids), replace=True))
        r = B.run(lf, models, draw=draw, T=20, seed=int(rng.integers(1 << 30)))
        base = at(r, "budget sort", K_MAIN)
        for m in models:
            out[m].append(float((at(r, m, K_MAIN) - base).mean()))
    return {m: np.percentile(v, [2.5, 97.5]) for m, v in out.items()} | {"_raw": out}


def placebo_groups(pool: pd.DataFrame, groups: pd.DataFrame, rng) -> pd.DataFrame:
    """For each real candidate contract, draw an unlabeled project of the same year and similar budget."""
    labeled = set(groups["contract_id"])
    cand = pool[~pool["contractId"].isin(labeled)]
    used, rows = set(), []
    byid = pool.set_index("contractId")
    for _, r in groups.iterrows():
        b = byid.loc[r["contract_id"]]
        same_year = cand[(cand["infraYear"] == b["infraYear"]) & ~cand["contractId"].isin(used)]
        for tol in (0.05, 0.10, 0.25):
            ok = same_year[(same_year["budget"] / b["budget"] - 1).abs() <= tol]
            if len(ok):
                break
        else:
            ok = same_year.iloc[(same_year["budget"] - b["budget"]).abs().argsort()[:5]]
        pick = ok.iloc[int(rng.integers(len(ok)))]["contractId"]
        used.add(pick)
        rows.append({**r.to_dict(), "contract_id": pick})
    return pd.DataFrame(rows)


def main(path: str) -> None:
    df = load_dpwh(path)
    pool = scoring_pool(df).sort_values("contractId").reset_index(drop=True)
    F = build_features(pool, leaky=True)
    groups = load_hand_groups()
    B = bench.Bench(pool, groups)
    G = len(B.gids)
    lf = label_free(pool)
    fitted = model_fns(F, FEATURES)
    fitted |= {k: v for k, v in model_fns(F, BUDGET_ONLY, " (budget fields only)").items() if k.startswith("logistic")}
    fitted |= {k: v for k, v in model_fns(F, ["log_budget"], " (log budget only, setup check)").items() if k.startswith("logistic")}
    res = B.run(lf, fitted, T=300, seed=1)

    check = "logistic (log budget only, setup check)"
    assert np.allclose(at(res, check, K_MAIN), at(res, "budget sort", K_MAIN)), "setup check failed: a monotone fit must match budget sort"

    # PU bagging over the better of the two learners (by point estimate at k=50; exploratory)
    better = "logistic" if at(res, "logistic", K_MAIN).mean() >= at(res, "boosted trees", K_MAIN).mean() else "boosted trees"
    maker = bench.make_lr if better == "logistic" else bench.make_gbt
    X = F[FEATURES].to_numpy(float)
    pu_name = f"PU bagging ({better})"
    res |= B.run({}, {pu_name: lambda tm: bench.pu_bag_score(maker, X, tm.astype(int), 50, 0.3, 0)}, T=300, seed=2)

    # primary endpoint
    rng = np.random.default_rng(2026)
    base = at(res, "budget sort", K_MAIN)
    d = np.column_stack([at(res, m, K_MAIN) - base for m in ("logistic", "boosted trees")])
    best_i = int(d.mean(axis=0).argmax())
    best = ("logistic", "boosted trees")[best_i]
    p_primary = sign_flip_p(d, rng)
    boot = bootstrap(B, lf, model_fns(F, FEATURES), N_BOOT, 7)
    sd = d[:, best_i].std(ddof=1)
    mde = (1.645 + 0.842) * sd / np.sqrt(G)

    # negative control
    ctrl = {m: [] for m in ("logistic", "boosted trees")}
    prng = np.random.default_rng(99)
    for _ in range(N_PLACEBO):
        pg = placebo_groups(pool, B.groups[["group_id", "contract_id", "n_candidates", "family"]], prng)
        PB = bench.Bench(pool, pg)
        r = PB.run(lf, model_fns(F, FEATURES), T=20, seed=int(prng.integers(1 << 30)))
        b0 = at(r, "budget sort", K_MAIN)
        for m in ctrl:
            ctrl[m].append(float((at(r, m, K_MAIN) - b0).mean()))

    # leakage demonstration
    leak = B.run({"rule 1 B (uses status and progress)": rules.rule1_b(pool), "budget sort": lf["budget sort"]},
                 model_fns(F, FEATURES + LEAKY, " + status and progress"), T=300, seed=3)

    write(pool, B, res, leak, best, d, p_primary, boot, mde, ctrl, pu_name, G, lf)


def fmt_ci(ci):
    return f"{ci[0]:+.3f} to {ci[1]:+.3f}"


def write(pool, B, res, leak, best, d, p, boot, mde, ctrl, pu_name, G, lf):
    names = [n for n in res]
    out = [
        "# Benchmark on the audited pool",
        "",
        "Flags are candidates for review, not findings. COA findings are audit allegations. Unlabeled does not mean clean.",
        "",
        f"Pool: {len(pool)} Bulacan 1st DEO flood control projects. Label groups: {G} (hand-built, with a contract ID in the pool). "
        "A group is found at k if its best ranked candidate is in the top k. Ties are broken at random and every number is the "
        "expected value over 300 random tie-breaks.",
        "",
        "Split: contractor family. Folds are Contractor A, B, C and one fold of all smaller families. Each fold is ranked by models "
        "trained on the other folds, with the training labels removed from the ranking pool. Every method uses the same fold pools.",
        "",
        "## Primary endpoint",
        "",
        f"Paired difference in recall at k={K_MAIN}, better fitted model minus budget sort. The better fitted model is {best} "
        f"(the larger mean difference of the two, and the test accounts for that choice).",
        "",
        "| model | mean difference | groups | bootstrap 95% interval | ",
        "|---|---|---|---|",
    ]
    for i, m in enumerate(("logistic", "boosted trees")):
        out.append(f"| {m} | {d[:, i].mean():+.3f} | {d[:, i].mean() * G:+.1f} of {G} | {fmt_ci(boot[m])} |")
    out += [
        "",
        f"One-sided sign-flip p-value over label groups: **{p:.3f}**. The bootstrap resamples label groups and refits each model on every draw ({N_BOOT} draws).",
        f"Smallest difference this data could detect (80% power, one-sided 5%, groups treated as independent): about {mde:+.3f}, or {mde * G:.1f} groups of {G}. "
        "Groups in one contractor family are not independent, so the true threshold is larger.",
        "",
        "## Recall by method (exploratory)",
        "",
        "| method | k=43 (5%) | k=50 | k=100 | average precision |",
        "|---|---|---|---|---|",
    ]
    for n in names:
        row = " | ".join(f"{at(res, n, k).mean():.3f}" for k in (43, 50, 100))
        out.append(f"| {n} | {row} | {res[n]['ap']:.3f} |")
    out += [
        "",
        "Average precision is computed inside each fold pool and averaged by group, so the random row is its reference.",
        "The setup-check row ranks by a logistic fit on log budget alone. It must equal budget sort, because the fit is monotone in budget. It does, which supports the split and the tie handling.",
        "",
    ]
    out += ["## Recall at k=50 by fold (exploratory)", "", "| method | " + " | ".join(B.folds) + " |", "|---|" + "---|" * len(B.folds)]
    gf = np.array([B.fold[g] for g in B.gids])
    for n in names:
        a = at(res, n, K_MAIN)
        out.append(f"| {n} | " + " | ".join(f"{a[gf == f].mean():.3f} ({(gf == f).sum()})" for f in B.folds) + " |")
    out += [
        "",
        "## Negative control",
        "",
        f"{N_PLACEBO} placebo label sets. Each real candidate contract is swapped for an unlabeled project of the same year and a budget within 5% "
        "(widened if none), keeping the fold of the real group. The whole pipeline ran on each set. The table shows the paired difference against budget sort at "
        f"k={K_MAIN}.",
        "",
        "| model | placebo mean | placebo 2.5th to 97.5th percentile | real result | placebo draws at or above the real result |",
        "|---|---|---|---|---|",
    ]
    for i, m in enumerate(("logistic", "boosted trees")):
        v = np.array(ctrl[m])
        real = d[:, i].mean()
        out.append(f"| {m} | {v.mean():+.3f} | {np.percentile(v, 2.5):+.3f} to {np.percentile(v, 97.5):+.3f} | {real:+.3f} | {(v >= real).mean():.3f} |")
    out += ["", "## Leakage demonstration", "",
            "Status and progress are cited in COA findings, so they are not predictors. This table shows whether adding them changes the result. A gain would be a leak, not a finding.",
            "", "| method | k=43 | k=50 | k=100 |", "|---|---|---|---|"]
    for n in leak:
        out.append(f"| {n} | " + " | ".join(f"{at(leak, n, k).mean():.3f}" for k in (43, 50, 100)) + " |")
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "benchmark.md").write_text("\n".join(out) + "\n")
    rows = []
    for n in names:
        for i, g in enumerate(B.gids):
            rows.append({"method": n, "group_id": g, "family": B.family[g], "found_k50": at(res, n, 50)[i], "found_k100": at(res, n, 100)[i]})
    pd.DataFrame(rows).to_csv(ROOT / "results" / "benchmark_groups.csv", index=False)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    ks = list(res["random"]["ks"])
    for n in ("random", "budget sort", "rule 1 (award fields)", "logistic", "boosted trees", pu_name):
        ax.plot(ks, res[n]["found"].mean(axis=0), label=n)
    ax.set_xlabel("top k projects")
    ax.set_ylabel("share of label groups found")
    ax.set_title("Gain curve, contractor-family split")
    ax.legend(fontsize=7)
    fig.tight_layout()
    (ROOT / "assets").mkdir(exist_ok=True)
    fig.savefig(ROOT / "assets" / "gain_curve.png", dpi=150)
    print("\n".join(out))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
