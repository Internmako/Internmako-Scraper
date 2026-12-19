import json
from pathlib import Path

import pytest
from conftest import FakeResponse

from internmako_scraper.connectors import smartrecruiters as sr
from internmako_scraper.ingestion.robots import RobotsDisallowed

FIXTURE = Path(__file__).parent / "fixtures" / "connectors" / "smartrecruiters-postings.json"
SOURCE = {
    "id": "smartrecruiters-contoh-ngo",
    "name": "Contoh NGO (SmartRecruiters)",
    "sourceType": "rss_api",
    "baseUrl": "https://jobs.smartrecruiters.com/ContohNGO",
    "robotsAllowed": True,
}
ALLOW = FakeResponse(200, "User-agent: *\nDisallow:\n")
# Isi robots.txt api.smartrecruiters.com saat dicek 2026-12-19.
REAL_ROBOTS = FakeResponse(
    200, "User-agent: LinkedInBot\nAllow: /v1/companies/\nUser-agent: *\nDisallow: /\n"
)


def test_company_id():
    assert sr.company_id("https://jobs.smartrecruiters.com/Proforest") == "Proforest"
    assert sr.company_id("https://careers.smartrecruiters.com/X/jobs") == "X"
    with pytest.raises(ValueError):
        sr.company_id("https://apply.workable.com/ajaib/")


def test_parse_postings_from_fixture():
    jobs = sr.parse_postings(json.loads(FIXTURE.read_text("utf-8")), SOURCE)
    assert [j.external_id for j in jobs] == ["744000099990001", "744000099990002"]
    intern, analyst = jobs
    assert intern.org_name == "Contoh NGO"
    assert intern.url == "https://jobs.smartrecruiters.com/ContohNGO/744000099990001"
    assert intern.location_text == "Jakarta, Jakarta, Indonesia"
    assert intern.workplace_text == "hybrid"
    assert intern.employment_type == "Internship"
    assert intern.departments == ("Communications", "Marketing")
    assert intern.posted_at == "2026-12-03"
    assert analyst.workplace_text == "remote"
    assert analyst.location_text == "Kuala Lumpur, Malaysia"


def test_fetch_paginates_through_polite_client(make_client):
    page1 = {"totalFound": 101, "content": [{"id": str(i), "name": f"Job {i}"} for i in range(100)]}
    page2 = {"totalFound": 101, "content": [{"id": "100", "name": "Intern"}]}
    client, session = make_client(
        {
            "https://api.smartrecruiters.com/robots.txt": ALLOW,
            sr.api_url(SOURCE, 0): FakeResponse(200, json.dumps(page1)),
            sr.api_url(SOURCE, 100): FakeResponse(200, json.dumps(page2)),
        }
    )
    assert len(sr.fetch(client, SOURCE)) == 101
    assert len(session.calls) == 3


def test_fetch_refused_by_real_robots(make_client):
    client, session = make_client({"https://api.smartrecruiters.com/robots.txt": REAL_ROBOTS})
    with pytest.raises(RobotsDisallowed):
        sr.fetch(client, SOURCE)
    assert len(session.calls) == 1
