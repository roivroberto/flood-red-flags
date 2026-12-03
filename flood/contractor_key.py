"""Build data/contractor_key.csv: hashed contractor IDs mapped to family letters.

Needs the private pattern file (data/private/contractor_codes.csv). The output holds no names.
It lets a reader holding only the public DPWH file reproduce the family tables.
Hashing hides names. It does not make a contractor anonymous: anyone with the public DPWH file
can hash the same IDs and read the names next to them.

Usage: python -m flood.contractor_key data/raw/dpwh.parquet
"""

from __future__ import annotations

import csv
import re
import sys

from flood.families import FAMILY_ORDER, ROOT_DATA, contractor_family, id_hash, private_patterns
from flood.loader import load_dpwh


def main(path: str) -> None:
    df = load_dpwh(path)
    pats = private_patterns()
    rows: dict[str, str] = {}
    names = df["contractor"].dropna().drop_duplicates()
    for name in names:
        fam = contractor_family(name, pats)
        if not fam.startswith("Contractor "):
            continue
        letter = fam.split()[-1]
        if letter not in FAMILY_ORDER:
            continue
        for seg in name.split(" / "):
            m = re.findall(r"\((\d{2,6})\)", seg)
            if m and contractor_family(seg, pats) == fam:
                rows[id_hash(m[-1])] = letter
    with open(ROOT_DATA / "contractor_key.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id_hash", "family"])
        for h, f in sorted(rows.items()):
            w.writerow([h, f])
    print(f"{len(rows)} hashed IDs written")


if __name__ == "__main__":
    main(sys.argv[1])
