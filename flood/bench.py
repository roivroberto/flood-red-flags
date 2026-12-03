"""Benchmark machinery: tie-aware metrics, fitted models, the contractor-family split.

A group is found at k if its best ranked candidate contract is in the top k. Ties are broken
at random, and every number is the average over many random tie-breaks (tie-aware).

Split: contractor-family folds. Families A, B and C each form a fold. All smaller families
form one fold, "rest". For each fold the models train on the labels of the other folds only.
The fold's ranking pool is the audited pool without the training labels, so a method gets no
credit for rediscovering a project that is already in its training labels. Every method is
ranked on the same fold pool. The held-out groups' own contracts stay in the training data as
unlabeled rows, as they would in real use.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

KS = (43, 50, 100)  # 43 is 5% of the 860-project pool
KGRID = np.arange(1, 431)
BIG_FAMILIES = ("Contractor A", "Contractor B", "Contractor C")


def fold_of(family: str) -> str:
    return family if family in BIG_FAMILIES else "rest"


def positions_matrix(score: np.ndarray, T: int, rng: np.random.Generator) -> np.ndarray:
    """T x n matrix of 1-based rank positions, each row a different random tie-break."""
    n = len(score)
    keys = rng.random((T, n))
    pos = np.empty((T, n), dtype=np.int32)
    ar = np.arange(1, n + 1, dtype=np.int32)
    for t in range(T):
        order = np.lexsort((keys[t], -score))
        pos[t, order] = ar
    return pos


def best_positions(pos: np.ndarray, members: list[np.ndarray]) -> np.ndarray:
    """T x G best (lowest) position of each group's candidates."""
    return np.stack([pos[:, m].min(axis=1) for m in members], axis=1)


def average_precision(best: np.ndarray) -> float:
    """Mean over tie-breaks of the average precision of group discovery."""
    s = np.sort(best, axis=1)
    j = np.arange(1, s.shape[1] + 1)
    return float((j / s).mean())


# ---- fitted models -------------------------------------------------------------------------

def make_lr():
    return make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        LogisticRegression(C=0.1, class_weight="balanced", max_iter=2000),
    )


def make_gbt():
    return HistGradientBoostingClassifier(
        max_depth=2, max_iter=100, learning_rate=0.05, min_samples_leaf=10, l2_regularization=1.0, random_state=0
    )


def fit_score(maker, X: np.ndarray, y: np.ndarray) -> np.ndarray:
    m = maker()
    m.fit(X, y)
    return m.predict_proba(X)[:, 1]


def pu_bag_score(maker, X: np.ndarray, y: np.ndarray, n_bags: int, frac: float, seed: int) -> np.ndarray:
    """Bagged positive-unlabeled scores. Each bag trains on all labeled rows and a random
    share of the unlabeled rows as negatives. Unlabeled rows are scored only by the bags that
    did not train on them. This reduces variance. It does not correct for how labels were picked."""
    rng = np.random.default_rng(seed)
    unl = np.where(y == 0)[0]
    pos = np.where(y == 1)[0]
    total = np.zeros(len(y))
    count = np.zeros(len(y))
    for _ in range(n_bags):
        take = rng.random(len(unl)) < frac
        train = np.concatenate([pos, unl[take]])
        m = maker()
        m.fit(X[train], y[train])
        oob = unl[~take]
        total[oob] += m.predict_proba(X[oob])[:, 1]
        count[oob] += 1
    out = np.where(count > 0, total / np.maximum(count, 1), np.nan)
    out[np.isnan(out)] = np.nanmean(out)
    return out


# ---- the split -----------------------------------------------------------------------------

class Bench:
    def __init__(self, pool: pd.DataFrame, groups: pd.DataFrame):
        self.pool = pool.reset_index(drop=True)
        self.idx = {c: i for i, c in enumerate(self.pool["contractId"])}
        g = groups[groups["contract_id"].isin(self.idx)].copy()
        g["fold"] = g["family"].map(fold_of)
        self.groups = g
        self.gids = sorted(g["group_id"].unique(), key=lambda x: (not x.isdigit(), int(x) if x.isdigit() else 0, x))
        self.members = {gid: np.array([self.idx[c] for c in gg["contract_id"]]) for gid, gg in g.groupby("group_id")}
        self.fold = g.groupby("group_id")["fold"].first().to_dict()
        self.family = g.groupby("group_id")["family"].first().to_dict()
        self.folds = sorted(set(self.fold.values()))

    def run(self, label_free: dict, models: dict, draw: list | None = None, T: int = 100, seed: int = 0):
        """Return {method: {"found": G x len(ks) array, "ap": float}} for the groups in `draw`.

        `draw` lists group ids, repeats allowed (a bootstrap draw). Default: every group once.
        `label_free` maps a name to a score over the full pool. `models` maps a name to a
        function (train_mask) -> score over the full pool."""
        draw = list(self.gids) if draw is None else list(draw)
        rng = np.random.default_rng(seed)
        ks = np.array(sorted(set(KS) | set(KGRID.tolist())))
        names = list(label_free) + list(models)
        found = {n: np.full((len(draw), len(ks)), np.nan) for n in names}
        ap_num = {n: 0.0 for n in names}
        ap_den = 0
        draw_arr = np.array(draw, dtype=object)
        for fold in self.folds:
            in_fold = np.array([self.fold[g] == fold for g in draw])
            if not in_fold.any():
                continue
            train_ids = sorted({g for g in self.gids if self.fold[g] != fold})
            train_mask = np.zeros(len(self.pool), dtype=bool)
            for g in train_ids:
                train_mask[self.members[g]] = True
            test_mask = np.zeros(len(self.pool), dtype=bool)
            for g in set(draw_arr[in_fold]):
                test_mask[self.members[g]] = True
            keep = np.where(~train_mask | test_mask)[0]  # a candidate shared with a training group stays rankable
            remap = -np.ones(len(self.pool), dtype=int)
            remap[keep] = np.arange(len(keep))
            test_groups = draw_arr[in_fold]
            mem = []
            for g in test_groups:
                m = remap[self.members[g]]
                mem.append(m[m >= 0])
            scores = {n: np.asarray(s, dtype=float)[keep] for n, s in label_free.items()}
            for n, fn in models.items():
                scores[n] = np.asarray(fn(train_mask), dtype=float)[keep]
            for n, s in scores.items():
                pos = positions_matrix(s, T, rng)
                best = best_positions(pos, mem)
                found[n][in_fold] = (best[:, :, None] <= ks[None, None, :]).mean(axis=0)
                ap_num[n] += average_precision(best) * len(test_groups)
            ap_den += len(test_groups)
        return {n: {"found": found[n], "ap": ap_num[n] / ap_den, "ks": ks} for n in names}
