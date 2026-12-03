import pandas as pd

from flood.philgeps_join import jaccard, match_projects, norm_id, tokens


def test_norm_id():
    assert norm_id("24-CC 0592") == "24CC0592"


def test_jaccard_empty():
    assert jaccard(set(), {"A"}) == 0.0


def test_match_kinds():
    dpwh = pd.DataFrame(
        {
            "contractId": ["24CC0001", "24CC0002", "24CC0003", "24CC0004"],
            "budget": [1_000_000.0, 2_000_000.0, 3_000_000.0, 9_000_000.0],
            "description": ["Riverbank protection Calumpit", "Revetment Pandi Manatal", "Dike Plaridel", "Other"],
        }
    )
    phil = pd.DataFrame(
        {
            "contract_no": ["24-CC-0001", None, None],
            "notice_title": ["x", "Revetment Manatal Pandi", "Unrelated"],
            "award_title": [None, None, None],
            "approved_budget": [5.0, 2_005_000.0, 3_010_000.0],
            "contract_amount": [None, None, None],
        }
    )
    out = match_projects(dpwh, phil).set_index("contractId")["match"]
    assert out["24CC0001"] == "A"
    assert out["24CC0002"] == "B"
    assert out["24CC0003"] == "C"
    assert out["24CC0004"] == "none"


def test_title_key_wins():
    dpwh = pd.DataFrame({"contractId": ["25CC0016"], "budget": [1.0], "description": ["x"]})
    phil = pd.DataFrame(
        {
            "contract_no": [None],
            "notice_title": ["25CC0016-Construction of Drainage Canal"],
            "award_title": [None],
            "approved_budget": [9.0],
            "contract_amount": [None],
        }
    )
    assert match_projects(dpwh, phil)["match"].iloc[0] == "T"
