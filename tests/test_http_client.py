import pytest
import requests
from conftest import FakeResponse

from internmako_scraper import USER_AGENT
from internmako_scraper.ingestion.http import BlockedHostError, PoliteClient, TooManyFailures
from internmako_scraper.ingestion.robots import RobotsDisallowed

ALLOW = FakeResponse(200, "User-agent: *\nDisallow:\n")
DENY_JOBS = FakeResponse(200, "User-agent: *\nDisallow: /jobs\n")


def test_sends_official_user_agent_and_timeout(make_client):
    client, session = make_client(
        {"https://a.example/robots.txt": ALLOW, "https://a.example/x": FakeResponse(200, "{}")}
    )
    client.get("https://a.example/x")
    assert all(c["headers"]["User-Agent"] == USER_AGENT for c in session.calls)
    assert all(c["timeout"] == client.timeout for c in session.calls)


def test_waits_at_least_5_seconds_per_domain(make_client, clock):
    client, session = make_client(
        {
            "https://a.example/robots.txt": ALLOW,
            "https://a.example/1": FakeResponse(200, "1"),
            "https://a.example/2": FakeResponse(200, "2"),
            "https://b.example/robots.txt": ALLOW,
            "https://b.example/1": FakeResponse(200, "1"),
        }
    )
    client.get("https://a.example/1")
    client.get("https://b.example/1")
    client.get("https://a.example/2")
    times = {}
    for c in session.calls:
        host = c["url"].split("/")[2]
        if host in times:
            assert c["t"] - times[host] >= 5.0
        times[host] = c["t"]
    assert len(clock.sleeps) >= 2


def test_rejects_delay_below_minimum():
    with pytest.raises(ValueError):
        PoliteClient(min_delay=1)


def test_robots_disallow_blocks_request(make_client):
    client, session = make_client({"https://a.example/robots.txt": DENY_JOBS})
    with pytest.raises(RobotsDisallowed):
        client.get("https://a.example/jobs/1")
    assert [c["url"] for c in session.calls] == ["https://a.example/robots.txt"]


@pytest.mark.parametrize(
    "url", ["https://www.linkedin.com/jobs/1", "https://id.jobstreet.com/x", "https://lnkd.in/a"]
)
def test_blocked_domains_never_requested(make_client, url):
    client, session = make_client({})
    with pytest.raises(BlockedHostError):
        client.get(url)
    assert session.calls == []


def test_redirect_to_blocked_domain_is_rejected(make_client):
    client, _ = make_client(
        {
            "https://a.example/robots.txt": ALLOW,
            "https://a.example/go": FakeResponse(200, "", url="https://www.linkedin.com/jobs/1"),
        }
    )
    with pytest.raises(BlockedHostError):
        client.get("https://a.example/go")


def test_stops_after_three_consecutive_failures(make_client):
    client, _ = make_client(
        {
            "https://a.example/robots.txt": ALLOW,
            "https://a.example/x": [FakeResponse(503)],
            "https://a.example/y": requests.ConnectionError("down"),
        }
    )
    client.get("https://a.example/x")
    with pytest.raises(requests.ConnectionError):
        client.get("https://a.example/y")
    with pytest.raises(TooManyFailures):
        client.get("https://a.example/x")


def test_success_resets_failure_count(make_client):
    client, _ = make_client(
        {
            "https://a.example/robots.txt": ALLOW,
            "https://a.example/bad": FakeResponse(500),
            "https://a.example/ok": FakeResponse(200, "{}"),
        }
    )
    for _ in range(3):
        client.get("https://a.example/bad")
        client.get("https://a.example/ok")


def test_get_json(make_client):
    client, _ = make_client(
        {"https://a.example/robots.txt": ALLOW, "https://a.example/j": FakeResponse(200, '{"a":1}')}
    )
    assert client.get_json("https://a.example/j") == {"a": 1}
