"""Kota dan negara lowongan dari data konektor (A3a.1).

Sumbernya hanya yang tertulis: field terstruktur (kota/negara di Workable, kode negara di
Lever, `addressLocality`/`addressCountry` di JSON-LD) lalu teks lokasi atau kantor. Yang tidak
tertulis dibiarkan kosong. Tabel negara: `config/countries.json`.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from internmako_scraper.normalize.table import REPO_ROOT

DEFAULT_COUNTRIES_PATH = REPO_ROOT / "config" / "countries.json"
CITY_MAX = 80

# Kode dua huruf di teks bebas sering kode negara bagian (CA, IN, DE, CO, IL, LA, ...), jadi
# hanya dipakai dari field negara terstruktur. Pengecualian: singkatan yang tidak ambigu.
FREE_TEXT_SHORT_CODES = frozenset({"uk", "us"})

# Beberapa tempat dalam satu teks: ambil yang pertama.
PLACE_SEPARATORS = re.compile(r"\s*(?:\s/\s|;|•|\||\sor\s|\sand\s|\satau\s|\sdan\s)\s*", re.I)
# "Remote US", "US Remote", "Remote in the US": buang kata cara kerja yang menempel.
WORKPLACE_PREFIX = re.compile(r"^(?:fully\s+)?(?:remote|hybrid)\s+(?:in\s+(?:the\s+)?)?", re.I)
WORKPLACE_SUFFIX = re.compile(r"\s+(?:remote|hybrid|hq)$", re.I)
# Lebih dari ini = daftar banyak kota ("Seattle, San Francisco, New York, ..."), bukan alamat.
MAX_PARTS = 3
PART_SEPARATORS = re.compile(r"\s*(?:,|\s[-–—]\s)\s*")
PARENTHESES = re.compile(r"\([^)]*\)")
# Kata yang menyatakan cara kerja atau ketiadaan lokasi, bukan tempat.
NON_PLACES = frozenset(
    {
        "remote",
        "fully remote",
        "remote first",
        "hybrid",
        "onsite",
        "on-site",
        "on site",
        "in-office",
        "in office",
        "office",
        "distributed",
        "anywhere",
        "worldwide",
        "global",
        "n/a",
        "na",
        "tbd",
        "wfh",
        "wfo",
        "work from home",
        "flexible",
        "multiple locations",
        "various locations",
        "kantor pusat",
        "head office",
        "headquarters",
        "hq",
        # Wilayah, bukan kota atau negara.
        "amer",
        "americas",
        "north america",
        "latam",
        "emea",
        "europe",
        "apac",
        "asia",
        "asia pacific",
        "southeast asia",
        "sea",
    }
)


@lru_cache(maxsize=4)
def load_countries(path: Path = DEFAULT_COUNTRIES_PATH) -> dict[str, str]:
    """Alias (huruf kecil) -> nama negara baku."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    aliases: dict[str, str] = {}
    for name, names in data["countries"].items():
        for alias in (name, *names):
            key = alias.strip().lower()
            if key in aliases and aliases[key] != name:
                raise ValueError(f"alias negara dobel: {alias!r} ({aliases[key]} / {name})")
            aliases[key] = name
    return aliases


def country_name(value, structured: bool = False) -> str:
    """Nama negara baku dari nama/alias/kode, atau "" kalau tidak dikenal.

    `structured=True` untuk field negara dari API (boleh kode dua huruf, mis. Lever `ID`).
    """
    if isinstance(value, dict):
        value = value.get("name") or value.get("@id") or ""
    if not isinstance(value, str):
        return ""
    key = re.sub(r"\s+", " ", value).strip().lower()
    if not key:
        return ""
    if len(key) == 2 and not structured and key not in FREE_TEXT_SHORT_CODES:
        return ""
    return load_countries().get(key, "")


def _is_place(part: str) -> bool:
    return bool(part) and part.lower() not in NON_PLACES


def parse_location(text: str | None) -> tuple[str, str]:
    """Teks lokasi bebas -> (kota, negara); bagian yang tidak tertulis = "".

    "Jakarta, Indonesia" -> ("Jakarta", "Indonesia"); "Remote - Indonesia" -> ("", "Indonesia");
    "San Francisco, CA" -> ("San Francisco", ""); "Hybrid" -> ("", "").
    """
    if not text or not text.strip():
        return "", ""
    first = PLACE_SEPARATORS.split(text.strip())[0]
    first = PARENTHESES.sub(" ", first)
    parts = [p.strip(" .:") for p in PART_SEPARATORS.split(first)]
    parts = [WORKPLACE_SUFFIX.sub("", WORKPLACE_PREFIX.sub("", p)).strip() for p in parts]
    parts = [p for p in parts if _is_place(p)]
    if not parts or len(parts) > MAX_PARTS:
        return "", ""
    if len({country_name(p) for p in parts} - {""}) > 1:
        # Dua negara berbeda dalam satu tempat ("New York, US, Canada"): daftar, bukan alamat.
        return "", ""
    country = country_name(parts[-1])
    if country:
        # "Singapore, Singapore" -> kota Singapore; "Singapore" saja -> negara saja.
        city = parts[0] if len(parts) > 1 else ""
    elif country_name(parts[0]):
        # "Indonesia, Jakarta": negara ditulis lebih dulu.
        country, city = country_name(parts[0]), parts[1]
    else:
        city = parts[0]
    return city[:CITY_MAX].strip(), country
