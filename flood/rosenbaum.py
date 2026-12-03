"""Rosenbaum sensitivity bounds for the matched-control test.

Matched set i has one labeled project and m_i controls. Statistic: the labeled project's credit
is 1 / t when its score is the highest in the set and t units share that top score, else 0.
If matching is perfect, each unit is equally likely to be the labeled one. Gamma is the largest
odds ratio by which a hidden factor could make one unit in a set more likely to be the labeled
one than another. At Gamma, the chance that the labeled project lands in the top-score block of
t units is at most t*Gamma / (t*Gamma + n_i - t), with n_i units in the set. The upper bound on
the p-value is the chance that independent sets with those chances reach the observed total.
The Gamma where that bound passes 0.05 is how much hidden selection the result can absorb.
It bounds selection on unobserved factors. It cannot separate being named from being fraudulent.
"""

from __future__ import annotations

import numpy as np


def credits(score: np.ndarray, sets) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (observed credit, block size t, set size n) for each matched set."""
    cr, t_all, n_all = [], [], []
    for i, ctrl, _ in sets:
        vals = np.concatenate([[score[i]], score[ctrl]])
        top = vals.max()
        t = int((vals == top).sum())
        cr.append(1.0 / t if score[i] == top else 0.0)
        t_all.append(t)
        n_all.append(len(vals))
    return np.array(cr), np.array(t_all, float), np.array(n_all, float)


def upper_p(cr: np.ndarray, t: np.ndarray, n: np.ndarray, gamma: float, rng, draws: int = 100_000) -> float:
    q = np.where(n > t, t * gamma / (t * gamma + (n - t)), 1.0)
    obs = cr.sum()
    hit = rng.random((draws, len(q))) < q
    total = (hit * (1.0 / t)).sum(axis=1)
    return float((total >= obs - 1e-9).mean())


def critical_gamma(score: np.ndarray, sets, rng, alpha: float = 0.05, grid=None) -> tuple[float, float]:
    """Return (p at Gamma=1, smallest Gamma on the grid where the bound exceeds alpha; inf if never)."""
    grid = np.round(np.arange(1.0, 10.01, 0.1), 1) if grid is None else grid
    cr, t, n = credits(score, sets)
    p1 = upper_p(cr, t, n, 1.0, rng)
    for g in grid:
        if upper_p(cr, t, n, float(g), rng, draws=20_000) > alpha:
            return p1, float(g)
    return p1, float("inf")
