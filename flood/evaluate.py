"""Evaluate baselines and rule 1 against COA label groups, per the analysis plan.

Usage: python -m flood.evaluate data/raw/dpwh.parquet

A group is found at k if its best ranked candidate (main) or worst ranked
candidate (strict) is in the top k. Only candidates inside the pool are ranked.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta

from flood import baselines, rules
from flood.labels import load_labels
from flood.loader import load_dpwh
from flood.pool import scoring_pool

ROOT = Path(__file__).resolve().parent.parent
LABELS = ROOT / "data" / "coa_labels.csv"
KS = (50, 100)
N_SHUFFLES = 10_000
DOWNLOAD_DATE = "2026-12-02 (Asia/Manila)"
METHODS = {
    "random (seed 0)": lambda p: baselines.random_score(p, 0),
    "budget": baselines.budget,
    "repeat budget": baselines.repeat_budget,
    "contractor list": baselines.contractor_list,
    "rule 1 A": rules.rule1_a,
    "rule 1 B": rules.rule1_b,
}


def positions(score: pd.Series, seed: int = 0) -> np.ndarray:
    """1-based rank position of each pool row; ties broken by a seeded shuffle."""
    tiebreak = np.random.default_rng(seed).permutation(len(score))
    order = np.lexsort((tiebreak, -score.to_numpy()))
    pos = np.empty(len(score), dtype=int)
    pos[order] = np.arange(1, len(score) + 1)
    return pos


def group_idx(pool: pd.DataFrame, labels: pd.DataFrame):
    idx = {cid: i for i, cid in enumerate(pool["contractId"])}
    gids, members, fams, amb = [], [], [], []
    for gid, g in labels.groupby("group_id"):
        m = [idx[c] for c in g["contract_id"] if c in idx]
        if m:
            gids.append(gid)
            members.append(m)
            fams.append(g["family"].iloc[0])
            amb.append(g["n_candidates"].iloc[0] > 1)
    return gids, members, np.array(fams), np.array(amb)


def found(pos: np.ndarray, members, k: int, strict: bool) -> np.ndarray:
    f = max if strict else min
    return np.array([f(pos[m]) <= k for m in members])


def random_reference(n: int, members, mask: np.ndarray, rng) -> dict:
    out = {(k, s): [] for k in KS for s in (False, True)}
    sel = [m for m, keep in zip(members, mask) if keep]
    for _ in range(N_SHUFFLES):
        pos = rng.permutation(n) + 1
        best = np.array([pos[m].min() for m in sel])
        worst = np.array([pos[m].max() for m in sel])
        for k in KS:
            out[(k, False)].append((best <= k).sum())
            out[(k, True)].append((worst <= k).sum())
    return {key: (np.mean(v), *np.percentile(v, [2.5, 97.5])) for key, v in out.items()}


N_TIE_SEEDS = 1000
TIE_METHODS = ["rule 1 A", "rule 1 B", "repeat budget", "repeat budget (exact)", "contractor list"]


def tiebreak_table(pool, members, n_groups):
    """Found count (main rule) over 1,000 different tie-break seeds: mean and 2.5/97.5 percentiles."""
    fns = dict(METHODS, **{"repeat budget (exact)": baselines.repeat_budget_exact})
    lines = [
        f"| method | k | seed-0 found | mean found over {N_TIE_SEEDS} tie-break seeds | 2.5th percentile | 97.5th percentile | distinct scores |",
        "|---|---|---|---|---|---|---|",
    ]
    for name in TIE_METHODS:
        score = fns[name](pool)
        counts = {k: [] for k in KS}
        for seed in range(N_TIE_SEEDS):
            pos = positions(score, seed)
            for k in KS:
                counts[k].append(int(found(pos, members, k, False).sum()))
        seed0 = positions(score, 0)
        for k in KS:
            v = np.array(counts[k])
            lo, hi = np.percentile(v, [2.5, 97.5])
            lines.append(
                f"| {name} | {k} | {int(found(seed0, members, k, False).sum())} | {v.mean():.2f} | {lo:.0f} | {hi:.0f} | {score.nunique()} |"
            )
    return "\n".join(lines)


def cp(x: int, n: int):
    lo = 0.0 if x == 0 else beta.ppf(0.025, x, n - x + 1)
    hi = 1.0 if x == n else beta.ppf(0.975, x + 1, n - x)
    return lo, hi


def overall_table(res, ref, k, n_groups, strict):
    lines = [
        f"| method | found / {n_groups} | recall | lift over random |",
        "|---|---|---|---|",
    ]
    mean, lo, hi = ref[(k, strict)]
    lines.append(f"| random reference (10,000 shuffles) | mean {mean:.2f} (95% range {lo:.0f} to {hi:.0f}) | {mean / n_groups:.3f} | 1.00 |")
    for name, f in res.items():
        x = int(f[(k, strict)].sum())
        lift = x / mean if mean else float("nan")
        lines.append(f"| {name} | {x} | {x / n_groups:.3f} | {lift:.2f} |")
    return "\n".join(lines)


def family_table(res, fams, k, strict):
    names = list(res)
    lines = ["| family | groups | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
    for fam in sorted(set(fams), key=lambda x: (-(fams == x).sum(), x)):
        m = fams == fam
        n = int(m.sum())
        cells = []
        for name in names:
            x = int(res[name][(k, strict)][m].sum())
            if n >= 3:
                lo, hi = cp(x, n)
                cells.append(f"{x}/{n} ({lo:.2f} to {hi:.2f})")
            else:
                cells.append(f"{x}/{n}")
        lines.append(f"| {fam} | {n} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main(path: str) -> None:
    df = load_dpwh(path)
    pool = scoring_pool(df).sort_values("contractId").reset_index(drop=True)
    labels = load_labels(LABELS)
    gids, members, fams, amb = group_idx(pool, labels)
    n_groups = len(gids)
    all_mask = np.ones(n_groups, dtype=bool)
    rng = np.random.default_rng(12345)
    ref_all = random_reference(len(pool), members, all_mask, rng)
    ref_sens = random_reference(len(pool), members, ~amb, rng)

    res = {}
    for name, fn in METHODS.items():
        pos = positions(fn(pool))
        res[name] = {(k, s): found(pos, members, k, s) for k in KS for s in (False, True)}

    commit = subprocess.run(
        ["git", "log", "-1", "--format=%h", "--", "flood/rules.py"], cwd=ROOT, capture_output=True, text=True
    ).stdout.strip()

    out = [
        "# Results: baselines and rule 1",
        "",
        f"- Scoring pool: {len(pool):,} projects",
        f"- Label groups scored: {n_groups} (with a contract ID, inside the pool); ambiguous groups: {int(amb.sum())}",
        f"- Data download date: {DOWNLOAD_DATE}",
        f"- Git commit of flood/rules.py: {commit}",
        "",
        "Flags are candidates for review. COA findings are audit allegations, not court rulings. Unlabeled does not mean clean.",
        "",
        "Main rule: a group is found at k if its best ranked candidate is in the top k. Strict: its worst ranked candidate is. "
        "Random reference: mean found count over 10,000 shuffles of the pool with the same rule. "
        "Family cells are found/groups; families with 3 or more groups add an exact Clopper-Pearson 95% interval. "
        "Rule 1 and the baselines were not tuned on these results.",
    ]
    for k in KS:
        out += ["", f"## Overall, k = {k}", "", "### Main (best ranked candidate)", "", overall_table(res, ref_all, k, n_groups, False)]
        out += ["", "### Strict (worst ranked candidate)", "", overall_table(res, ref_all, k, n_groups, True)]
    out += [
        "", "## Tie-break sensitivity (main rule)", "",
        "Ties are broken by a seeded shuffle (seed 0 in the tables above). This table reruns the tied methods with 1,000 different tie-break seeds.",
        "", tiebreak_table(pool, members, n_groups),
    ]
    for k in KS:
        out += ["", f"## By contractor family, k = {k} (main rule)", "", family_table(res, fams, k, False)]
    out += ["", "## Sensitivity: the 7 ambiguous groups removed"]
    n_s = int((~amb).sum())
    sub = {name: {key: v[~amb] for key, v in d.items()} for name, d in res.items()}
    for k in KS:
        out += ["", f"### k = {k}, main rule, {n_s} groups", "", overall_table(sub, ref_sens, k, n_s, False)]
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "results.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
