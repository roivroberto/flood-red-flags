"""Score the holdout label groups once. Descriptive only.

Holdout groups: COA-named Bulacan 1st DEO projects found after all rules were
frozen (data/coa_labels_holdout.csv). Groups with status duplicate_of_existing
are excluded. The 45 original label contracts are NOT removed from the pool;
they are ordinary pool projects here.

Usage: python -m flood.holdout data/raw/dpwh.parquet
"""

from __future__ import annotations

import subprocess
import sys

import numpy as np
import pandas as pd

from flood import baselines, rule2, rules
from flood.evaluate import KS, ROOT, positions
from flood.loader import load_dpwh
from flood.pool import scoring_pool

HOLDOUT = ROOT / "data" / "coa_labels_holdout.csv"
N_SHUFFLES = 10_000
N_TIE = 1000
METHODS = {
    "rule 2": rule2.rule2,
    "rule 1 A": rules.rule1_a,
    "rule 1 B": rules.rule1_b,
    "budget": baselines.budget,
    "contractor list": baselines.contractor_list,
}


def load_holdout(path=HOLDOUT):
    raw = pd.read_csv(path, dtype=str)
    status = raw["status"]
    kept = raw[status.isin(["matched", "ambiguous"])]
    groups = {r["row"]: [i.strip() for i in r["contract_id"].split("|") if i.strip()] for _, r in kept.iterrows()}
    excluded = {r["row"]: r["status"] for _, r in raw[~status.isin(["matched", "ambiguous"])].iterrows()}
    return groups, excluded


def git_hash(path):
    return subprocess.run(["git", "log", "-1", "--format=%h", "--", path], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def main(parquet):
    pool = scoring_pool(load_dpwh(parquet)).sort_values("contractId").reset_index(drop=True)
    groups, excluded = load_holdout()
    idx = {c: i for i, c in enumerate(pool["contractId"])}
    members, outside = [], []
    for g, ids in groups.items():
        m = [idx[c] for c in ids if c in idx]
        (members if m else outside).append(m if m else g)
    n = len(members)

    rng = np.random.default_rng(99)
    rand = {k: [] for k in KS}
    for _ in range(N_SHUFFLES):
        pos = rng.permutation(len(pool)) + 1
        best = np.array([pos[m].min() for m in members])
        for k in KS:
            rand[k].append(int((best <= k).sum()))

    rows = {}
    for name, fn in METHODS.items():
        score = fn(pool)
        seed0 = positions(score, 0)
        b0 = np.array([seed0[m].min() for m in members])
        tie = {k: [] for k in KS}
        for s in range(N_TIE):
            pos = positions(score, s)
            b = np.array([pos[m].min() for m in members])
            for k in KS:
                tie[k].append(int((b <= k).sum()))
        rows[name] = {k: (int((b0 <= k).sum()), np.mean(tie[k]), score.nunique()) for k in KS}

    out = [
        "# Holdout check", "",
        f"Descriptive check on {n} groups found after the rules were frozen. Too few to confirm anything. Flags are candidates for review. COA findings are allegations, not court rulings.", "",
        f"- Git commit of flood/rules.py: {git_hash('flood/rules.py')}; flood/rule2.py: {git_hash('flood/rule2.py')}",
        f"- Scoring pool: {len(pool):,} projects (same pool as the main evaluation). The 45 original label contracts were not removed from the pool; they are ordinary pool projects here.",
        f"- Holdout groups scored: {n} (source rows {', '.join(groups)}). Excluded as duplicate_of_existing: {', '.join(k for k, v in excluded.items()) or 'none'}. Outside the pool: {', '.join(outside) or 'none'}.",
        "- A group is found at k if its best ranked candidate is in the top k. Counts only; no p-values and no per-family breakdown.",
        f"- Scored once. Ties broken by a seeded shuffle; the tie-break column averages {N_TIE} tie-break seeds. Random reference: mean over {N_SHUFFLES:,} shuffles of the pool.", "",
    ]
    for k in KS:
        out += [f"## k = {k} ({n} groups)", "", f"| method | found of {n} (seed-0 tie-break) | mean found over {N_TIE} tie-break seeds | distinct scores |", "|---|---|---|---|"]
        r = np.array(rand[k])
        out.append(f"| random reference | n/a | {r.mean():.2f} (2.5th to 97.5th percentile {np.percentile(r, 2.5):.0f} to {np.percentile(r, 97.5):.0f}) | n/a |")
        for name in METHODS:
            f0, tm, nd = rows[name][k]
            out.append(f"| {name} | {f0} | {tm:.2f} | {nd} |")
        out.append("")
    text = "\n".join(out)
    (ROOT / "results" / "holdout.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
