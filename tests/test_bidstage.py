import pandas as pd

from flood.bidstage import FLAG_COLS, bid_features, contract_table


def _ph():
    base = dict(
        bid_notice_status="Awarded", procurement_mode="Public Bidding", approved_budget="100", contract_amount="99.5",
        bid_published_date=pd.Timestamp("2024-01-01"), closing_date=pd.Timestamp("2024-01-05"),
        award_date=pd.Timestamp("2024-02-01"), award_published_date=pd.Timestamp("2024-02-12"),
        awardee_organization_name="ACME", award_title=None,
    )
    return pd.DataFrame(
        [
            {**base, "notice_title": "24CC0001-Flood wall", "bid_reference_no": "1"},
            {**base, "notice_title": "24CC0001-Flood wall", "bid_reference_no": "1"},  # duplicate row
            {**base, "notice_title": "24CC0002-Flood wall", "bid_reference_no": "2", "procurement_mode": "Shopping"},
        ]
    )


def test_duplicates_collapse():
    assert len(contract_table(_ph())) == 2


def test_flags_fire():
    pool = pd.DataFrame({"contractId": ["24CC0001", "24CC0002", "24CC0003"]})
    f = bid_features(pool, _ph())
    assert f.loc[0, "f_short_ad"] == 1 and f.loc[0, "f_near_budget"] == 1 and f.loc[0, "f_late_publication"] == 1
    assert f.loc[1, "f_noncompetitive"] == 1 and f.loc[0, "f_noncompetitive"] == 0
    assert f.loc[2, "matched"] == 0 and f.loc[2, FLAG_COLS].sum() == 0
