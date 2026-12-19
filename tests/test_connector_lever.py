import json
from pathlib import Path

import pytest
from conftest import FakeResponse

from internmako_scraper.connectors import lever

FIXTURE = Path(__file__).parent / "fixtures" / "connectors" / "lever-postings.json"
SOURCE = {
    "id": "lever-contoh-logistik",
    "name": "Contoh Logistik (Lever)",
    "sourceType": "rss_api",
    "baseUrl": "https://jobs.lever.co/contohlogistik",
    "robotsAllowed": True,
}


def test_board_site():
    assert lever.board_site("https://jobs.lever.co/ninjavan") == ("api.lever.co", "ninjavan")
    assert lever.board_site("https://jobs.eu.lever.co/x/123") == ("api.eu.lever.co", "x")
    with pytest.raises(ValueError):
        lever.board_site("https://boards.greenhouse.io/xendit")


def test_parse_postings_from_fixture():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    jobs = lever.parse_postings(data, SOURCE)
    assert [j.external_id for j in jobs] == ["a1b2c3d4-0001", "a1b2c3d4-0002", "a1b2c3d4-0003"]
    ops, mkt, mgr = jobs
    assert ops.title == "Operations Intern"
    assert ops.org_name == "Contoh Logistik"
    assert ops.employment_type == "Internship"
    assert ops.workplace_text == "onsite"
    assert ops.departments == ("Operations", "Supply Chain")
    assert ops.posted_at == "2025-12-06"
    assert ops.apply_url.endswith("/apply")
    assert mkt.location_text == "Makassar"
    assert mkt.pay_text.startswith("IDR 2000000")
    assert mgr.workplace_text == ""  # "unspecified" tidak dipakai sebagai petunjuk


def test_fetch_uses_public_api_through_polite_client(make_client):
    url = lever.api_url(SOURCE)
    assert url == "https://api.lever.co/v0/postings/contohlogistik?mode=json"
    client, session = make_client(
        {
            "https://api.lever.co/robots.txt": FakeResponse(200, "User-agent: *\nDisallow:\n"),
            url: FakeResponse(200, FIXTURE.read_text(encoding="utf-8")),
        }
    )
    assert len(lever.fetch(client, SOURCE)) == 3
    assert [c["url"] for c in session.calls] == ["https://api.lever.co/robots.txt", url]
