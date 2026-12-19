from pathlib import Path

import pytest
from conftest import FakeResponse

from internmako_scraper.connectors import connector_for, jsonld
from internmako_scraper.connectors.jsonld import PageSkipped, login_or_captcha
from internmako_scraper.ingestion.robots import RobotsDisallowed

DIR = Path(__file__).parent / "fixtures" / "jsonld"
ALLOW = FakeResponse(200, "User-agent: *\nDisallow:\n")
URL = "https://karier.contoh.example/lowongan"
SOURCE = {
    "id": "karier-contoh",
    "name": "Contoh",
    "sourceType": "html_scraper",
    "baseUrl": URL,
    "robotsAllowed": True,
}
OK_PAGE = (DIR / "single-object.html").read_text(encoding="utf-8")


def test_html_scraper_sources_use_jsonld_adapter():
    assert connector_for(SOURCE) is jsonld.fetch


def test_fetch_reads_allowed_page(make_client):
    client, _ = make_client(
        {"https://karier.contoh.example/robots.txt": ALLOW, URL: FakeResponse(200, OK_PAGE)}
    )
    raws = jsonld.fetch(client, SOURCE)
    assert [r.title for r in raws] == ["Magang Akuntansi"]


def test_robots_disallow_skips_page(make_client):
    client, session = make_client(
        {
            "https://karier.contoh.example/robots.txt": FakeResponse(
                200, "User-agent: *\nDisallow: /lowongan\n"
            )
        }
    )
    with pytest.raises(RobotsDisallowed):
        jsonld.fetch(client, SOURCE)
    assert all(c["url"] != URL for c in session.calls)


@pytest.mark.parametrize("status", [401, 403])
def test_401_403_skip_page(make_client, status):
    client, _ = make_client(
        {"https://karier.contoh.example/robots.txt": ALLOW, URL: FakeResponse(status, OK_PAGE)}
    )
    with pytest.raises(PageSkipped, match=str(status)):
        jsonld.fetch(client, SOURCE)


@pytest.mark.parametrize(
    "html, reason",
    [
        ('<form action="/login"><input name="u"></form>', "login"),
        ('<form><input type="password" name="p"></form>', "password"),
        ('<form id="signin-form"></form>', "login"),
        ('<div class="g-recaptcha" data-sitekey="x"></div>', "CAPTCHA"),
        (
            '<script src="https://challenges.cloudflare.com/turnstile/v0/api.js"></script>',
            "CAPTCHA",
        ),
        ("<p>Please complete the captcha to continue</p>", "CAPTCHA"),
    ],
)
def test_login_or_captcha_detected(html, reason):
    assert reason in login_or_captcha(html)


def test_login_page_with_jobposting_is_skipped(make_client):
    page = OK_PAGE.replace("<h1>", '<form action="/auth/masuk"><input type="password"></form><h1>')
    client, _ = make_client(
        {"https://karier.contoh.example/robots.txt": ALLOW, URL: FakeResponse(200, page)}
    )
    with pytest.raises(PageSkipped):
        jsonld.fetch(client, SOURCE)


def test_plain_career_page_is_not_flagged():
    assert login_or_captcha(OK_PAGE) is None
    assert login_or_captcha('<form action="/cari"><input name="q"></form>') is None
