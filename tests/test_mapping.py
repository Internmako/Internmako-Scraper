import json
import sys
from pathlib import Path

from internmako_scraper.connectors import greenhouse, lever
from internmako_scraper.connectors.base import RawPosting
from internmako_scraper.ingestion.mapping import (
    posting_to_vacancy,
    postings_to_vacancies,
    slugify,
)
from internmako_scraper.normalize import normalize_study_programs

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import validate_outputs as vo  # noqa: E402

FIX = Path(__file__).parent / "fixtures" / "connectors"
GH_SOURCE = {
    "id": "greenhouse-contoh-startup",
    "name": "Contoh Startup (Greenhouse)",
    "baseUrl": "https://boards.greenhouse.io/contohstartup",
    "orgType": "startup",
}
LV_SOURCE = {
    "id": "lever-contoh-logistik",
    "name": "Contoh Logistik (Lever)",
    "baseUrl": "https://jobs.lever.co/contohlogistik",
}


def all_vacancies():
    gh = greenhouse.parse_jobs(
        json.loads((FIX / "greenhouse-board.json").read_text("utf-8")), GH_SOURCE
    )
    lv = lever.parse_postings(
        json.loads((FIX / "lever-postings.json").read_text("utf-8")), LV_SOURCE
    )
    sources = {GH_SOURCE["id"]: GH_SOURCE, LV_SOURCE["id"]: LV_SOURCE}
    return postings_to_vacancies(gh + lv, sources, "2026-12-19")


def validate(tmp_path, monkeypatch, items):
    (tmp_path / "curated").mkdir()
    (tmp_path / "curated" / "dry-run.json").write_text(json.dumps(items), encoding="utf-8")
    monkeypatch.setattr(vo, "ROOT", tmp_path)
    errors: list[str] = []
    vo.check_vacancies(errors)
    return errors


def test_connector_output_passes_validator(tmp_path, monkeypatch):
    items = all_vacancies()
    assert len(items) == 6
    assert validate(tmp_path, monkeypatch, items) == []


def test_fields_are_normalized():
    by_title = {v["title"]: v for v in all_vacancies()}
    data = by_title["Data Analyst Intern"]
    assert data["status"] == "draft"
    assert data["org"] == {
        "id": "contoh-startup",
        "name": "Contoh Startup",
        "type": "startup",
        "logo": None,
    }
    assert data["region"] == "indonesia_other"
    assert data["mode"] == "onsite"
    assert data["track"] == "corporate"
    assert data["pay"] == "unknown"
    assert "s1-statistika" in data["studyProgramIds"] and not data["openToAllMajors"]
    assert data["openedAt"] == "2026-12-01"
    assert data["lastVerifiedAt"] == "2026-12-19"
    assert data["sourceUrl"] == data["applicationUrl"]
    assert by_title["Software Engineer Intern (Backend)"]["mode"] == "remote"
    mkt = by_title["Marketing Intern"]
    assert (mkt["region"], mkt["mode"], mkt["pay"]) == ("makassar", "hybrid", "paid")
    assert mkt["org"]["type"] == "corporate"  # tanpa orgType di sumber
    assert by_title["Engineering Manager"]["region"] == "international"
    # Lever `country: "SG"`, lokasi "Singapore": negara tertulis, kota tidak.
    eng = by_title["Engineering Manager"]
    assert (eng["locationCity"], eng["locationCountry"]) == ("", "Singapore")
    assert (data["locationCity"], data["locationCountry"]) == ("Jakarta", "Indonesia")
    assert (mkt["locationCity"], mkt["locationCountry"]) == ("Makassar", "Indonesia")


def test_unknown_field_is_open_to_all_majors():
    p = RawPosting(
        source_id="s",
        external_id="1",
        title="Generalist Intern",
        org_name="Org",
        url="https://x.example/1",
        location_text="Jakarta",
    )
    v = posting_to_vacancy(p, {"id": "s"}, "2026-12-19")
    assert v["openToAllMajors"] is True and v["studyProgramIds"] == []
    assert v["applicationUrl"] == "https://x.example/1"


def test_study_program_mapping():
    assert "s1-ilmu-hukum" in normalize_study_programs("Legal Intern")
    assert "s1-teknik-industri" in normalize_study_programs("Operations Intern", "Supply Chain")
    assert normalize_study_programs("Generalist Intern") == []


def test_hr_and_operations_words_alone_do_not_mean_psychology():
    fde = normalize_study_programs(
        "Forward Deployed Engineer Intern (HR Technology)", "Internships & Emerging Talent"
    )
    assert "s1-psikologi" not in fde and "s1-manajemen" not in fde
    assert "s1-teknik-informatika" in fde
    ops = normalize_study_programs("Institutional Operations Intern")
    assert ops == ["s1-manajemen"]
    for title in ("HR Intern", "People Operations Intern", "Talent Acquisition Intern"):
        assert normalize_study_programs(title) == ["s1-manajemen"], title
    assert normalize_study_programs("Intern", "People") == []
    assert "s1-psikologi" in normalize_study_programs("Psychology Research Intern")
    assert "s1-psikologi" in normalize_study_programs("Organizational Development Intern")
    assert "s1-teknik-industri" in normalize_study_programs("Supply Chain Operations Intern")


def test_slug_and_duplicate_ids():
    assert slugify("Software Engineer Intern (Backend)") == "software-engineer-intern-backend"
    p = RawPosting(
        source_id="s",
        external_id="A-1",
        title="Intern",
        org_name="Org",
        url="https://x.example/1",
        location_text="Jakarta",
    )
    out = postings_to_vacancies([p, p], {"s": {"id": "s"}}, "2026-12-19")
    assert len(out) == 1 and out[0]["id"] == "intern-org-a-1"


def test_region_falls_back_to_title_then_offices():
    from internmako_scraper.ingestion.mapping import resolve_region

    def p(**kw):
        base = dict(source_id="s", external_id="1", title="Intern", org_name="O", url="https://x/1")
        return RawPosting(**(base | kw))

    assert resolve_region(p(location_text="In-Office", title="PM Intern - Austin, TX")) == (
        "international"
    )
    assert resolve_region(p(location_text="Hybrid", extra_locations=("Lisbon, Portugal",))) == (
        "international"
    )
    assert resolve_region(p(location_text="Remote")) is None


def test_unknown_location_is_held_not_guessed():
    from internmako_scraper.ingestion.mapping import map_postings

    ok = RawPosting(
        source_id="s",
        external_id="1",
        title="Intern",
        org_name="O",
        url="https://x/1",
        location_text="Jakarta",
    )
    unknown = RawPosting(
        source_id="s",
        external_id="2",
        title="Intern",
        org_name="O",
        url="https://x/2",
        location_text="Remote",
    )
    vacancies, held = map_postings([ok, unknown], {"s": {"id": "s"}}, "2026-12-19")
    assert [v["id"] for v in vacancies] == ["intern-o-1"]
    assert held[0]["url"] == "https://x/2" and "lokasi tidak dikenal" in held[0]["reason"]


def test_pay_is_read_from_title():
    p = RawPosting(
        source_id="s",
        external_id="9",
        title="Human Resources Intern (Paid Internship - January 2027 Intake)",
        org_name="O",
        url="https://x/9",
        location_text="Manila, Philippines",
    )
    assert posting_to_vacancy(p, {"id": "s"}, "2026-12-19")["pay"] == "paid"
