import json
from pathlib import Path

import pytest

from internmako_scraper.connectors import jsonld, workable
from internmako_scraper.connectors.base import RawPosting
from internmako_scraper.ingestion.mapping import posting_to_vacancy, resolve_city_country
from internmako_scraper.normalize.location import country_name, parse_location

FIX = Path(__file__).parent / "fixtures"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Jakarta, Indonesia", ("Jakarta", "Indonesia")),
        ("Jakarta", ("Jakarta", "")),
        ("Makassar, Sulawesi Selatan, Indonesia", ("Makassar", "Indonesia")),
        ("Remote - Indonesia", ("", "Indonesia")),
        ("Remote, United States", ("", "United States")),
        ("Remote - USA", ("", "United States")),
        ("Singapore", ("", "Singapore")),
        ("Singapore, Singapore", ("Singapore", "Singapore")),
        ("Subang Jaya, Selangor, Malaysia", ("Subang Jaya", "Malaysia")),
        ("San Francisco, CA • New York, NY • United States", ("San Francisco", "")),
        ("Jakarta, Indonesia / Kuala Lumpur, Malaysia", ("Jakarta", "Indonesia")),
        ("Hybrid - New York, NY", ("New York", "")),
        ("Jakarta (Hybrid)", ("Jakarta", "")),
        ("Hybrid", ("", "")),
        ("Remote", ("", "")),
        ("N/A", ("", "")),
        ("", ("", "")),
        (None, ("", "")),
        # Kode dua huruf di teks bebas = kode negara bagian, bukan negara.
        ("Indianapolis, IN", ("Indianapolis", "")),
        ("Denver, CO", ("Denver", "")),
        # Daftar banyak kota/negara bukan alamat: tidak diisi.
        ("Seattle, San Francisco, New York, Chicago, Remote in the US, Canada", ("", "")),
        ("New York, US, Canada", ("", "")),
        ("Remote in the US", ("", "United States")),
        ("Remote - APAC", ("", "")),
        ("Bandung atau Jakarta", ("Bandung", "")),
    ],
)
def test_parse_location(text, expected):
    assert parse_location(text) == expected


def test_country_codes_only_from_structured_fields():
    assert country_name("ID", structured=True) == "Indonesia"
    assert country_name("SG", structured=True) == "Singapore"
    assert country_name("ID") == ""
    assert country_name({"@type": "Country", "name": "ID"}, structured=True) == "Indonesia"
    assert country_name("Atlantis", structured=True) == ""


def posting(**kw):
    base = dict(source_id="s", external_id="1", title="Intern", org_name="O", url="https://x/1")
    return RawPosting(**(base | kw))


def test_structured_fields_win_and_nothing_is_guessed():
    p = posting(location_text="Jakarta / Kuala Lumpur", city="Jakarta", country="Indonesia")
    assert resolve_city_country(p, "indonesia_other") == ("Jakarta", "Indonesia")
    # Kota tanpa negara di luar negeri: negara tetap kosong.
    assert resolve_city_country(posting(location_text="San Francisco, CA"), "international") == (
        "San Francisco",
        "",
    )
    # Kota Indonesia tanpa nama negara: negara mengikuti region yang terbaca dari teks itu.
    assert resolve_city_country(posting(location_text="Jakarta"), "indonesia_other") == (
        "Jakarta",
        "Indonesia",
    )


def test_offices_used_as_one_pair():
    p = posting(location_text="Hybrid", extra_locations=("Lisbon, Portugal", "Jakarta"))
    v = posting_to_vacancy(p, {"id": "s"}, "2026-12-19")
    assert (v["locationCity"], v["locationCountry"]) == ("Lisbon", "Portugal")


def test_workable_locations_are_structured():
    data = json.loads((FIX / "connectors" / "workable-account.json").read_text("utf-8"))
    src = {"id": "w", "name": "Contoh (Workable)", "baseUrl": "https://apply.workable.com/x/"}
    jobs = workable.parse_jobs(data, src)
    assert [(j.city, j.country) for j in jobs[:2]] == [
        ("Makassar", "Indonesia"),
        ("Jakarta", "Indonesia"),
    ]


def test_jsonld_address_is_structured():
    html = (FIX / "jsonld" / "single-object.html").read_text("utf-8")
    jps = jsonld.extract_job_postings(html)
    raw = jsonld.job_posting_to_raw(jps[0], {"id": "j", "name": "J"}, "https://x/1")
    assert raw.country == "ID"
    assert country_name(raw.country, structured=True) == "Indonesia"
    assert raw.city
