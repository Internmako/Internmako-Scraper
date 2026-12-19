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
        ("", "indonesia_other"),
        (None, "indonesia_other"),
    ],
)
def test_normalize_region(text, expected):
    assert normalize_region(text) == expected
