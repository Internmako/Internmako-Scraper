"""Normalisasi teks bebas ke nilai baku kontrak. Tabel: `config/normalization.json`."""

from internmako_scraper.normalize.fields import (
    normalize_mode,
    normalize_pay,
    normalize_region,
    normalize_study_programs,
    normalize_track,
)
from internmako_scraper.normalize.table import (
    NormalizationTable,
    NormalizationTableError,
    clean_text,
    default_table,
    load_table,
)

__all__ = [
    "NormalizationTable",
    "NormalizationTableError",
    "clean_text",
    "default_table",
    "load_table",
    "normalize_mode",
    "normalize_pay",
    "normalize_region",
    "normalize_study_programs",
    "normalize_track",
]
