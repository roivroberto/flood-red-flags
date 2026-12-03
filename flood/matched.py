"""Matched controls (stage 5, analysis 1): does a flag score separate labeled projects from look-alikes?

Each labeled contract is matched to up to m unlabeled pool projects of the same infra year
whose budget is within 10%. The office is the same for all of them (the pool is one office).
Test: inside each matched set, any member is equally likely to be the labeled one if the
score does not separate them. The statistic is the mean over sets of the labeled project's
score minus the mean score of its controls. A group with several candidate contracts gives
each candidate set the weight 1 / (number of candidates), so every group counts once.

Unlabeled does not mean clean. Controls may hold projects that nobody has audited or reported.
That pushes the result toward no difference. Rosenbaum bounds (stage 5) address hidden selection.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def build_sets(pool: pd.DataFrame, groups: pd.DataFrame, rng: np.random.Generator, m: int = 5, tol: float = 0.10):
    """List of (labeled_index, control_indices, weight). Sets with no control are dropped."""
    labeled = set(groups["contract_id"])
    idx = {c: i for i, c in enumerate(pool["contractId"])}
    year = pool["infraYear"].to_numpy()
    budget = pool["budget"].to_numpy(float)
    free = np.array([c not in labeled for c in pool["contractId"]])
    sets = []
    for _, r in groups.iterrows():
        i = idx[r["contract_id"]]
        ok = np.where(free & (year == year[i]) & (np.abs(budget / budget[i] - 1) <= tol))[0]
        if len(ok) == 0:
            continue
        ctrl = rng.choice(ok, size=min(m, len(ok)), replace=False)
        sets.append((i, ctrl, 1.0 / r["n_candidates"]))
    return sets


def statistic(score: np.ndarray, sets) -> float:
    w = np.array([s[2] for s in sets])
    diff = np.array([score[i] - score[c].mean() for i, c, _ in sets])
    return float((w * diff).sum() / w.sum())


def permutation_p(score: np.ndarray, sets, rng: np.random.Generator, n: int = 20_000) -> tuple[float, float]:
    """One-sided p that the labeled members score higher than their controls. Returns (observed, p)."""
    obs = statistic(score, sets)
    w = np.array([s[2] for s in sets])
    members = [np.concatenate([[s[0]], s[1]]) for s in sets]
    vals = [score[m] for m in members]
    null = np.empty(n)
    for t in range(n):
        d = np.empty(len(sets))
        for j, v in enumerate(vals):
            k = rng.integers(len(v))
            d[j] = v[k] - (v.sum() - v[k]) / (len(v) - 1)
        null[t] = (w * d).sum() / w.sum()
    return obs, float((null >= obs - 1e-12).mean())
