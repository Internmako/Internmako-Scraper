"""Baca status HTTP + isi halaman lowongan -> `open` / `uncertain` / `closed`.

- 404/410: halaman hilang -> `closed`.
- 2xx: `closed` kalau teks halaman memuat frasa tutup (`config/closed-phrases.json`),
  selain itu `open`.
- 401/403 (butuh login / ditolak), 429, 5xx, 3xx tanpa tujuan, status lain, atau gagal
  terhubung (status None) -> `uncertain`: belum bisa dipastikan, cek ulang nanti.

Ini hasil SATU pemeriksaan. Status `closed` final baru diberikan setelah dua pemeriksaan
beruntun (lihat `linkcheck.state`).
"""

from __future__ import annotations

from dataclasses import dataclass
from html.parser import HTMLParser

from internmako_scraper.linkcheck.phrases import clean_text, default_phrases

OPEN, UNCERTAIN, CLOSED = "open", "uncertain", "closed"
GONE_STATUSES = frozenset({404, 410})


class _VisibleText(HTMLParser):
    SKIP = {"script", "style", "noscript", "template"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self._skip += 1
        if tag == "meta":
            a = dict(attrs)
            if a.get("name") in ("description", "og:description") or a.get("property") in (
                "og:description",
                "og:title",
            ):
                self.parts.append(" " + (a.get("content") or "") + " ")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self._skip:
            self._skip -= 1
        self.parts.append(" ")

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def page_text(body: str | None) -> str:
    """Teks yang terlihat dari HTML (tanpa script/style), sudah dirapikan."""
    if not body:
        return ""
    parser = _VisibleText()
    parser.feed(body)
    parser.close()
    return clean_text(" ".join(parser.parts))


def find_closed_phrase(text: str, phrases: dict[str, tuple[str, ...]] | None = None) -> str | None:
    """Frasa tutup pertama yang muncul (kata utuh) di teks yang sudah dirapikan."""
    padded = f" {text} "
    for group in (phrases or default_phrases()).values():
        for phrase in group:
            if f" {phrase} " in padded:
                return phrase
    return None


@dataclass(frozen=True)
class CheckResult:
    verdict: str  # open / uncertain / closed
    reason: str


def classify_page(status_code: int | None, body: str | None = None) -> CheckResult:
    """Satu pemeriksaan tautan lowongan."""
    if status_code is None:
        return CheckResult(UNCERTAIN, "gagal terhubung")
    if status_code in GONE_STATUSES:
        return CheckResult(CLOSED, f"HTTP {status_code}")
    if 200 <= status_code < 300:
        phrase = find_closed_phrase(page_text(body))
        if phrase:
            return CheckResult(CLOSED, f"frasa tutup: '{phrase}'")
        return CheckResult(OPEN, f"HTTP {status_code}")
    return CheckResult(UNCERTAIN, f"HTTP {status_code}")
