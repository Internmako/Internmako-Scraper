import json
from pathlib import Path

import pytest

from internmako_scraper.connectors import greenhouse, lever
from internmako_scraper.normalize.skills import job_sections, load_skill_terms, tag_skills

FIX = Path(__file__).parent / "fixtures" / "connectors"
SKILL_IDS = {
    s["id"]
    for s in json.loads(
        (Path(__file__).resolve().parents[1] / "contracts/reference/skills.json").read_text("utf-8")
    )
}


def test_terms_use_taxonomy_ids():
    assert {t.skill_id for t in load_skill_terms()} == SKILL_IDS


@pytest.mark.parametrize(
    ("text", "skill"),
    [
        ("Experience with Python and SQL", "python"),
        ("Experience with Python and SQL", "sql"),
        ("Familiar with postgresql", "sql"),  # alias panjang, huruf kecil
        ("MACHINE LEARNING basics", "machine-learning"),  # tidak peka huruf besar/kecil
        ("Built ML models in Python", "machine-learning"),
        ("QA Intern", "pengujian-perangkat-lunak"),
        ("Python, R, or SQL for data analysis", "r"),
        ("React with TS", "typescript"),
        ("MC untuk acara kampus", "pembawa-acara"),
        ("Pengalaman sebagai EO event musik", "manajemen-acara"),
        ("Paham K3 di lapangan", "keselamatan-dan-kesehatan-kerja"),
        ("Using Git and GitHub", "git"),
        ("C++ or Java", "cpp"),
        ("Arduino / IoT projects", "mikrokontroler-dan-iot"),
        ("Monitoring & Evaluation (M&E) of programs", "monitoring-dan-evaluasi-program"),
    ],
)
def test_positive(text, skill):
    assert skill in tag_skills(text)


@pytest.mark.parametrize(
    ("text", "skill"),
    [
        ("JavaScript developer", "java"),  # kata utuh, bukan potongan
        ("We pour 500 ml of coffee daily", "machine-learning"),  # huruf kecil = bukan singkatan
        ("Join our R&D team", "r"),  # menempel &
        ("Q&A sessions with clients", "pengujian-perangkat-lunak"),
        ("Track TS numbers for the report", "typescript"),  # tanpa konteks pemrograman
        ("The MC of the company is our CEO", "pembawa-acara"),  # tanpa konteks acara
        ("Drive a KIA to client sites", "kesehatan-ibu-dan-anak"),
        ("Department of Energy (DOE) grants", "rancangan-percobaan"),
        ("ppi index tracked monthly", "pengendalian-infeksi"),
        ("Pythonic thinking", "python"),
        ("Las Vegas office", "pengelasan"),
        ("its cad drawings", "autocad"),  # singkatan huruf kecil tidak dicocokkan
    ],
)
def test_negative(text, skill):
    assert skill not in tag_skills(text)


def test_company_and_benefit_sections_are_skipped():
    desc = (
        "About Acme:\nAcme builds machine learning tools for retailers.\n"
        "What you'll do:\nAnalyze sales data with SQL.\n"
        "Benefits\nFree Python course for all staff.\n"
        "Requirements:\nGood Excel skills.\n"
    )
    kept = job_sections(desc)
    assert "SQL" in kept and "Excel" in kept
    assert "machine learning" not in kept and "Python" not in kept
    assert tag_skills("Data Intern", kept)[:1] == ["sql"]


def test_connectors_tag_skills_from_full_description():
    from internmako_scraper.ingestion.mapping import posting_to_vacancy

    gh_src = {"id": "g", "name": "G (Greenhouse)", "baseUrl": "https://boards.greenhouse.io/g"}
    gh = greenhouse.parse_jobs(
        json.loads((FIX / "greenhouse-board.json").read_text("utf-8")), gh_src
    )
    data = next(p for p in gh if p.title == "Data Analyst Intern")
    v = posting_to_vacancy(data, gh_src, "2026-12-19")
    assert {"python", "sql"} <= set(v["skills"])

    lv_src = {"id": "l", "name": "L (Lever)", "baseUrl": "https://jobs.lever.co/l"}
    lv = lever.parse_postings(json.loads((FIX / "lever-postings.json").read_text("utf-8")), lv_src)
    ops = next(p for p in lv if p.title == "Operations Intern")
    assert "Kualifikasi:" in ops.description and "Teknik Industri" in ops.description
