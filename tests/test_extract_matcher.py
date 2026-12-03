import pandas as pd

from flood.extract.matcher import candidates, merge, norm_place
from flood.extract.schema import Row


def dpwh():
    return pd.DataFrame(
        {
            "contractId": ["25CC0247", "24CC0001", "24CC0002"],
            "description": ["Flood control revetment, Purok 3 to 4, Brgy. Manatal, Pandi, Bulacan", "Dike, Brgy. Manatal, Pandi", "Wall, Brgy. Piel, Baliwag"],
            "category": ["Flood Control and Drainage"] * 3,
            "province": ["Bulacan 1st DEO"] * 3,
            "budget": [96_490_000.0, 50_000_000.0, 55_730_000.0],
        }
    )


def row(**k):
    base = dict(source_id="s", project_title="t", quote="q", finding_type="ghost")
    base.update(k)
    return Row(**base)


def test_norm_place_strips_prefix_and_baliwag():
    assert norm_place("Brgy. Piel") == "piel"
    assert norm_place("Baliwag") == "baliuag"


def test_amount_filter_and_place():
    c = candidates(row(barangay="Manatal", municipality="Pandi", province="Bulacan", amount_php=92_670_000.0), dpwh())
    assert [x.contract_id for x in c] == ["25CC0247"]


def test_no_amount_needs_both_place_words():
    c = candidates(row(barangay="Piel", municipality="Baliwag", province="Bulacan"), dpwh())
    assert [x.contract_id for x in c] == ["24CC0002"]


def test_merge_across_sources():
    a = row(source_id="a", barangay="Piel", municipality="Baliuag", amount_php=55_000_000.0)
    b = row(source_id="b", barangay="Piel", municipality="Baliwag", amount_php=55_730_000.0)
    assert len(merge([a, b])) == 1
