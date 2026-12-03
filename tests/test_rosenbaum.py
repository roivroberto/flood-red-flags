import numpy as np

from flood.rosenbaum import credits, critical_gamma, upper_p


def _sets(n, m):
    # labeled unit has index 0 of each block of m+1 units
    return [(i * (m + 1), np.arange(i * (m + 1) + 1, (i + 1) * (m + 1)), 1.0) for i in range(n)]


def test_credits_ties_split():
    score = np.array([5.0, 5.0, 1.0])
    cr, t, n = credits(score, [(0, np.array([1, 2]), 1.0)])
    assert cr[0] == 0.5 and t[0] == 2 and n[0] == 3


def test_clear_effect_survives_more_bias():
    m = 4
    sets = _sets(30, m)
    score = np.zeros(30 * (m + 1))
    score[::(m + 1)] = 1.0  # labeled always highest
    p1, g = critical_gamma(score, sets, np.random.default_rng(0))
    assert p1 < 0.001 and g > 3


def test_no_effect_fails_at_gamma_one():
    m = 4
    sets = _sets(30, m)
    score = np.random.default_rng(1).random(30 * (m + 1))
    p1, g = critical_gamma(score, sets, np.random.default_rng(0))
    assert p1 > 0.05 and g == 1.0


def test_bound_grows_with_gamma():
    m = 4
    sets = _sets(20, m)
    score = np.zeros(20 * (m + 1))
    score[::(m + 1)] = 1.0
    cr, t, n = credits(score, sets)
    rng = np.random.default_rng(0)
    assert upper_p(cr, t, n, 1.0, rng) <= upper_p(cr, t, n, 3.0, rng)
