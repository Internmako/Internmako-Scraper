"""Normalisasi teks bebas ke nilai baku kontrak. Tabel: `config/normalization.json`."""

from internmako_scraper.normalize.fields import normalize_region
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
    "normalize_region",
]
