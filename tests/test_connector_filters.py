import pytest

from internmako_scraper.connectors.base import RawPosting
from internmako_scraper.connectors.filters import internships_only, is_internship


@pytest.mark.parametrize(
    "title, employment_type",
    [
        ("Data Analyst Intern", ""),
        ("Internship, Marketing", ""),
        ("Intern - Retail Network Management", ""),
        ("Software Engineer (Internship)", ""),
        ("Magang Akuntansi", ""),
        ("Program Magang Bersertifikat", ""),
        ("Mahasiswa Praktik Kerja Lapangan (PKL)", ""),
        ("Management Trainee 2027", ""),
        ("Operations Support", "Internship"),
        ("Product Design", "Intern"),
        ("Asisten Laboratorium", "Magang"),
        ("Summer Interns - Research", ""),
    ],
)
def test_positive_cases(title, employment_type):
    assert is_internship(title, employment_type)


@pytest.mark.parametrize(
    "title, employment_type",
    [
        ("Lead Internal Auditor - IT - Payment", "Full-time"),
        ("International Sales Manager", "Full-time"),
        ("Senior Product Manager", "Full-time"),
        ("Internship Program Manager", "Full-time"),
        ("Intern Coordinator", ""),
        ("Koordinator Magang", "Kontrak"),
        ("Staf Administrasi", "Tetap"),
        ("Internet Infrastructure Engineer", ""),
        ("Business Development Executive", "Full-time"),
        ("Pengajar Internasional", ""),
    ],
)
def test_negative_cases(title, employment_type):
    assert not is_internship(title, employment_type)


def test_internships_only_filters_postings():
    def p(title, et=""):
        return RawPosting(
            source_id="s",
            external_id=title,
            title=title,
            org_name="O",
            url="https://x/1",
            employment_type=et,
        )

    kept = internships_only(
        [p("Marketing Intern"), p("Engineering Manager"), p("Ops", "Internship")]
    )
    assert [x.title for x in kept] == ["Marketing Intern", "Ops"]
