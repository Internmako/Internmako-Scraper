import pytest

from internmako_scraper.linkcheck.detect import classify_page, page_text


def test_open_page():
    r = classify_page(200, "<h1>Data Analyst Intern</h1><p>Kirim CV kamu.</p>")
    assert r.verdict == "open"


def test_closed_phrase_on_200_page():
    r = classify_page(200, "<div class='alert'>Mohon maaf, lowongan ini sudah ditutup.</div>")
    assert r.verdict == "closed"
    assert "lowongan ini sudah ditutup" in r.reason


def test_phrase_inside_script_is_ignored():
    body = "<script>var msg = 'lowongan sudah ditutup';</script><h1>Magang Data</h1>"
    assert classify_page(200, body).verdict == "open"


@pytest.mark.parametrize("status", [404, 410])
def test_gone_is_closed(status):
    assert classify_page(status, "").verdict == "closed"


@pytest.mark.parametrize("status", [None, 301, 401, 403, 429, 500, 503])
def test_unclear_statuses_are_uncertain(status):
    assert classify_page(status, "lowongan sudah ditutup").verdict == "uncertain"


def test_page_text_strips_tags_and_accents():
    assert page_text("<p>Pendaftaran&nbsp;<b>TELAH</b> ditutup!</p>") == "pendaftaran telah ditutup"
