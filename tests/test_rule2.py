import pandas as pd

from flood.rule2 import budget_band, rule2


def test_bands_are_quartiles_and_percentile_is_within_band():
    n = 8
    pool = pd.DataFrame(
        {
            "province": ["X"] * n,
            "budget": [1, 2, 3, 4, 5, 6, 7, 8],
            "contractor": ["A", "A", "A", "A", "B", "C", "D", "E"],
            "startDate": pd.to_datetime(["2024-01-01"] * 4 + [None] * 4),
            "status": ["Completed"] * n,
            "progress": [100.0] * n,
            "completionDate": pd.to_datetime([None] * n),
        }
    )
    band = budget_band(pool)
    assert sorted(band.unique()) == [0, 1, 2, 3]
    r = rule2(pool)
    assert ((r > 0) & (r <= 1)).all()
    assert len(r) == n
