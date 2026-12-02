from pathlib import Path

import pandas as pd

from flood.families import contractor_family
from flood.labels import load_labels, unmatched_groups
from flood.loader import load_dpwh
from flood.pool import scoring_pool

LABELS = Path(__file__).resolve().parent.parent / "data" / "coa_labels.csv"


def _df():
    return pd.DataFrame(
        {
            "contractId": ["A", "B", "C", "D", "E", "F"],
            "province": ["Bulacan 1st DEO"] * 5 + ["Cebu City DEO"],
            "category": [
                "Flood Control and Drainage",
                "Flood Control Structures, Roads",
                "Roads",
                "Flood Control and Drainage",
                "Flood Control and Drainage",
                "Flood Control and Drainage",
            ],
            "startDate": pd.to_datetime(
                ["2024-02-07", "2022-02-18", "2024-01-01", "2025-09-01", None, "2024-02-07"]
            ),
            "completionDate": pd.to_datetime(
                [None, "2023-02-12", "2024-06-01", None, None, "2024-07-01"]
            ),
        }
    )


def test_pool_keeps_flood_projects_in_office_and_window():
    pool = scoring_pool(_df())
    assert set(pool["contractId"]) == {"A", "B", "E"}


def test_pool_drops_finished_before_window():
    df = _df()
    df.loc[1, "completionDate"] = pd.Timestamp("2022-06-30")
    assert set(scoring_pool(df)["contractId"]) == {"A", "E"}


def test_labels_split_ambiguous_into_groups():
    labels = load_labels(LABELS)
    row1 = labels[labels["group_id"] == 1]
    assert set(row1["contract_id"]) == {"23CC0123", "24CC0012"}
    assert (row1["n_candidates"] == 2).all()
    assert (row1["match_status"] == "ambiguous").all()


def test_not_found_rows_have_no_contract_id():
    assert unmatched_groups(LABELS) == [35]
    assert 35 not in set(load_labels(LABELS)["group_id"])


def test_label_counts():
    labels = load_labels(LABELS)
    assert labels["group_id"].nunique() == 37


def test_pool_drops_unstarted_outside_office_or_not_flood():
    df = _df().iloc[[4, 4]].reset_index(drop=True)
    df["contractId"] = ["X", "Y"]
    df["startDate"] = pd.NaT
    df.loc[0, "province"] = "Cebu City DEO"
    df.loc[1, "category"] = "Roads"
    assert len(scoring_pool(df)) == 0


def test_contractor_family_code_form():
    cases = {
        "Contractor A": "Contractor A",
        "Contractor A / Contractor B JV": "Contractor A",
        "Contractor B": "Contractor B",
        "Contractor C / Contractor K JV": "Contractor C",
        "Contractor L / Contractor E JV": "Contractor E",
        "Contractor L": "Contractor E",
        "Contractor D": "Contractor D",
        "Contractor J": "CONTRACTOR J",
        "  some other co  ": "SOME OTHER CO",
    }
    for name, fam in cases.items():
        assert contractor_family(name, patterns={}) == fam


def test_contractor_family_private_patterns():
    # Synthetic fragments stand in for the private file, which is not in the repository.
    pats = {"A": ("ACME",), "B": ("BOLT",)}
    assert contractor_family("ACME BUILDERS (1)", pats) == "Contractor A"
    assert contractor_family("BOLT TRADING (2) / ACME BUILDERS (1)", pats) == "Contractor A"
    assert contractor_family("BOLT TRADING (2)", pats) == "Contractor B"
    assert contractor_family("OTHER CO", pats) == "OTHER CO"


def test_labels_have_family():
    labels = load_labels(LABELS)
    assert labels.loc[labels["group_id"] == 38, "family"].iloc[0] == "Contractor A"
    assert labels.loc[labels["group_id"] == 5, "family"].iloc[0] == "Contractor B"


def test_loader_strips_revoked_tag(tmp_path):
    raw = pd.DataFrame(
        {
            "contractId": ["1"],
            "contractor": ["ACME CO ([REVOKED] 39196)"],
            "location": [{"province": "Bulacan 1st DEO", "region": "Region III"}],
            "startDate": ["2024-01-01"],
            "completionDate": [None],
        }
    )
    path = tmp_path / "t.parquet"
    raw.to_parquet(path)
    out = load_dpwh(path)
    assert out["contractor"].iloc[0] == "ACME CO (39196)"
