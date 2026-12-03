"""Bid-stage flags from PhilGEPS. Definitions: docs/bid-stage-flags.md (fixed before scoring).

Adapted from the IMF working paper's flags with what the mirror holds. No bidder counts, so no
single-bidder flag. Flags are candidates for review, not findings.
"""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

from flood.philgeps_join import title_id

COMPETITIVE = ("PUBLIC BIDDING", "NATIONAL COMPETITIVE BIDDING", "INTERNATIONAL COMPETITIVE BIDDING")
FLAG_COLS = ["f_noncompetitive", "f_short_ad", "f_near_budget", "f_dominant_winner", "f_batch", "f_late_publication"]
CONT_COLS = ["ad_days", "award_over_budget", "winner_earlier_share", "winner_prior30", "pub_lag_days", "failed_notices"]


def _name(x) -> str | None:
    return None if pd.isna(x) else re.sub(r"[^A-Z0-9]", "", str(x).upper())


def contract_table(ph: pd.DataFrame) -> pd.DataFrame:
    """One row per DPWH contract ID from the PhilGEPS rows."""
    p = ph.copy()
    p["cid"] = p["notice_title"].map(title_id)
    p["cid"] = p["cid"].fillna(p["award_title"].map(title_id))
    p = p[p["cid"].notna()].drop_duplicates(["cid", "bid_reference_no"])
    for c in ("approved_budget", "contract_amount"):
        p[c] = pd.to_numeric(p[c].astype(str), errors="coerce")
    failed = p[p["bid_notice_status"].isin(["Failed", "Cancelled"])].groupby("cid").size().rename("failed_notices")
    p["has_award"] = p["award_date"].notna()
    p = p.sort_values(["cid", "has_award", "award_date"]).groupby("cid").tail(1).set_index("cid")
    return p.join(failed).assign(failed_notices=lambda d: d["failed_notices"].fillna(0))


def bid_features(pool: pd.DataFrame, ph: pd.DataFrame) -> pd.DataFrame:
    t = contract_table(ph).reindex(pool["contractId"])
    t.index = pool.index
    out = pd.DataFrame(index=pool.index)
    out["matched"] = t["bid_reference_no"].notna().astype(float)
    mode = t["procurement_mode"].str.upper()
    out["ad_days"] = (t["closing_date"] - t["bid_published_date"]).dt.days
    out["award_over_budget"] = t["contract_amount"] / t["approved_budget"]
    out["pub_lag_days"] = (t["award_published_date"] - t["award_date"]).dt.days
    out["failed_notices"] = t["failed_notices"]

    awardee = t["awardee_organization_name"].map(_name)
    adate = t["award_date"]
    share, prior30 = np.full(len(t), np.nan), np.full(len(t), np.nan)
    valid = awardee.notna() & adate.notna()
    a, d = awardee[valid].to_numpy(), adate[valid].to_numpy()
    pos = np.where(valid.to_numpy())[0]
    for j, i in enumerate(pos):
        earlier = d < d[j]
        n_earlier = earlier.sum()
        share[i] = (earlier & (a == a[j])).sum() / n_earlier if n_earlier else np.nan
        prior30[i] = ((a == a[j]) & (d < d[j]) & (d >= d[j] - np.timedelta64(30, "D"))).sum()
        out.loc[out.index[i], "n_earlier"] = n_earlier
    out["winner_earlier_share"] = share
    out["winner_prior30"] = prior30

    out["f_noncompetitive"] = (mode.notna() & ~mode.isin(COMPETITIVE)).astype(float)
    out["f_short_ad"] = (out["ad_days"] <= 7).astype(float)
    out["f_near_budget"] = (out["award_over_budget"] >= 0.99).astype(float)
    out["f_dominant_winner"] = ((out["winner_earlier_share"] >= 0.10) & (out["n_earlier"] >= 10)).astype(float)
    out["f_batch"] = (out["winner_prior30"] >= 3).astype(float)
    out["f_late_publication"] = (out["pub_lag_days"] > 7).astype(float)
    out["bid_index"] = out[FLAG_COLS].sum(axis=1)
    return out.drop(columns="n_earlier")
