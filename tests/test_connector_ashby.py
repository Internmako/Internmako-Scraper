import json
from pathlib import Path

import pytest
from conftest import FakeResponse

from internmako_scraper.connectors import ashby
from internmako_scraper.ingestion.robots import RobotsDisallowed

FIXTURE = Path(__file__).parent / "fixtures" / "connectors" / "ashby-board.json"
SOURCE = {
    "id": "ashby-contoh-fintech",
    "name": "Contoh Fintech (Ashby)",
    "sourceType": "rss_api",
    "baseUrl": "https://jobs.ashbyhq.com/contohfintech",
    "robotsAllowed": True,
}


def test_board_name():
    assert ashby.board_name("https://jobs.ashbyhq.com/contohfintech") == "contohfintech"
    with pytest.raises(ValueError):
        ashby.board_name("https://apply.workable.com/ajaib/")


def test_parse_jobs_from_fixture():
    jobs = ashby.parse_jobs(json.loads(FIXTURE.read_text("utf-8")), SOURCE)
    assert [j.external_id for j in jobs] == ["6f1d2a3b-0001", "6f1d2a3b-0002"]  # isListed false
    design, backend = jobs
    assert design.org_name == "Contoh Fintech"
    assert design.employment_type == "Intern"
    assert design.workplace_text == "hybrid"
    assert design.location_text == "Jakarta, Indonesia"
    assert design.departments == ("Design", "Product Design")
    assert design.posted_at == "2026-12-02"
    assert design.pay_text == "IDR 4M per month"
    assert design.apply_url.endswith("/application")
    assert backend.workplace_text == "remote"
    assert backend.location_text == "Singapore, Remote - APAC"
    assert backend.summary == "Build payment rails."


def test_fetch_through_polite_client(make_client):
    url = ashby.api_url(SOURCE)
    client, session = make_client(
        {
            "https://api.ashbyhq.com/robots.txt": FakeResponse(404),
            url: FakeResponse(200, FIXTURE.read_text("utf-8")),
        }
    )
    assert len(ashby.fetch(client, SOURCE)) == 2
    assert session.calls[-1]["url"] == url


def test_fetch_refused_when_robots_unreadable(make_client):
    # Kondisi nyata 2026-12-19: robots.txt api.ashbyhq.com menjawab 401.
    client, session = make_client({"https://api.ashbyhq.com/robots.txt": FakeResponse(401)})
    with pytest.raises(RobotsDisallowed):
        ashby.fetch(client, SOURCE)
    assert [c["url"] for c in session.calls] == ["https://api.ashbyhq.com/robots.txt"]
