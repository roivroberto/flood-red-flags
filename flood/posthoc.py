"""Post-hoc reporting fixes after a reviewer pass. Nothing here changes rule 1, k, labels or the pool rule.

Adds: expected found over tie-break seeds, per-family random reference and lift,
one-sided P(random >= x), precision lower bound, exact-match repeat-budget baseline,
the original 792-project pool, and a drop-one-indicator ablation (exploratory only).

Usage: python -m flood.posthoc data/raw/dpwh.parquet
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from flood import baselines, rules
from flood.evaluate import KS, LABELS, ROOT, cp, group_idx, positions
from flood.labels import load_labels
from flood.loader import load_dpwh
from flood.pool import scoring_pool

N_TIE = 1000
N_SHUF = 10_000

METHODS = {
    "budget": baselines.budget,
    "repeat budget (rounded 100k)": baselines.repeat_budget,
    "repeat budget (exact)": baselines.repeat_budget_exact,
    "contractor list": baselines.contractor_list,
    "rule 1 A": rules.rule1_a,
    "rule 1 B": rules.rule1_b,
}


def best_worst(pos, members):
    return np.array([pos[m].min() for m in members]), np.array([pos[m].max() for m in members])


def random_matrix(n, members, rng):
    best = np.empty((N_SHUF, len(members)), dtype=int)
    worst = np.empty_like(best)
    for i in range(N_SHUF):
        b, w = best_worst(rng.permutation(n) + 1, members)
        best[i], worst[i] = b, w
    return best, worst


def expected_found(score, members, seeds):
    """Mean over tie-break seeds of the per-group found indicator, for each k and rule (main/strict)."""
    out = {(k, s): np.zeros(len(members)) for k in KS for s in (False, True)}
    prec = {k: 0.0 for k in KS}
    labeled = np.zeros(len(score), dtype=bool)
    for m in members:
        labeled[m] = True
    for t in seeds:
        pos = positions(score, t)
        b, w = best_worst(pos, members)
        for k in KS:
            out[(k, False)] += b <= k
            out[(k, True)] += w <= k
            prec[k] += (labeled & (pos <= k)).sum() / k
    return {key: v / len(seeds) for key, v in out.items()}, {k: v / len(seeds) for k, v in prec.items()}


def run_pool(pool, labels, title):
    pool = pool.sort_values("contractId").reset_index(drop=True)
    gids, members, fams, amb = group_idx(pool, labels)
    ng = len(gids)
    rng = np.random.default_rng(777)
    rb, rw = random_matrix(len(pool), members, rng)
    seeds = range(N_TIE)
    res, prec = {}, {}
    for name, fn in METHODS.items():
        res[name], prec[name] = expected_found(fn(pool), members, seeds)

    out = [f"## {title}", "", f"Pool {len(pool)} projects, {ng} label groups, expected found averaged over {N_TIE} tie-break seeds.", ""]
    for k in KS:
        for strict, label in ((False, "main"), (True, "strict")):
            rand = (rw if strict else rb) <= k
            tot = rand.sum(axis=1)
            out += [f"### Overall, k = {k}, {label}", "",
                    f"| method | expected found / {ng} | lift | P(random >= found) | precision lower bound (labeled contracts in top {k} / {k}) |",
                    "|---|---|---|---|---|",
                    f"| random reference | {tot.mean():.2f} (95% range {np.percentile(tot, 2.5):.0f} to {np.percentile(tot, 97.5):.0f}) | 1.00 | | |"]
            for name in METHODS:
                x = res[name][(k, strict)].sum()
                p = (tot >= round(x)).mean()
                out.append(f"| {name} | {x:.2f} | {x / tot.mean():.2f} | {p:.3f} | {prec[name][k]:.3f} |")
            out.append("")
    for k in KS:
        rand = rb <= k
        out += [f"### By family, k = {k}, main rule (expected found / groups, lift over the family's random mean; interval is Clopper-Pearson on the rounded count, families with 3+ groups)", "",
                "| family | groups | random mean | " + " | ".join(METHODS) + " |", "|---|---|---|" + "---|" * len(METHODS)]
        for fam in sorted(set(fams), key=lambda f: (-(fams == f).sum(), f)):
            m = fams == fam
            rmean = rand[:, m].sum(axis=1).mean()
            cells = []
            for name in METHODS:
                x = res[name][(k, False)][m].sum()
                c = f"{x:.1f}/{m.sum()} (lift {x / rmean:.2f}"
                if m.sum() >= 3:
                    lo, hi = cp(int(round(x)), int(m.sum()))
                    c += f"; {lo:.2f} to {hi:.2f}"
                cells.append(c + ")")
            out.append(f"| {fam} | {m.sum()} | {rmean:.2f} | " + " | ".join(cells) + " |")
        out.append("")
    return out, pool, members


def ablation(pool, members):
    pool = pool.sort_values("contractId").reset_index(drop=True)
    ia, ib = rules._indicators_a(pool), rules._indicators_b(pool)
    full = pd.concat([ia, ib], axis=1)
    out = ["## Drop-one-indicator ablation (exploratory, descriptive only, current pool, main rule, expected found over tie-breaks)", "",
           "| score | k=50 | k=100 |", "|---|---|---|"]
    variants = {"A (a-d)": list("abcd"), "B (a-g)": list("abcdefg")}
    for vname, cols in variants.items():
        base = full[cols].sum(axis=1).astype(float)
        row = [expected_found(base, members, range(300))[0][(k, False)].sum() for k in KS]
        out.append(f"| {vname} full | {row[0]:.2f} | {row[1]:.2f} |")
        for c in cols:
            s = full[[x for x in cols if x != c]].sum(axis=1).astype(float)
            row = [expected_found(s, members, range(300))[0][(k, False)].sum() for k in KS]
            out.append(f"| {vname} without ({c}) | {row[0]:.2f} | {row[1]:.2f} |")
    return out + [""]


def main(path):
    df = load_dpwh(path)
    labels = load_labels(LABELS)
    cur = scoring_pool(df)
    orig = cur[cur["startDate"].notna()]
    head = [
        "# Post-hoc reporting fixes (not fixed in advance)", "",
        "Added after a reviewer pass over results.md. Rule 1, k, labels, the family merges and the pool rule are unchanged; "
        "every method gets the same treatment. results.md (seed-0 tie-break) is kept as the table fixed in advance. "
        "Flags are candidates for review. COA findings are audit allegations, not court rulings. Unlabeled does not mean clean.", "",
        "Caveats the reviewer raised:",
        "- Rule 1 scores are integers, so large groups of projects tie. The seed-0 numbers in results.md depend on that one shuffle; the expected-found numbers here average over tie-breaks.",
        "- The pool rule was changed (kept unstarted projects, 792 to 860) after seeing that label row 7 fell outside it, so that change was label-informed. Results on the original 792-project pool are below.",
        "- The family merges (joint ventures) and the rule 1 indicator ideas were written after the label file existed. Rule 1 was committed before it was scored, but it was not written fully blind.",
        "- Contractor C hits come from contractor identity (it is the only family above 10% of the pool, and many of its projects share a start date), not from missing start dates. Its 5 groups are effectively one observation.",
        "- Budget sort is likely a selection effect: COA audits and coverage favor large contracts. It is not a fraud signal.",
        "- Variant B uses status and progress from a 2026 snapshot that may have been updated after the audit news. Variant A is primary, B secondary.",
        "- 37 groups, mostly from three families. Pooled numbers have wide random ranges.", ""]
    body, pool_c, members_c = run_pool(cur, labels, "Current pool (860)")
    body2, _, _ = run_pool(orig, labels, "Original pool before the unstarted change (792)")
    abl = ablation(pool_c, members_c)
    text = "\n".join(head + body + body2 + abl)
    (ROOT / "results" / "results_posthoc.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
