"""Extraction rows, quote checking and the on-disk cache."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROMPT = Path(__file__).with_name("prompt_v1.md")
CACHE = ROOT / "data" / "extractions"
MODEL = "claude-sonnet-5-5"  # Method: language-model extraction via the Anthropic Messages API with the frozen prompt prompt_v1.md
FINDINGS = {"ghost", "wrong_site", "pre_existing_structure", "substandard", "overpriced", "marked_complete_not_complete", "other"}
FOUND_BY = {"COA", "DPWH", "NBI", "ICI", "DOJ", "Ombudsman", "other"}


def prompt_hash() -> str:
    return hashlib.sha256(PROMPT.read_text().encode()).hexdigest()[:12]


@dataclass
class Row:
    source_id: str
    project_title: str
    quote: str
    finding_type: str
    who_found: str = "other"
    inspected: bool = False
    barangay: str | None = None
    municipality: str | None = None
    province: str | None = None
    amount_php: float | None = None
    contractor: str | None = None
    notes: list[str] = field(default_factory=list)


def squash(text: str) -> str:
    """Normalize quotes, dashes and spaces so a quote can be found in the source."""
    t = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    t = t.replace("–", "-").replace("—", "-").replace(" ", " ")
    return re.sub(r"\s+", " ", t).strip().lower()


# Cached quotes name contractors by code, so a quote is checked piece by piece around the codes.
CODE = re.compile(r"contractor [a-h]\b|another contractor")


def quote_in_source(quote: str, source_text: str) -> bool:
    q, s = squash(quote), squash(source_text)
    if not q:
        return False
    pos = 0
    for piece in CODE.split(q):
        piece = piece.strip(" ,.-&()")
        if len(piece) < 4:
            continue
        i = s.find(piece, pos)
        if i < 0:
            return False
        pos = i + len(piece)
    return True


def validate(rows: list[Row], source_text: str) -> tuple[list[Row], list[Row]]:
    """Split into kept rows and dropped rows. A row is dropped if its quote is not in the source
    or its enum values are not allowed."""
    kept, dropped = [], []
    for r in rows:
        ok = quote_in_source(r.quote, source_text) and r.finding_type in FINDINGS and r.who_found in FOUND_BY
        (kept if ok else dropped).append(r)
    return kept, dropped


def cache_path(source_id: str) -> Path:
    return CACHE / prompt_hash() / f"{source_id}.json"


def save(source_id: str, rows: list[Row], how: str) -> Path:
    p = cache_path(source_id)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"how": how, "prompt_hash": prompt_hash(), "rows": [asdict(r) for r in rows]}, indent=1, ensure_ascii=False))
    return p


def load(source_id: str) -> list[Row]:
    d = json.loads(cache_path(source_id).read_text())
    return [Row(**r) for r in d["rows"]]
