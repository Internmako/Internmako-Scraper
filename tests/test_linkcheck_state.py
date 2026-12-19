import pytest

from internmako_scraper.linkcheck.detect import classify_page
from internmako_scraper.linkcheck.state import LinkState, apply_check


def run(verdicts, start=None):
    state = start or LinkState()
    history = []
    for v in verdicts:
        state = apply_check(state, v)
        history.append(state.status)
    return history


def test_single_closed_check_is_only_uncertain():
    assert run(["closed"]) == ["uncertain"]


def test_two_consecutive_closed_checks_close():
    assert run(["closed", "closed"]) == ["uncertain", "closed"]
    assert run(["closed", "closed", "closed"])[-1] == "closed"


def test_open_or_uncertain_breaks_the_streak():
    assert run(["closed", "open", "closed"]) == ["uncertain", "open", "uncertain"]
    assert run(["closed", "uncertain", "closed"]) == ["uncertain", "uncertain", "uncertain"]


def test_reopened_link_returns_to_open():
    assert run(["closed", "closed", "open"])[-1] == "open"


def test_accepts_check_results_from_classifier():
    state = LinkState()
    for _ in range(2):
        state = apply_check(state, classify_page(404))
    assert state == LinkState("closed", 2)


def test_unknown_verdict_is_rejected():
    with pytest.raises(ValueError):
        apply_check(LinkState(), "expired")
