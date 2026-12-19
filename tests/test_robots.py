from pathlib import Path

import pytest

from internmako_scraper.ingestion.robots import RobotsDisallowed, RobotsGuard, robots_url

FIXTURES = Path(__file__).parent / "fixtures" / "robots"


def fixture(name):
    return (FIXTURES / name).read_text(encoding="utf-8")


class FakeFetch:
    def __init__(self, status=200, text="", exc=None):
        self.status, self.text, self.exc = status, text, exc
        self.calls = []

    def __call__(self, url):
        self.calls.append(url)
        if self.exc:
            raise self.exc
        return self.status, self.text


def test_robots_url():
    assert robots_url("https://jobs.lever.co/x/123?a=1") == "https://jobs.lever.co/robots.txt"
    with pytest.raises(ValueError):
        robots_url("ftp://example.com/x")


def test_allow_all():
    guard = RobotsGuard(FakeFetch(text=fixture("allow-all.txt")))
    assert guard.allowed("https://example.com/jobs/1")


def test_disallow_all_raises():
    guard = RobotsGuard(FakeFetch(text=fixture("disallow-all.txt")))
    assert not guard.allowed("https://example.com/")
    with pytest.raises(RobotsDisallowed):
        guard.check("https://example.com/careers")


def test_path_specific_rules():
    guard = RobotsGuard(FakeFetch(text=fixture("disallow-jobs.txt")))
    assert not guard.allowed("https://example.com/jobs/123")
    assert guard.allowed("https://example.com/careers")


def test_rules_for_our_user_agent():
    guard = RobotsGuard(FakeFetch(text=fixture("block-our-bot.txt")))
    assert not guard.allowed("https://example.com/careers")
    other = RobotsGuard(FakeFetch(text=fixture("block-our-bot.txt")), user_agent="OtherBot/1.0")
    assert other.allowed("https://example.com/careers")


@pytest.mark.parametrize(
    "fetch, expected",
    [
        (FakeFetch(status=404), True),
        (FakeFetch(status=410), True),
        (FakeFetch(status=401), False),
        (FakeFetch(status=403), False),
        (FakeFetch(status=503), False),
        (FakeFetch(exc=TimeoutError("timeout")), False),
    ],
)
def test_unreadable_robots(fetch, expected):
    assert RobotsGuard(fetch).allowed("https://example.com/jobs") is expected


def test_robots_is_fetched_once_per_origin():
    fetch = FakeFetch(text=fixture("allow-all.txt"))
    guard = RobotsGuard(fetch)
    guard.allowed("https://example.com/a")
    guard.allowed("https://example.com/b")
    guard.allowed("https://other.example.com/a")
    assert fetch.calls == ["https://example.com/robots.txt", "https://other.example.com/robots.txt"]
