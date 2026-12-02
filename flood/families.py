"""Group contractor names into families, so labels are counted per family.

Public files name contractors by code ("Contractor A", "Contractor B", ...), ordered by
number of label groups. The real names live only in a private file that is not in this
repository: data/private/contractor_codes.csv, with columns code, family, pattern,
real_name. A row maps an upper-case name fragment (pattern) to a family code. Without
that file the code form of a name still works, but names in the raw DPWH data are not
merged into families, so results will not match the published tables.
"""

from __future__ import annotations

import csv
import re
from functools import lru_cache
from pathlib import Path

PRIVATE = Path(__file__).resolve().parent.parent / "data" / "private" / "contractor_codes.csv"

# Family codes in match priority order. A joint venture counts for the first family that
# appears in this list (so an A / B joint venture counts as A).
FAMILY_ORDER = ["A", "B", "C", "E", "D", "F", "G", "H"]
# Codes that stand for another family's company (L is a member of E's family).
CODE_FAMILY = {"L": "E"}


def _family_name(letter: str) -> str:
    return f"Contractor {letter}"


@lru_cache(maxsize=1)
def private_patterns() -> dict[str, tuple[str, ...]]:
    """Return {family code letter: upper-case name fragments} from the private file, or {}."""
    if not PRIVATE.exists():
        return {}
    out: dict[str, list[str]] = {}
    with open(PRIVATE, newline="") as fh:
        for row in csv.DictReader(fh):
            if row["family"] and row["pattern"]:
                out.setdefault(row["family"].strip(), []).append(row["pattern"].strip().upper())
    return {k: tuple(v) for k, v in out.items()}


def contractor_family(name: str, patterns: dict[str, tuple[str, ...]] | None = None) -> str:
    n = name.upper()
    pats = private_patterns() if patterns is None else patterns
    for fam in FAMILY_ORDER:
        members = [k for k, v in CODE_FAMILY.items() if v == fam] + [fam]
        if any(re.search(rf"\bCONTRACTOR {m}\b", n) for m in members):
            return _family_name(fam)
        if any(p in n for p in pats.get(fam, ())):
            return _family_name(fam)
    return n.strip()
