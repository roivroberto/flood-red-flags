"""Run the frozen extraction prompt on a source document.

Two backends. `replay` reads the cached model output for (prompt hash, source).
`api` calls the hosted language model named by `schema.MODEL` and writes the cache. Outputs
made by interactive prompting are stored in the same cache with how="interactive".

Usage: python -m flood.extract.extractor SOURCE_ID [--backend replay|api]
"""

from __future__ import annotations

import csv
import json
import os
import sys
from pathlib import Path

from flood.extract import schema

ROOT = schema.ROOT
SRC_DIR = ROOT / "data" / "private" / "sources"


def source_text(source_id: str) -> str:
    for r in csv.DictReader((ROOT / "data" / "label_sources.csv").open()):
        if r["source_id"] == source_id:
            return (SRC_DIR / f"{r['sha256']}.txt").read_text()
    raise KeyError(source_id)


def run_api(source_id: str, model: str = schema.MODEL) -> list[schema.Row]:
    import urllib.request

    key = os.environ["ANTHROPIC_API_KEY"]
    body = {"model": model, "max_tokens": 4000, "messages": [{"role": "user", "content": schema.PROMPT.read_text() + "\n\nDOCUMENT:\n" + source_text(source_id)}]}
    req = urllib.request.Request(
        os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com") + "/v1/messages",
        data=json.dumps(body).encode(),
        headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
    )
    out = json.load(urllib.request.urlopen(req))["content"][0]["text"]
    out = out[out.index("[") : out.rindex("]") + 1]
    rows = [schema.Row(source_id=source_id, **r) for r in json.loads(out)]
    schema.save(source_id, rows, "api")
    return rows


def extract(source_id: str, backend: str = "replay") -> tuple[list[schema.Row], list[schema.Row]]:
    rows = schema.load(source_id) if backend == "replay" else run_api(source_id)
    return schema.validate(rows, source_text(source_id))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    backend = sys.argv[sys.argv.index("--backend") + 1] if "--backend" in sys.argv else "replay"
    kept, dropped = extract(sys.argv[1], backend)
    print(f"kept {len(kept)}, dropped {len(dropped)}")
