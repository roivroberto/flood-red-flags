"""Build docs/paper.md from docs/paper/body.md and the result files.

A line {{section:path#Heading}} is replaced by the text under that heading in that file, up to the next heading.
Usage: python -m flood.make_paper
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = re.compile(r"\{\{section:([^#}]+)#([^}]+)\}\}")


def section(path: Path, heading: str) -> str:
    lines = path.read_text().splitlines()
    for i, line in enumerate(lines):
        if re.match(r"#+\s+" + re.escape(heading) + r"\s*$", line):
            level = len(line) - len(line.lstrip("#"))
            out = []
            for nxt in lines[i + 1 :]:
                if re.match(r"#{1,%d}\s" % level, nxt):
                    break
                out.append(nxt)
            return "\n".join(out).strip()
    raise KeyError(f"{heading!r} not found in {path}")


def build(body: str, root: Path = ROOT) -> str:
    # body.md sits one folder deeper than paper.md, so its image paths lose one level.
    return MARK.sub(lambda m: section(root / m.group(1), m.group(2)), body).replace("](../../assets/", "](../assets/")


def main() -> None:
    text = build((ROOT / "docs" / "paper" / "body.md").read_text())
    (ROOT / "docs" / "paper.md").write_text(text + "\n")
    print(f"wrote docs/paper.md ({len(text.split())} words)")


if __name__ == "__main__":
    main()
