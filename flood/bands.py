"""Within-price-band test, as fixed in advance in git. Nothing here is tuned.

Usage: python -m flood.bands data/raw/dpwh.parquet
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from flood import baselines, rules
from flood.evaluate import LABELS, ROOT, positions
from flood.labels import load_labels
from flood.loader import load_dpwh
from flood.pool import scoring_pool

N_PERM = 10_000
SCORES = {"rule 1 A": rules.rule1_a, "rule 1 B": rules.rule1_b}


def strata(pool: pd.DataFrame) -> dict[str, np.ndarray]:
    """Boolean masks over the pool. Quartile cut points come from pool budget only."""
    q = pool["budget"].quantile([0.25, 0.5, 0.75]).to_numpy()
    b = pool["budget"].to_numpy()
    out = {
        f"Q1 (budget <= {q[0]:,.0f})": b <= q[0],
        f"Q2 ({q[0]:,.0f} < budget <= {q[1]:,.0f})": (b > q[0]) & (b <= q[1]),
        f"Q3 ({q[1]:,.0f} < budget <= {q[2]:,.0f})": (b > q[1]) & (b <= q[2]),
        f"Q4 (budget > {q[2]:,.0f})": b > q[2],
        "Contractor A family only": (baselines.family_series(pool) == "Contractor A").to_numpy(),
    }
    return out


def percentiles_in_stratum(score: np.ndarray, pos_all: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Rank percentile (1 = ranked first) of each stratum project, ranking within the stratum."""
    s = score[mask]
    tiebreak = np.random.default_rng(0).permutation(len(s))
    order = np.lexsort((tiebreak, -s))
    rank = np.empty(len(s), dtype=int)
    rank[order] = np.arange(1, len(s) + 1)
    return 1 - (rank - 1) / len(s)


def main(path: str) -> None:
    df = load_dpwh(path)
    pool = scoring_pool(df).sort_values("contractId").reset_index(drop=True)
    labels = load_labels(LABELS)
    labeled_ids = set(labels["contract_id"])
    is_labeled = pool["contractId"].isin(labeled_ids).to_numpy()
    rng = np.random.default_rng(2024)

    rows = []
    for sname, mask in strata(pool).items():
        n_pool = int(mask.sum())
        lab = is_labeled[mask]
        n_lab = int(lab.sum())
        for mname, fn in SCORES.items():
            score = fn(pool).to_numpy()
            pct = percentiles_in_stratum(score, None, mask)
            if n_lab == 0:
                rows.append((sname, mname, n_pool, n_lab, np.nan, np.nan, np.nan))
                continue
            obs = pct[lab].mean()
            perm = np.array([pct[rng.permutation(n_pool)[:n_lab]].mean() for _ in range(N_PERM)])
            p = (int((perm >= obs - 1e-12).sum()) + 1) / (N_PERM + 1)
            rows.append((sname, mname, n_pool, n_lab, obs, perm.mean(), p))

    out = [
        "# Within-band test", "",
        f"- Scoring pool: {len(pool):,} projects; labeled projects (all candidate contracts of label groups) in the pool: {int(is_labeled.sum())}",
        "- Bands: budget quartiles of the pool; second stratum Contractor A family only. Fixed in advance, as the analysis plan (docs/analysis-plan.md) records, before this run.",
        "- Statistic: mean rank percentile of labeled projects within the stratum (1 = ranked first, about 0.5 at random), "
        f"one-sided permutation p over {N_PERM:,} permutations of which projects are labeled.",
        "- Cells with fewer than 5 labeled projects are small; read them as descriptive only.", "",
        "Flags are candidates for review. COA findings are audit allegations, not court rulings. Unlabeled does not mean clean.", "",
        "| stratum | rule | pool projects | labeled projects | mean percentile of labeled | mean under permutation | one-sided p |",
        "|---|---|---|---|---|---|---|",
    ]
    for s, m, npool, nlab, obs, pm, p in rows:
        if nlab == 0:
            out.append(f"| {s} | {m} | {npool} | 0 | n/a | n/a | n/a |")
        else:
            flag = " (small)" if nlab < 5 else ""
            out.append(f"| {s} | {m} | {npool} | {nlab}{flag} | {obs:.3f} | {pm:.3f} | {p:.4f} |")
    (ROOT / "results" / "bands.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
