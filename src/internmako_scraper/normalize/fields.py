"""Fungsi normalisasi per field. Semua aturan ada di `config/normalization.json`."""

from __future__ import annotations

from internmako_scraper.normalize.table import NormalizationTable, default_table


def normalize_region(text: str | None, table: NormalizationTable | None = None) -> str:
    """Teks lokasi bebas -> `makassar` / `indonesia_other` / `international`.

    Urutan: Makassar raya dulu, lalu kota/provinsi Indonesia, lalu negara/kota luar negeri.
    "Jakarta atau Singapura" jadi `indonesia_other`. Tanpa petunjuk -> default tabel.
    """
    return (table or default_table())["region"].normalize(text)
