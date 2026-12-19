from internmako_scraper.connectors.jsonld import job_posting_to_raw
from internmako_scraper.ingestion.mapping import posting_to_vacancy

SOURCE = {"id": "karier-contoh", "name": "PT Contoh Nusantara", "orgType": "bumn"}
PAGE = "https://karier.contoh.co.id/lowongan/magang-akuntansi"

JP = {
    "@type": "JobPosting",
    "title": "Magang Akuntansi",
    "description": "<p>Membantu tim keuangan menyusun laporan bulanan.</p>",
    "identifier": {"@type": "PropertyValue", "name": "PT Contoh", "value": "MAG-2027-01"},
    "hiringOrganization": {"@type": "Organization", "name": "PT Contoh Nusantara"},
    "jobLocation": {
        "@type": "Place",
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Makassar",
            "addressRegion": "Sulawesi Selatan",
            "addressCountry": "ID",
        },
    },
    "employmentType": "INTERN",
    "datePosted": "2026-12-01T08:00:00+08:00",
    "validThrough": "2027-01-15T23:59:00+08:00",
    "url": "https://karier.contoh.co.id/apply/MAG-2027-01",
    "baseSalary": {
        "@type": "MonetaryAmount",
        "currency": "IDR",
        "value": {"@type": "QuantitativeValue", "value": 2000000, "unitText": "MONTH"},
    },
}


def test_fields_map_to_raw_posting():
    raw = job_posting_to_raw(JP, SOURCE, PAGE)
    assert raw.title == "Magang Akuntansi"
    assert raw.org_name == "PT Contoh Nusantara"
    assert raw.external_id == "MAG-2027-01"
    assert raw.location_text == "Makassar, Sulawesi Selatan, ID"
    assert raw.employment_type == "INTERN"
    assert raw.posted_at == "2026-12-01"
    assert raw.deadline == "2027-01-15"
    assert raw.apply_url == "https://karier.contoh.co.id/apply/MAG-2027-01"
    assert raw.url == PAGE
    assert raw.pay_text == "IDR 2000000 MONTH"
    assert raw.summary == "Membantu tim keuangan menyusun laporan bulanan."


def test_maps_to_valid_draft_vacancy():
    v = posting_to_vacancy(job_posting_to_raw(JP, SOURCE, PAGE), SOURCE, "2026-12-19")
    assert v["status"] == "draft"
    assert v["deadline"] == "2027-01-15"
    assert v["openedAt"] == "2026-12-01"
    assert v["applicationUrl"] == "https://karier.contoh.co.id/apply/MAG-2027-01"
    assert v["sourceUrl"] == PAGE
    assert (v["region"], v["mode"], v["pay"], v["track"]) == (
        "makassar",
        "onsite",
        "paid",
        "government",
    )
    assert v["org"]["type"] == "bumn"
    assert "s1-akuntansi" in v["studyProgramIds"]


def test_telecommute_and_missing_fields():
    jp = {
        "@type": "JobPosting",
        "title": "Remote Content Intern",
        "jobLocationType": "TELECOMMUTE",
        "applicantLocationRequirements": {"@type": "Country", "name": "Indonesia"},
        "hiringOrganization": "Startup Contoh",
        "datePosted": "2026-12-10",
    }
    raw = job_posting_to_raw(jp, SOURCE, PAGE)
    assert raw.workplace_text == "remote"
    assert raw.location_text == "Indonesia"
    assert raw.org_name == "Startup Contoh"
    assert raw.deadline is None
    assert raw.apply_url == PAGE
    v = posting_to_vacancy(raw, SOURCE, "2026-12-19")
    assert v["mode"] == "remote" and v["deadline"] is None


def test_without_title_is_skipped():
    assert job_posting_to_raw({"@type": "JobPosting"}, SOURCE, PAGE) is None
