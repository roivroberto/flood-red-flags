"""Every relative link and image in the committed Markdown and HTML must point at a file that exists."""
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r'!?\[[^\]]*\]\(([^)\s]+)\)|(?:src|href)="([^"]+)"')


def test_relative_links_resolve():
    files = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).split()
    broken = []
    for f in files:
        if not f.endswith((".md", ".html")):
            continue
        text = re.sub(r"```.*?```", "", (ROOT / f).read_text(errors="ignore"), flags=re.S)
        for m in LINK.finditer(text):
            target = (m.group(1) or m.group(2)).split("#")[0]
            if not target or re.match(r"(https?:|mailto:|data:)", target):
                continue
            if not (ROOT / os.path.normpath(os.path.join(os.path.dirname(f), target))).exists():
                broken.append((f, target))
    assert not broken, broken
