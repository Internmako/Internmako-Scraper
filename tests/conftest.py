import json

import pytest
import requests


class FakeResponse:
    def __init__(self, status_code=200, text="", url=None):
        self.status_code = status_code
        self.text = text
        self.url = url

    def json(self):
        return json.loads(self.text)

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")


class FakeSession:
    """Session palsu: `routes` memetakan URL -> FakeResponse / exception / callable."""

    def __init__(self, routes=None, clock=None):
        self.routes = dict(routes or {})
        self.calls = []
        self.clock = clock

    def get(self, url, headers=None, timeout=None):
        self.calls.append(
            {"url": url, "headers": headers, "timeout": timeout, "t": self.clock and self.clock.t}
        )
        route = self.routes.get(url, FakeResponse(404))
        if isinstance(route, list):
            route = route.pop(0) if len(route) > 1 else route[0]
        if isinstance(route, Exception):
            raise route
        if route.url is None:
            return FakeResponse(route.status_code, route.text, url)
        return route


class FakeClock:
    def __init__(self):
        self.t = 1000.0
        self.sleeps = []

    def __call__(self):
        return self.t

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.t += seconds


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def fake_response():
    return FakeResponse


@pytest.fixture
def make_client(clock):
    from internmako_scraper.ingestion.http import PoliteClient

    def make(routes, **kw):
        session = FakeSession(routes, clock)
        client = PoliteClient(session, sleep=clock.sleep, clock=clock, **kw)
        return client, session

    return make
