"""Saring hanya posisi magang/intern/trainee dari hasil konektor.

Dicek pada judul dan jenis kerja (`employment_type`), per kata utuh setelah teks dirapikan,
jadi "Internal Auditor" atau "International Sales" tidak ikut.

Kata intern/magang/trainee harus menjadi PERAN, bukan objek yang dikelola. Judul staf yang
mengurus program magang dikecualikan, walaupun jenis kerjanya ditulis "Intern":
- Inggris (kata benda staf sesudahnya): "Intern Program Manager", "Internship Coordinator",
  "Intern Recruiter";
- bentuk jamak + kata staf: "University Recruiter, Internships", "Manager of Interns";
- Indonesia (kata benda staf sebelumnya): "Koordinator Magang", "Pembimbing Program Magang".
"Product Manager Intern" tetap magang (kata staf ada SEBELUM "intern" dalam judul Inggris).
"""

from __future__ import annotations

import re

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
_ROLE = r"(?:intern|interns|internship|internships|trainee|trainees)"
_STAFF_EN = (
    r"(?:manager|managers|coordinator|coordinators|director|directors|recruiter|recruiters"
    r"|recruiting|supervisor|supervisors|mentor|mentors|head)"
)
_STAFF_ID = (
    r"(?:koordinator|pengelola|manajer|supervisor|pembimbing|mentor|pic|penanggung jawab|kepala)"
)
STAFF_PATTERNS = (
    # "intern program manager", "internship coordinator", "intern recruiter"
    re.compile(rf"\b{_ROLE} (?:program |programs )?{_STAFF_EN}\b"),
    re.compile(rf"\b{_ROLE} (?:program|programs) (?:lead|specialist|partner|owner|officer)\b"),
    # "manager of interns", "recruiter internships" (jamak = yang dikelola)
    re.compile(rf"\b{_STAFF_EN}\b.*\b(?:interns|internships|trainees)\b"),
    re.compile(rf"\b(?:interns|internships|trainees)\b.*\b{_STAFF_EN}\b"),
    # "koordinator magang", "pembimbing program magang"
    re.compile(rf"\b{_STAFF_ID} (?:program |peserta )?(?:magang|pemagangan|trainee)\b"),
)


def is_staff_role(title: str | None) -> bool:
    """True kalau intern/magang/trainee di judul adalah objek yang dikelola, bukan peran."""
    t = clean_text(title)
    return any(p.search(t) for p in STAFF_PATTERNS)


def _has(cleaned: str, phrases: tuple[str, ...]) -> bool:
    padded = f" {cleaned} "
    return any(f" {p} " in padded for p in phrases)


def is_internship(title: str | None, employment_type: str | None = None) -> bool:
    if is_staff_role(title):
        return False
    t = clean_text(title)
    return _has(t, INTERN_KEYWORDS) or _has(clean_text(employment_type), INTERN_EMPLOYMENT_TYPES)


def internships_only(postings: list[RawPosting]) -> list[RawPosting]:
    return [p for p in postings if is_internship(p.title, p.employment_type)]
