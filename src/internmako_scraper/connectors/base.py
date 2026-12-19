"""Bentuk bersama hasil konektor, sebelum dipetakan ke lowongan draft."""

from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser

SUMMARY_MAX_CHARS = 500


@dataclass(frozen=True)
class RawPosting:
    """Satu lowongan apa adanya dari sumber (teks bebas, belum dinormalisasi)."""

    source_id: str
    external_id: str
    title: str
    org_name: str
    url: str
    apply_url: str | None = None
    location_text: str = ""
    # Petunjuk lokasi tambahan dari sumber (mis. kantor di Greenhouse), dipakai kalau
    # `location_text` tidak dikenali.
    extra_locations: tuple[str, ...] = field(default_factory=tuple)
    # Kota/negara dari field terstruktur sumber (Workable `locations`, Lever `country`,
    # JSON-LD `address`); kosong kalau sumber tidak menyediakannya.
    city: str = ""
    country: str = ""
    workplace_text: str = ""
    employment_type: str = ""
    departments: tuple[str, ...] = field(default_factory=tuple)
    summary: str = ""
    # Deskripsi lengkap (teks polos) untuk filter dan tag keahlian; tidak ditulis ke lowongan.
    description: str = ""
    posted_at: str | None = None  # YYYY-MM-DD
    deadline: str | None = None  # YYYY-MM-DD
    pay_text: str = ""


class _TextExtractor(HTMLParser):
    BLOCK = {"p", "br", "li", "div", "h1", "h2", "h3", "h4", "tr", "ul", "ol"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def html_to_text(markup: str | None) -> str:
    """HTML (boleh ter-escape, seperti di Greenhouse) -> teks polos dengan spasi rapi."""
    if not markup:
        return ""
    raw = html.unescape(markup) if "&lt;" in markup else markup
    parser = _TextExtractor()
    parser.feed(raw)
    text = "".join(parser.parts)
    lines = (re.sub(r"\s+", " ", line).strip() for line in text.splitlines())
    return "\n".join(line for line in lines if line)


def summarize(text: str, max_chars: int = SUMMARY_MAX_CHARS) -> str:
    """Ringkasan pendek (bukan salinan penuh deskripsi), dipotong di batas kata."""
    flat = re.sub(r"\s+", " ", text or "").strip()
    if len(flat) <= max_chars:
        return flat
    cut = flat[:max_chars].rsplit(" ", 1)[0]
    return cut.rstrip(" ,.;:") + " …"
