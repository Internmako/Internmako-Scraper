import pytest

from internmako_scraper.normalize import normalize_pay


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Uang saku Rp1,5 jt/bulan", "paid"),
        ("Honorarium", "paid"),
        ("Rp 2.000.000", "paid"),
        ("$45/hour", "paid"),
        ("Unpaid", "unpaid"),
        ("Tidak ada uang saku", "unpaid"),
        ("Sukarela", "unpaid"),
        ("Akan dijelaskan saat wawancara", "unknown"),
        ("Graphic Design Intern (Affiliates, Paid Internship)", "paid"),
        ("Human Resources Intern (Paid Internship - January 2027 Intake)", "paid"),
        ("Magang Berbayar Divisi Keuangan", "paid"),
        ("Magang Administrasi (ada uang saku)", "paid"),
        ("Unpaid Internship - Communications", "unpaid"),
        ("Paid Social Intern", "unknown"),
        ("Paid Media Marketing Intern", "unknown"),
        (None, "unknown"),
    ],
)
def test_normalize_pay(text, expected):
    assert normalize_pay(text) == expected
