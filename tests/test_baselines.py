import pandas as pd

from flood.baselines import budget, contractor_list, random_score, repeat_budget


def _pool():
    return pd.DataFrame(
        {
            "province": ["Bulacan 1st DEO"] * 5,
            "budget": [77_199_999.0, 77_150_000.0, 96_499_000.0, 50_000_000.0, 77_240_000.0],
            "contractor": ["Contractor A (1)", "Contractor A (1)", "Contractor B CONSTRUCTION (2)", "ACME INC", None],
        },
        index=[10, 11, 12, 13, 14],
    )


def test_random_is_seeded_and_aligned():
    p = _pool()
    a, b = random_score(p, 1), random_score(p, 1)
    assert a.equals(b) and list(a.index) == list(p.index)
    assert not a.equals(random_score(p, 2))


def test_budget_score():
    assert list(budget(_pool())) == [77_199_999.0, 77_150_000.0, 96_499_000.0, 50_000_000.0, 77_240_000.0]


def test_repeat_budget_counts_others_after_rounding():
    s = repeat_budget(_pool())
    # 77.2M, 77.15M (rounds to 77.2M), 77.24M all round to 77.2M
    assert list(s) == [2.0, 2.0, 0.0, 0.0, 2.0]


def test_contractor_list_counts_family_in_pool():
    s = contractor_list(_pool())
    assert list(s) == [2.0, 2.0, 1.0, 1.0, 1.0]


def test_repeat_budget_exact_needs_identical_budget():
    from flood.baselines import repeat_budget_exact

    p = _pool()
    p.loc[11, "budget"] = 77_199_999.0
    assert list(repeat_budget_exact(p)) == [1.0, 1.0, 0.0, 0.0, 0.0]
