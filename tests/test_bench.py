import numpy as np
import pandas as pd

from flood import bench
from flood.matched import build_sets, statistic
from flood.run_benchmark import sign_flip_p


def test_ties_give_random_expectation():
    score = np.zeros(100)
    pos = bench.positions_matrix(score, 400, np.random.default_rng(0))
    best = bench.best_positions(pos, [np.array([3])])
    assert abs((best <= 10).mean() - 0.10) < 0.03


def test_best_candidate_rule():
    score = np.arange(10, dtype=float)  # index 9 ranks first
    pos = bench.positions_matrix(score, 5, np.random.default_rng(0))
    best = bench.best_positions(pos, [np.array([0, 9])])
    assert (best == 1).all()


def test_average_precision_perfect():
    assert bench.average_precision(np.array([[1, 2, 3]])) == 1.0


def test_sign_flip_no_signal():
    rng = np.random.default_rng(0)
    d = rng.choice([-1.0, 1.0], size=(40, 2)) * 0.5
    assert sign_flip_p(d, rng, n=5000) > 0.05


def test_sign_flip_clear_signal():
    d = np.full((30, 1), 0.5)
    assert sign_flip_p(d, np.random.default_rng(0), n=5000) < 0.001


def test_matched_sets_exclude_labeled():
    pool = pd.DataFrame(
        {
            "contractId": [f"X{i}" for i in range(20)],
            "infraYear": ["2023"] * 20,
            "budget": [100.0 + i for i in range(20)],
        }
    )
    groups = pd.DataFrame({"group_id": ["1", "2"], "contract_id": ["X1", "X2"], "n_candidates": [1, 1]})
    sets = build_sets(pool, groups, np.random.default_rng(0), m=5, tol=0.2)
    for i, ctrl, _ in sets:
        assert pool.loc[i, "contractId"] in ("X1", "X2")
        assert not {"X1", "X2"} & set(pool.loc[ctrl, "contractId"])
    score = np.arange(20, dtype=float)
    assert np.isfinite(statistic(score, sets))
