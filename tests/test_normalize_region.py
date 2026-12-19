import pytest

from internmako_scraper.normalize import normalize_region


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Kota Makassar, Sulawesi Selatan", "makassar"),
        ("MKS", "makassar"),
        ("Gowa", "makassar"),
        ("Jakarta Selatan", "indonesia_other"),
        ("Sulawesi Selatan", "indonesia_other"),
        ("Singapore", "international"),
        ("Tokyo, Japan", "international"),
        ("Jakarta / Singapore", "indonesia_other"),
        ("Remote - Indonesia", "indonesia_other"),
        ("San Francisco, CA", "international"),
        ("Port Moresby, Papua New Guinea", "international"),
        ("Bucharest", "international"),
        ("Belgrade, Serbia", "international"),
        ("Detroit, MI", "international"),
        ("Toronto, ON, CA", "international"),
        ("Dublin, IE", "international"),
        ("Hybrid - New York, NY", "international"),
        ("Bandung, ID", "indonesia_other"),
        ("Kabupaten Lima Puluh Kota, Sumatera Barat", "indonesia_other"),
        ("Remote", None),
        ("In-Office", None),
        ("Kantor pusat", None),
        ("", None),
        (None, None),
    ],
)
def test_normalize_region(text, expected):
    assert normalize_region(text) == expected
