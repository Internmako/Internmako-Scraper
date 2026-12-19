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


# --- Cakupan lokasi (A3a.3): hanya Indonesia, atau remote yang terbuka untuk Indonesia ---

REASON_NOT_INTERNSHIP = "bukan_magang"
REASON_ABROAD_ONSITE = "luar_negeri_onsite_hybrid"
REASON_REMOTE_RESTRICTED = "remote_dibatasi_negara_lain"

INDONESIA_REGIONS = frozenset({"makassar", "indonesia_other"})
# Menyebut Indonesia/kawasan yang memuat Indonesia.
REGIONAL_OPEN = re.compile(
    r"\b(?:indonesia|asia tenggara|south[- ]?east asia|apac|asia[- ]pacific|asia pasifik)\b",
    re.I,
)
WORLDWIDE_OPEN = re.compile(
    r"\b(?:worldwide|anywhere in the world|work from anywhere|from anywhere|global(?:ly)? remote"
    r"|remote[- ](?:global|worldwide|anywhere)|di mana saja|dari mana saja)\b",
    re.I,
)
# Wilayah di teks lokasi yang tidak memuat Indonesia.
FOREIGN_AREA = re.compile(
    r"\b(?:emea|amer|americas|north america|latam|latin america|europe|eu|european union"
    r"|middle east|africa)\b",
    re.I,
)
# Kalimat deskripsi yang membatasi pelamar ke negara/wilayah tertentu.
RESTRICTED = re.compile(
    r"(?:must|need to|needs to|required to|should|have to)\s+(?:be\s+)?(?:currently\s+)?"
    r"(?:located|based|residing|reside|living|live)\s+(?:in|within)\b"
    r"|(?:authori[sz]ed|eligible|legally (?:able|allowed|permitted))\s+to\s+work\s+in\b"
    r"|work (?:authori[sz]ation|permit|eligibility)\s+(?:in|for)\b"
    r"|right to work in\b"
    r"|(?:only|exclusively)\s+(?:open|available)\s+to\s+(?:candidates|applicants|residents)"
    r"|(?:candidates|applicants)\s+(?:must|should)\s+(?:be\s+)?(?:based|located)\s+in\b"
    r"|\bresidents?\s+of\s+(?:the\s+)?[A-Z]"
    r"|\b(?:us|u\.s\.|uk|eu|canada|europe|us-based|uk-based)[- ]based\s+(?:candidates|applicants)"
    r"|\b(?:within|in)\s+the\s+(?:us|u\.s\.|united states|uk|united kingdom|eu|european union)\b"
    r"|\b(?:us|uk|eu|usa|canada)[- ]only\b"
    r"|\b(?:time ?zones?|hours)\s+(?:of\s+)?(?:pst|pdt|est|edt|cst|cet|gmt|utc\s?[-−]\s?\d)"
    r"|visa sponsorship (?:is\s+)?(?:not|un)available|(?:not|unable to) (?:offer|provide) "
    r"(?:visa )?sponsorship",
    re.I,
)


def scope_reason(posting: RawPosting) -> str | None:
    """Alasan posting dibuang karena di luar cakupan lokasi, atau None kalau disimpan.

    - Region Indonesia (dari lokasi, judul, atau kantor): disimpan.
    - Luar negeri yang onsite/hybrid: dibuang.
    - Remote: disimpan kalau lokasi/deskripsi lengkap menyebut Indonesia/Asia Tenggara/APAC,
      atau (kalau lokasi tidak menyebut negara/wilayah lain) menyebut worldwide atau tidak
      memuat kalimat pembatas negara. Lokasi yang menyebut negara/wilayah lain ("Remote -
      USA", "Remote, EMEA") hanya disimpan kalau deskripsinya menyebut Indonesia/kawasannya.
    - Lokasi tidak dikenal dan bukan remote: diteruskan; pemetaan menahannya untuk kurator.
    """
    from internmako_scraper.ingestion.mapping import resolve_region
    from internmako_scraper.normalize import normalize_mode

    region = resolve_region(posting)
    if region in INDONESIA_REGIONS:
        return None
    mode = normalize_mode(posting.workplace_text or posting.location_text)
    if mode != "remote":
        return REASON_ABROAD_ONSITE if region == "international" else None
    places = " ".join((posting.location_text, *posting.extra_locations))
    description = posting.description or posting.summary
    if REGIONAL_OPEN.search(places) or REGIONAL_OPEN.search(description):
        return None
    if region == "international" or FOREIGN_AREA.search(places):
        return REASON_REMOTE_RESTRICTED
    if WORLDWIDE_OPEN.search(places) or WORLDWIDE_OPEN.search(description):
        return None
    return REASON_REMOTE_RESTRICTED if RESTRICTED.search(description) else None


def filter_postings(
    postings: list[RawPosting],
) -> tuple[list[RawPosting], list[tuple[RawPosting, str]]]:
    """Magang saja + cakupan lokasi -> (disimpan, [(dibuang, alasan)])."""
    kept: list[RawPosting] = []
    dropped: list[tuple[RawPosting, str]] = []
    for p in postings:
        if not is_internship(p.title, p.employment_type):
            dropped.append((p, REASON_NOT_INTERNSHIP))
            continue
        reason = scope_reason(p)
        if reason:
            dropped.append((p, reason))
        else:
            kept.append(p)
    return kept, dropped
