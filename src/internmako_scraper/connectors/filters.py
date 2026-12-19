"""Saring hanya posisi magang/intern/trainee dari hasil konektor.

Dicek pada judul dan jenis kerja (`employment_type`), per kata utuh setelah teks dirapikan,
jadi "Internal Auditor" atau "International Sales" tidak ikut. Peran yang MENGURUS
program magang (mis. "Internship Program Manager") dikecualikan.
"""

from __future__ import annotations

from internmako_scraper.connectors.base import RawPosting
from internmako_scraper.normalize import clean_text

INTERN_KEYWORDS = (
    "intern",
    "interns",
    "internship",
    "internships",
    "magang",
    "pemagangan",
    "trainee",
    "management trainee",
    "praktik kerja",
    "praktek kerja",
    "kerja praktik",
    "kerja praktek",
    "pkl",
    "co op",
    "werkstudent",
)
INTERN_EMPLOYMENT_TYPES = (
    "intern",
    "internship",
    "magang",
    "trainee",
    "apprentice",
    "apprenticeship",
)
EXCLUDE = (
    "internship program manager",
    "internship manager",
    "intern manager",
    "intern coordinator",
    "internship coordinator",
    "koordinator magang",
    "manager of interns",
    "trainee supervisor",
)


def _has(cleaned: str, phrases: tuple[str, ...]) -> bool:
    padded = f" {cleaned} "
    return any(f" {p} " in padded for p in phrases)


def is_internship(title: str | None, employment_type: str | None = None) -> bool:
    t = clean_text(title)
    if _has(t, EXCLUDE):
        return False
    return _has(t, INTERN_KEYWORDS) or _has(clean_text(employment_type), INTERN_EMPLOYMENT_TYPES)


def internships_only(postings: list[RawPosting]) -> list[RawPosting]:
    return [p for p in postings if is_internship(p.title, p.employment_type)]
