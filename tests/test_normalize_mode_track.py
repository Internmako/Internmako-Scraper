import pytest

from internmako_scraper.normalize import normalize_mode, normalize_track


@pytest.mark.parametrize(
    "text, expected",
    [
        ("WFH", "remote"),
        ("Remote - US", "remote"),
        ("Hybrid (3 hari kantor)", "hybrid"),
        ("WFO/WFH", "hybrid"),
        ("WFO", "onsite"),
        ("Di kantor Makassar", "onsite"),
        ("Not remote", "onsite"),
        ("Jakarta", "onsite"),
        (None, "onsite"),
    ],
)
def test_normalize_mode(text, expected):
    assert normalize_mode(text) == expected


@pytest.mark.parametrize(
    "title, org_type, org_name, expected",
    [
        ("Asisten Riset di Bank X", "corporate", None, "research"),
        ("Research Assistant", None, None, "research"),
        ("Market Research Intern", "corporate", None, "corporate"),
        ("Magang Administrasi", "government", None, "government"),
        ("Management Trainee", "bumn", None, "government"),
        ("Magang Data", "research_lab", None, "research"),
        ("Magang Statistik", None, "Badan Pusat Statistik", "government"),
        ("Software Engineer Intern", "startup", None, "corporate"),
        ("Software Engineer Intern", None, "Traveloka", "corporate"),
    ],
)
def test_normalize_track(title, org_type, org_name, expected):
    assert normalize_track(title, org_type, org_name) == expected
