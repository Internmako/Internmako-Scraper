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
from internmako_scraper.normalize.location import country_name, parse_location
from internmako_scraper.normalize.skills import skills_for_posting

DEFAULT_ORG_TYPE = "corporate"
INDONESIA_REGIONS = frozenset({"makassar", "indonesia_other"})
TITLE_MAX = 140


def slugify(text: str, max_len: int = 80) -> str:
    slug = clean_text(text).replace(" ", "-")[:max_len].strip("-")
    return slug or "x"


def vacancy_id(posting: RawPosting) -> str:
    ext = slugify(posting.external_id, 12)
    return f"{slugify(posting.title, 60)}-{slugify(posting.org_name, 40)}-{ext}"


class UnresolvedLocation(ValueError):
    """Region lowongan tidak bisa ditentukan dari lokasi, judul, maupun kantor di sumber."""


def resolve_region(posting: RawPosting, table: NormalizationTable | None = None) -> str | None:
    """Region dari `location_text`; kalau tidak dikenal, dari judul, lalu kantor di sumber."""
    for text in (posting.location_text, posting.title, *posting.extra_locations):
        region = normalize_region(text, table)
        if region:
            return region
    return None


def resolve_city_country(posting: RawPosting, region: str | None) -> tuple[str, str]:
    """(kota, negara) yang tertulis di sumber; kosong kalau tidak ada, tidak ditebak.

    Field terstruktur menang; sisanya dari teks lokasi, lalu kantor (kota dan negara diambil
    dari teks yang sama supaya tidak tercampur antar-kantor). Negara "Indonesia" diisi kalau
    region-nya sudah terbaca Indonesia dari teks yang sama (mis. "Jakarta" saja).
    """
    city = posting.city.strip()
    country = country_name(posting.country, structured=True)
    if not (city and country):
        for text in (posting.location_text, *posting.extra_locations):
            parsed_city, parsed_country = parse_location(text)
            if parsed_city or parsed_country:
                city = city or parsed_city
                country = country or parsed_country
                break
    if not country and region in INDONESIA_REGIONS:
        country = "Indonesia"
    return city[:80], country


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
    region = resolve_region(posting, t)
    if region is None:
        raise UnresolvedLocation(
            f"lokasi tidak dikenal: {posting.location_text!r} ({posting.title}, {posting.url})"
        )
    city, country = resolve_city_country(posting, region)
    programs = normalize_study_programs(posting.title, *posting.departments, table=t)
    # Judul dicek juga: "Paid Internship", "Magang Berbayar", "uang saku" sering hanya ada di sana.
    pay_hint = " ".join(x for x in (posting.title, posting.pay_text, posting.summary) if x)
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
        "skills": skills_for_posting(posting.title, posting.description),
        "openToAllMajors": not programs,
        "studyProgramIds": programs,
        "locationCity": city,
        "locationCountry": country,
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


def map_postings(
    postings: list[RawPosting], sources: dict[str, dict], verified_on: str
) -> tuple[list[dict], list[dict]]:
    """Petakan banyak posting -> (lowongan draft, posting yang ditahan beserta alasannya).

    Posting ditahan kalau region-nya tidak bisa ditentukan; kurator melengkapinya dari
    halaman resmi. Id dobel (posting sama muncul dua kali) dibuang.
    """
    seen: set[str] = set()
    out: list[dict] = []
    held: list[dict] = []
    for p in postings:
        try:
            v = posting_to_vacancy(p, sources[p.source_id], verified_on)
        except UnresolvedLocation as e:
            held.append(
                {
                    "sourceId": p.source_id,
                    "title": p.title,
                    "location": p.location_text,
                    "url": p.url,
                    "reason": str(e),
                }
            )
            continue
        if v["id"] not in seen:
            seen.add(v["id"])
            out.append(v)
    return out, held


def postings_to_vacancies(
    postings: list[RawPosting], sources: dict[str, dict], verified_on: str
) -> list[dict]:
    """Seperti `map_postings`, hanya lowongan draft (posting yang ditahan dibuang)."""
    return map_postings(postings, sources, verified_on)[0]
