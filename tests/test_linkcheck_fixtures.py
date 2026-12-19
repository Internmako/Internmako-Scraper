"""Set uji halaman nyata-tiruan: target A5 >= 95% halaman tutup terdeteksi, 0 halaman buka salah."""

import json
from pathlib import Path

import pytest

from internmako_scraper.linkcheck.detect import classify_page

DIR = Path(__file__).parent / "fixtures" / "linkcheck"
CASES = json.loads((DIR / "cases.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", CASES, ids=[c["file"] for c in CASES])
def test_fixture_page(case):
    body = (DIR / case["file"]).read_text(encoding="utf-8")
    assert classify_page(case["status"], body).verdict == case["expected"]


def test_fixture_set_size_and_targets():
    assert len(CASES) >= 20
    closed = [c for c in CASES if c["expected"] == "closed"]
    opened = [c for c in CASES if c["expected"] == "open"]
    assert len(closed) >= 10 and len(opened) >= 5

    def verdict(c):
        return classify_page(c["status"], (DIR / c["file"]).read_text(encoding="utf-8")).verdict

    detected = sum(verdict(c) == "closed" for c in closed)
    assert detected / len(closed) >= 0.95
    assert sum(verdict(c) == "closed" for c in opened) == 0


def test_google_forms_closed_both_languages():
    for name in ("gforms-closed-en.html", "gforms-closed-id.html"):
        body = (DIR / name).read_text(encoding="utf-8")
        assert classify_page(200, body).verdict == "closed", name
