import pandas as pd

from flood.rules import rule1_a, rule1_b


def _pool():
    n = 12
    df = pd.DataFrame(
        {
            "province": ["Bulacan 1st DEO"] * n,
            "budget": [77_200_000.0] * 5 + [10_000_000.0 * (i + 1) + 123_456 for i in range(7)],
            "contractor": ["Contractor A"] * 5 + ["Contractor B CO"] + ["OTHER %d" % i for i in range(6)],
            "startDate": pd.to_datetime(["2024-02-07"] * 5 + [None] + ["2024-03-%02d" % (i + 1) for i in range(6)]),
            "completionDate": pd.to_datetime([None] * n),
            "status": ["Completed"] * n,
            "progress": [100.0] * n,
        }
    )
    return df


def test_variant_a_indicators():
    s = rule1_a(_pool())
    # first five: shared budget (a), Contractor A >10% (b), batch award (c)
    assert list(s[:5]) == [3.0] * 5
    # row 5: missing startDate (d) only
    assert s[5] == 1.0
    assert list(s[6:]) == [0.0] * 6


def test_variant_b_adds_progress_flags():
    p = _pool()
    p.loc[6, ["status", "progress"]] = ["On-Going", 100.0]  # (e) and Completed w/o completion no
    p.loc[7, ["status", "progress"]] = ["On-Going", 0.0]  # (g): started 2024-03-02, >180 days before ref
    a, b = rule1_a(p), rule1_b(p)
    assert b[6] - a[6] == 1.0
    assert b[7] - a[7] == 1.0
    assert b[8] - a[8] == 1.0  # (f) Completed with missing completionDate
    assert (b >= a).all()
