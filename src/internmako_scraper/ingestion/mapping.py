"""Pemetaan hasil konektor (`RawPosting`) ke lowongan `draft` sesuai kontrak.

Semua teks bebas dinormalisasi lewat tabel A2 (`config/normalization.json`). Field yang
tidak disebut sumber diisi kosong/`null`/`unknown`, tidak ditebak. Status selalu `draft`.
"""

from __future__ import annotations

from internmako_scraper.connectors.base import RawPosting
from internmako_scraper.normalize import (
    NormalizationTable,
    clean_text,
    default_table,
    normalize_mode,
    normalize_pay,
    normalize_region,
    normalize_study_programs,
    normalize_track,
)

DEFAULT_ORG_TYPE = "corporate"
TITLE_MAX = 140


def slugify(text: str, max_len: int = 80) -> str:
    slug = clean_text(text).replace(" ", "-")[:max_len].strip("-")
    return slug or "x"


def vacancy_id(posting: RawPosting) -> str:
    ext = slugify(posting.external_id, 12)
    return f"{slugify(posting.title, 60)}-{slugify(posting.org_name, 40)}-{ext}"


def posting_to_vacancy(
    posting: RawPosting,
    source: dict,
    verified_on: str,
    table: NormalizationTable | None = None,
) -> dict:
    """Satu `RawPosting` -> satu lowongan draft (dict sesuai `contracts/vacancy.schema.json`).

    `verified_on` (YYYY-MM-DD) = tanggal halaman/API sumber dibaca, jadi `lastVerifiedAt`.
    """
    t = table or default_table()
    org_type = source.get("orgType") or DEFAULT_ORG_TYPE
    title = posting.title[:TITLE_MAX].strip()
    region = normalize_region(posting.location_text, t)
    programs = normalize_study_programs(posting.title, *posting.departments, table=t)
    pay_hint = " ".join(x for x in (posting.pay_text, posting.summary) if x)
    return {
        "id": vacancy_id(posting),
        "title": title,
        "track": normalize_track(posting.title, org_type, posting.org_name, t),
        "roleCategory": None,
        "descriptionMd": posting.summary,
        "responsibilities": [],
        "qualifications": [],
        "org": {
            "id": slugify(posting.org_name, 60),
            "name": posting.org_name[:120],
            "type": org_type,
            "logo": None,
        },
        "skills": [],
        "openToAllMajors": not programs,
        "studyProgramIds": programs,
        "locationCity": posting.location_text[:80],
        "locationCountry": "Indonesia" if region != "international" else "",
        "region": region,
        "mode": normalize_mode(posting.workplace_text or posting.location_text, t),
        "pay": normalize_pay(pay_hint, t),
        "payNote": posting.pay_text[:80] or None,
        "durationWeeks": None,
        "openedAt": posting.posted_at,
        "deadline": posting.deadline,
        "applicationUrl": posting.apply_url or posting.url,
        "sourceUrl": posting.url,
        "status": "draft",
        "lastVerifiedAt": verified_on,
    }


def postings_to_vacancies(
    postings: list[RawPosting], sources: dict[str, dict], verified_on: str
) -> list[dict]:
    """Petakan banyak posting; id dobel (posting sama muncul dua kali) dibuang."""
    seen: set[str] = set()
    out = []
    for p in postings:
        v = posting_to_vacancy(p, sources[p.source_id], verified_on)
        if v["id"] not in seen:
            seen.add(v["id"])
            out.append(v)
    return out
