"""Store fetched source documents and register them.

Raw article text is kept in data/private/sources/<sha256>.txt, which is
git-ignored. Only the registry row (URL, outlet, date, hash) is committed,
in data/label_sources.csv.

Usage: python -m flood.extract.store FETCH_JSON
where FETCH_JSON is the output of an Exa fetch: a list of {"type":"text","text":...}
blocks. A block may hold several documents, each starting "# TITLE" and a "URL:" line.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = ROOT / "data" / "private" / "sources"
REGISTRY = ROOT / "data" / "label_sources.csv"
FIELDS = ["source_id", "url", "outlet", "published", "title", "sha256", "chars"]


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def parse_block(text: str) -> dict:
    title = re.match(r"# (.+)", text).group(1).strip() if text.startswith("# ") else ""
    url = re.search(r"^URL: (\S+)", text, re.M)
    pub = re.search(r"^Published: (\S+)", text, re.M)
    return {"title": title, "url": url.group(1) if url else "", "published": pub.group(1) if pub else ""}


def outlet(url: str) -> str:
    host = re.sub(r"^https?://(www\.)?", "", url).split("/")[0]
    return host


def load_registry() -> list[dict]:
    if not REGISTRY.exists():
        return []
    with REGISTRY.open() as f:
        return list(csv.DictReader(f))


def store(fetch_json: str | Path) -> list[dict]:
    raw = json.loads(Path(fetch_json).read_text())
    blocks = []
    for item in raw:
        # One tool call may return many documents in one text block. Each starts "# TITLE\nURL: ...".
        for part in re.split(r"(?m)^(?=# [^\n]+\nURL: )", item["text"]):
            if part.strip():
                blocks.append({"text": part})
    rows = {r["url"]: r for r in load_registry()}
    SRC_DIR.mkdir(parents=True, exist_ok=True)
    for b in blocks:
        text = b["text"]
        meta = parse_block(text)
        if not meta["url"]:
            continue
        digest = sha(text)
        (SRC_DIR / f"{digest}.txt").write_text(text)
        rows[meta["url"]] = {
            "source_id": digest[:10],
            "url": meta["url"],
            "outlet": outlet(meta["url"]),
            "published": meta["published"],
            "title": meta["title"],
            "sha256": digest,
            "chars": len(text),
        }
    with REGISTRY.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(sorted(rows.values(), key=lambda r: (r["published"], r["url"])))
    return list(rows.values())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = store(sys.argv[1])
    print(f"{len(out)} sources registered")
