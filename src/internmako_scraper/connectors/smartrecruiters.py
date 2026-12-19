"""Konektor papan publik SmartRecruiters (Posting API, tanpa autentikasi).

Endpoint: https://api.smartrecruiters.com/v1/companies/{perusahaan}/postings?limit=100&offset=N
Dokumentasi: https://developers.smartrecruiters.com/docs/posting-api

Catatan (cek 2026-12-19): robots.txt `api.smartrecruiters.com` melarang semua bot selain
LinkedInBot (`User-agent: *` · `Disallow: /`), jadi `PoliteClient` menolak request ke API ini.
Konektor siap dipakai kalau robots.txt mengizinkan.
"""

from __future__ import annotations

from urllib.parse import urlsplit

from internmako_scraper.connectors.base import RawPosting
from internmako_scraper.ingestion.http import PoliteClient

API_URL = (
    "https://api.smartrecruiters.com/v1/companies/{company}/postings?limit={limit}&offset={offset}"
)
JOB_URL = "https://jobs.smartrecruiters.com/{company}/{id}"
BOARD_HOSTS = {"jobs.smartrecruiters.com", "careers.smartrecruiters.com"}
PAGE_SIZE = 100
MAX_PAGES = 10
COUNTRIES = {
    "id": "Indonesia",
    "sg": "Singapore",
    "my": "Malaysia",
    "th": "Thailand",
    "vn": "Vietnam",
    "ph": "Philippines",
    "jp": "Japan",
    "au": "Australia",
    "us": "United States",
    "gb": "United Kingdom",
}


def company_id(base_url: str) -> str:
    """`https://jobs.smartrecruiters.com/Proforest` -> `Proforest`."""
    parts = urlsplit(base_url)
    if (parts.hostname or "").lower() not in BOARD_HOSTS:
        raise ValueError(f"bukan URL papan SmartRecruiters: {base_url}")
    segments = [s for s in parts.path.split("/") if s]
    if not segments:
        raise ValueError(f"id perusahaan tidak ditemukan di {base_url}")
    return segments[0]


def api_url(source: dict, offset: int = 0) -> str:
    return API_URL.format(company=company_id(source["baseUrl"]), limit=PAGE_SIZE, offset=offset)


def _location(loc: dict) -> str:
    if loc.get("fullLocation"):
        return loc["fullLocation"]
    country = loc.get("country") or ""
    country = COUNTRIES.get(country.lower(), country.upper())
    return ", ".join(x for x in (loc.get("city"), loc.get("region"), country) if x)


def _workplace(loc: dict) -> str:
    if loc.get("hybrid"):
        return "hybrid"
    if loc.get("remote"):
        return "remote"
    return ""


def _label(job: dict, key: str) -> str:
    return (job.get(key) or {}).get("label") or ""


def parse_postings(data: dict, source: dict) -> list[RawPosting]:
    company = company_id(source["baseUrl"])
    postings = []
    for job in data.get("content", []) if isinstance(data, dict) else []:
        if not job.get("name") or not job.get("id"):
            continue
        url = JOB_URL.format(company=company, id=job["id"])
        loc = job.get("location") or {}
        released = job.get("releasedDate")
        org = (job.get("company") or {}).get("name") or source["name"].replace(
            "(SmartRecruiters)", ""
        )
        postings.append(
            RawPosting(
                source_id=source["id"],
                external_id=str(job["id"]),
                title=job["name"].strip(),
                org_name=org.strip(),
                url=url,
                apply_url=url,
                location_text=_location(loc),
                workplace_text=_workplace(loc),
                employment_type=_label(job, "typeOfEmployment") or _label(job, "experienceLevel"),
                departments=tuple(
                    x for x in (_label(job, "department"), _label(job, "function")) if x
                ),
                posted_at=released[:10] if released else None,
            )
        )
    return postings


def fetch(client: PoliteClient, source: dict) -> list[RawPosting]:
    """Ambil semua halaman posting (lewat klien sopan: robots.txt + jeda 5 detik)."""
    postings: list[RawPosting] = []
    offset = 0
    for _ in range(MAX_PAGES):
        data = client.get_json(api_url(source, offset))
        page = parse_postings(data, source)
        postings.extend(page)
        offset += PAGE_SIZE
        if not data.get("content") or offset >= int(data.get("totalFound") or 0):
            break
    return postings
