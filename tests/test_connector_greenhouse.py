import json
from pathlib import Path

import pytest
from conftest import FakeResponse

from internmako_scraper.connectors import greenhouse

FIXTURE = Path(__file__).parent / "fixtures" / "connectors" / "greenhouse-board.json"
SOURCE = {
    "id": "greenhouse-contoh-startup",
    "name": "Contoh Startup (Greenhouse)",
    "sourceType": "rss_api",
    "baseUrl": "https://boards.greenhouse.io/contohstartup",
    "robotsAllowed": True,
}


def test_board_token():
    assert greenhouse.board_token("https://boards.greenhouse.io/xendit") == "xendit"
    assert greenhouse.board_token("https://job-boards.greenhouse.io/figma/jobs/1") == "figma"
    assert greenhouse.board_token("https://boards-api.greenhouse.io/v1/boards/gitlab/jobs") == (
        "gitlab"
    )
    with pytest.raises(ValueError):
        greenhouse.board_token("https://jobs.lever.co/ninjavan")


def test_parse_jobs_from_fixture():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    jobs = greenhouse.parse_jobs(data, SOURCE)
    assert [j.external_id for j in jobs] == ["4001001", "4001002", "4001003"]
    first = jobs[0]
    assert first.title == "Data Analyst Intern"
    assert first.org_name == "Contoh Startup"
    assert first.location_text == "Jakarta, Indonesia"
    assert first.departments == ("Data",)
    assert first.posted_at == "2026-12-01"
    assert first.url == "https://boards.greenhouse.io/contohstartup/jobs/4001001"
    assert "dashboard" in first.summary and "<" not in first.summary
    assert jobs[1].org_name == "Contoh Startup"  # dari nama sumber
    assert jobs[1].posted_at == "2026-12-03"


def test_fetch_uses_public_api_through_polite_client(make_client):
    url = greenhouse.api_url(SOURCE)
    assert url == "https://boards-api.greenhouse.io/v1/boards/contohstartup/jobs?content=true"
    client, session = make_client(
        {
            "https://boards-api.greenhouse.io/robots.txt": FakeResponse(404),
            url: FakeResponse(200, FIXTURE.read_text(encoding="utf-8")),
        }
    )
    jobs = greenhouse.fetch(client, SOURCE)
    assert len(jobs) == 3
    assert [c["url"] for c in session.calls] == ["https://boards-api.greenhouse.io/robots.txt", url]
