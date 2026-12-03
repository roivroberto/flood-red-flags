import pandas as pd

from flood.network import members, network_features


def test_members_split_joint_venture():
    assert members("A BUILDERS (123) / B CORP (FORMERLY X) (456)") == ["123", "456"]
    assert members(None) == []


def test_features_use_only_earlier_projects():
    df = pd.DataFrame(
        {
            "contractId": ["P1", "P2", "P3"],
            "startDate": pd.to_datetime(["2023-01-10", "2023-03-05", "2023-03-20"]),
            "province": ["O1", "O1", "O1"],
            "contractor": ["A (111)", "A (111)", "A (111)"],
        }
    )
    pool = df.copy()
    f = network_features(pool, df)
    # P1 sees nothing before January. P2 sees P1 only. P3 starts in the same month as P2, so it also sees P1 only.
    assert pd.isna(f.loc[0, "net_c_projects"])
    assert f.loc[1, "net_c_projects"] == 1
    assert f.loc[2, "net_c_projects"] == 1
