"""Buyer-contractor network features from all DPWH projects.

Graph: offices (DEO) and contractors, an edge for each office a contractor worked for.
Joint-venture strings ("A (id) / B (id)") give each member the project.

Leakage rule: a pool project's features use only projects whose start date falls before the
first day of the project's start month. Labels never enter a feature. Projects without a start
date get missing values.

Features (for a joint venture: the maximum over its members):
  net_c_projects     earlier projects the contractor held, in any office
  net_c_offices      distinct offices the contractor worked for (degree)
  net_c_concentration  Herfindahl index of the contractor's earlier projects across offices (1 = one office)
  net_office_dependence  contractor's share of the office's earlier projects
  net_c_kcore        core number of the contractor in the office-contractor graph
  net_jv_partners    distinct joint-venture partners so far
"""

from __future__ import annotations

import re

import networkx as nx
import numpy as np
import pandas as pd

NET_COLS = ["net_c_projects", "net_c_offices", "net_c_concentration", "net_office_dependence", "net_c_kcore", "net_jv_partners"]


def members(name) -> list[str]:
    if pd.isna(name):
        return []
    out = []
    for seg in str(name).split(" / "):
        m = re.findall(r"\((\d{2,6})\)", seg)
        if m:
            out.append(m[-1])
    return out


def long_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = df[["contractId", "startDate", "province", "contractor"]].copy()
    rows["members"] = rows["contractor"].map(members)
    rows["n_members"] = rows["members"].map(len)
    rows = rows[rows["n_members"] > 0]
    long = rows.explode("members").rename(columns={"members": "member", "province": "office"})
    return long[["contractId", "startDate", "office", "member", "n_members"]].reset_index(drop=True)


def _snapshot(sub: pd.DataFrame) -> dict:
    per_cm = sub.groupby("member").size()
    per_co = sub.groupby(["member", "office"]).size()
    offices = per_co.groupby(level=0).size()
    share = per_co / per_co.groupby(level=0).transform("sum")
    hhi = (share**2).groupby(level=0).sum()
    office_total = sub.drop_duplicates("contractId").groupby("office").size()
    g = nx.Graph()
    g.add_edges_from((("c", m), ("o", o)) for m, o in per_co.index)
    core = nx.core_number(g)
    jv = sub[sub["n_members"] > 1].groupby("contractId")["member"].apply(list)
    partners: dict[str, set] = {}
    for ms in jv:
        for a in ms:
            partners.setdefault(a, set()).update(x for x in ms if x != a)
    return {"projects": per_cm, "offices": offices, "hhi": hhi, "per_co": per_co, "office_total": office_total,
            "core": core, "partners": partners}


def network_features(pool: pd.DataFrame, df: pd.DataFrame) -> pd.DataFrame:
    long = long_table(df)
    out = pd.DataFrame(np.nan, index=pool.index, columns=NET_COLS)
    month = pool["startDate"].dt.to_period("M")
    for mth in sorted(month.dropna().unique()):
        cutoff = mth.to_timestamp()
        sub = long[long["startDate"] < cutoff]
        if sub.empty:
            continue
        snap = _snapshot(sub)
        for i in pool.index[month == mth]:
            ms = members(pool.at[i, "contractor"])
            if not ms:
                continue
            office = pool.at[i, "province"]
            tot = snap["office_total"].get(office, 0)
            vals = {
                "net_c_projects": [snap["projects"].get(m, 0) for m in ms],
                "net_c_offices": [snap["offices"].get(m, 0) for m in ms],
                "net_c_concentration": [snap["hhi"].get(m, np.nan) for m in ms],
                "net_office_dependence": [snap["per_co"].get((m, office), 0) / tot if tot else np.nan for m in ms],
                "net_c_kcore": [snap["core"].get(("c", m), 0) for m in ms],
                "net_jv_partners": [len(snap["partners"].get(m, ())) for m in ms],
            }
            for k, v in vals.items():
                out.at[i, k] = np.nanmax(v) if not np.all(np.isnan(v)) else np.nan
    return out
