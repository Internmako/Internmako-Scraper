import json
from pathlib import Path

import pytest
from conftest import FakeResponse

from internmako_scraper.connectors import workable

ALLOW = FakeResponse(200, "User-agent: *\nDisallow:\n")
FIXTURE = Path(__file__).parent / "fixtures" / "connectors" / "workable-account.json"
SOURCE = {
    "id": "workable-contoh-ritel",
    "name": "Contoh Ritel (Workable)",
    "sourceType": "rss_api",
    "baseUrl": "https://apply.workable.com/contohritel/",
    "robotsAllowed": True,
}


def test_account_name():
    assert workable.account_name("https://apply.workable.com/ajaib/") == "ajaib"
    assert workable.account_name("https://apply.workable.com/api/v1/widget/accounts/x") == "x"
    with pytest.raises(ValueError):
        workable.account_name("https://apply.workable.com/j/AB12CD34EF")
    with pytest.raises(ValueError):
        workable.account_name("https://jobs.ashbyhq.com/x")


def test_parse_jobs_from_fixture():
    jobs = workable.parse_jobs(json.loads(FIXTURE.read_text("utf-8")), SOURCE)
    assert [j.external_id for j in jobs] == ["AB12CD34EF", "ZX98YW76VU"]
    intern, writer = jobs
    assert intern.org_name == "Contoh Ritel"
    assert intern.location_text == "Makassar, Indonesia"
    assert intern.employment_type == "Internship"
    assert intern.workplace_text == ""
    assert intern.departments == ("Strategy", "Business Development")
    assert intern.posted_at == "2026-12-04"
    assert intern.apply_url.endswith("/apply")
    assert writer.workplace_text == "remote"
    assert writer.location_text == "Jakarta, Indonesia / Kuala Lumpur, Malaysia"


def test_fetch_through_polite_client(make_client):
    url = workable.api_url(SOURCE)
    assert url == "https://apply.workable.com/api/v1/widget/accounts/contohritel"
    client, session = make_client(
        {
            "https://apply.workable.com/robots.txt": ALLOW,
            url: FakeResponse(200, FIXTURE.read_text("utf-8")),
        }
    )
    assert len(workable.fetch(client, SOURCE)) == 2
    assert [c["url"] for c in session.calls] == ["https://apply.workable.com/robots.txt", url]
