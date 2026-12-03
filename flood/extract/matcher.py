"""Match extracted rows to DPWH contract IDs, then merge rows that describe one project.

Rules first. A candidate contract must be a flood control project, must sit in the
named province or office when one is given, must have a budget within 5% of the
quoted amount, and must mention the barangay or the municipality in its description.
Candidates are ranked by place match, then by closeness of the amount. A group keeps
at most three. A later model or human step may choose among them
(data/match_decisions.csv); the evaluation always reports the strict metric too.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import pandas as pd

from flood.extract.schema import Row

MAX_CANDIDATES = 3
AMOUNT_TOL = 0.05
OFFICE_BY_PROVINCE = {"bulacan": "Bulacan 1st DEO"}


def norm_place(s: str | None) -> str:
    if not s:
        return ""
    t = re.sub(r"\b(brgy|barangay|city|town|municipality)\b\.?", "", s.lower())
    t = t.replace("baliwag", "baliuag").replace("sta.", "santa").replace("sta ", "santa ")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", t)).strip()


def norm_desc(s: str) -> str:
    t = s.lower().replace("baliwag", "baliuag").replace("sta.", "santa").replace("sta ", "santa ")
    t = t.replace("brgy.", "barangay").replace("brgy", "barangay")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", t))


@dataclass
class Candidate:
    contract_id: str
    score: int
    amount_gap: float


def candidates(row: Row, dpwh: pd.DataFrame) -> list[Candidate]:
    flood = dpwh[dpwh["category"].fillna("").str.contains("Flood Control", case=False)]
    office = OFFICE_BY_PROVINCE.get((row.province or "").lower())
    if office:
        flood = flood[flood["province"] == office]
    brg, mun = norm_place(row.barangay), norm_place(row.municipality)
    out = []
    for _, p in flood.iterrows():
        d = norm_desc(p["description"])
        score = (2 if brg and brg in d else 0) + (1 if mun and mun in d else 0)
        if score == 0:
            continue
        gap = 0.0
        if row.amount_php:
            gap = abs(p["budget"] - row.amount_php) / row.amount_php
            if gap > AMOUNT_TOL:
                continue
        elif score < 3:
            continue
        out.append(Candidate(str(p["contractId"]), score, gap))
    out.sort(key=lambda c: (-c.score, c.amount_gap))
    return out[:MAX_CANDIDATES]


def same_project(a: Row, b: Row, amount_tol: float = 0.015) -> bool:
    if norm_place(a.barangay) != norm_place(b.barangay) or norm_place(a.municipality) != norm_place(b.municipality):
        return False
    if a.amount_php and b.amount_php:
        return abs(a.amount_php - b.amount_php) / max(a.amount_php, b.amount_php) <= amount_tol
    return True


def merge(rows: list[Row]) -> list[list[Row]]:
    groups: list[list[Row]] = []
    for r in rows:
        for g in groups:
            if any(same_project(r, x) for x in g):
                g.append(r)
                break
        else:
            groups.append([r])
    return groups
