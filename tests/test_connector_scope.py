import pytest

from internmako_scraper.connectors.base import RawPosting
from internmako_scraper.connectors.filters import (
    REASON_ABROAD_ONSITE,
    REASON_NOT_INTERNSHIP,
    REASON_REMOTE_RESTRICTED,
    filter_postings,
    scope_reason,
)

LONG_ABOUT = "We build tools for teams. " * 40  # deskripsi panjang: pembatas ada di akhir


def p(**kw):
    base = dict(
        source_id="s", external_id="1", title="Data Intern", org_name="O", url="https://x/1"
    )
    return RawPosting(**(base | kw))


@pytest.mark.parametrize(
    ("posting", "reason"),
    [
        (p(location_text="Jakarta, Indonesia"), None),
        (p(location_text="Makassar", workplace_text="hybrid"), None),
        (p(location_text="Hybrid", extra_locations=("Jakarta, Indonesia",)), None),
        (p(location_text="Singapore"), REASON_ABROAD_ONSITE),
        (p(location_text="London, United Kingdom", workplace_text="hybrid"), REASON_ABROAD_ONSITE),
        (p(location_text="Remote - Indonesia"), None),
        (p(location_text="Remote - USA"), REASON_REMOTE_RESTRICTED),
        (p(location_text="Remote, EMEA"), REASON_REMOTE_RESTRICTED),
        (p(location_text="Remote - APAC"), None),
        # Lokasi menyebut negara lain, tapi deskripsi lengkap menyebut Indonesia.
        (
            p(location_text="Remote - Singapore", description="Open to candidates in Indonesia."),
            None,
        ),
        (p(location_text="Remote", description=LONG_ABOUT), None),
        (p(location_text="Remote", description=LONG_ABOUT + "This role is open worldwide."), None),
        (
            p(
                location_text="Remote",
                summary=LONG_ABOUT[:500],
                description=LONG_ABOUT + "You must be located in the United States.",
            ),
            REASON_REMOTE_RESTRICTED,
        ),
        (
            p(location_text="Distributed", description="Must be authorized to work in Canada."),
            REASON_REMOTE_RESTRICTED,
        ),
        (
            p(
                location_text="Remote",
                description="Candidates must be based in Southeast Asia (e.g. Indonesia).",
            ),
            None,
        ),
        # Lokasi tidak dikenal dan bukan remote: diteruskan untuk ditahan pemetaan.
        (p(location_text="Kantor pusat"), None),
    ],
)
def test_scope_reason(posting, reason):
    assert scope_reason(posting) == reason


def test_filter_counts_reasons():
    postings = [
        p(external_id="1", location_text="Jakarta"),
        p(external_id="2", title="Senior Engineer", location_text="Jakarta"),
        p(external_id="3", location_text="Tokyo, Japan"),
        p(external_id="4", location_text="Remote - USA"),
    ]
    kept, dropped = filter_postings(postings)
    assert [x.external_id for x in kept] == ["1"]
    assert [r for _, r in dropped] == [
        REASON_NOT_INTERNSHIP,
        REASON_ABROAD_ONSITE,
        REASON_REMOTE_RESTRICTED,
    ]
