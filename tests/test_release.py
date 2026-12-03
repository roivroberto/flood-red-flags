from pathlib import Path

import flood.families as fam
from flood.make_paper import build, section

ROOT = Path(__file__).resolve().parent.parent


def test_section_stops_at_next_heading(tmp_path):
    f = tmp_path / "r.md"
    f.write_text("# A\n\n## One\n\ntext one\n\n## Two\n\ntext two\n")
    assert section(f, "One") == "text one"
    assert build("x {{section:r.md#Two}} y", tmp_path) == "x text two y"


def test_paper_has_no_unfilled_markers():
    assert "{{" not in (ROOT / "docs" / "paper.md").read_text()


def test_paper_numbers_match_results():
    body = (ROOT / "docs" / "paper" / "body.md").read_text()
    s2 = (ROOT / "results" / "benchmark.md").read_text()
    s3 = (ROOT / "results" / "bid_stage.md").read_text()
    checks = [
        ("p of 0.93", "**0.932**", s2),
        ("finds 8.0", "| budget sort | 0.190 |", s2),
        ("minus 9.0 to plus 3.0", "-0.214 to +0.071", s2),
        ("9.8 groups", "| f_dominant_winner | 0.201 | 0.234", s3),
        ("96.3%", "96.3%", s3),
        ("8 groups", "8.3 groups of 42", s2),
    ]
    for in_body, in_result, text in checks:
        assert in_body in body and in_result in text, (in_body, in_result)


def test_hashed_key_roundtrip(monkeypatch):
    fam.hashed_key.cache_clear()
    monkeypatch.setattr(fam, "hashed_key", lambda: {fam.id_hash("12345"): "A"})
    monkeypatch.setattr(fam, "private_patterns", lambda: {})
    assert fam.contractor_family("SOME BUILDERS (12345)") == "Contractor A"
    assert fam.contractor_family("OTHER CO (99999)") == "OTHER CO (99999)"


def test_explorer_is_self_contained():
    html = (ROOT / "docs" / "explorer" / "index.html").read_text()
    assert "http://" not in html and "https://" not in html
