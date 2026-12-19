"""Konektor papan publik Greenhouse (Job Board API, tanpa autentikasi).

Endpoint: https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true
Dokumentasi: https://developers.greenhouse.io/job-board.html
"""

from __future__ import annotations

from urllib.parse import urlsplit

from internmako_scraper.connectors.base import RawPosting, html_to_text, summarize
from internmako_scraper.ingestion.http import PoliteClient

API_URL = "https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true"
BOARD_HOSTS = {"boards.greenhouse.io", "job-boards.greenhouse.io", "boards-api.greenhouse.io"}


def board_token(base_url: str) -> str:
    """`https://boards.greenhouse.io/xendit` -> `xendit`."""
    parts = urlsplit(base_url)
    if (parts.hostname or "").lower() not in BOARD_HOSTS:
        raise ValueError(f"bukan URL papan Greenhouse: {base_url}")
    segments = [s for s in parts.path.split("/") if s]
    if segments[:2] == ["v1", "boards"]:
        segments = segments[2:]
    if not segments:
        raise ValueError(f"token papan tidak ditemukan di {base_url}")
    return segments[0]


def api_url(source: dict) -> str:
    return API_URL.format(token=board_token(source["baseUrl"]))


def _org_name(source: dict) -> str:
    return source["name"].replace("(Greenhouse)", "").strip()


def parse_jobs(data: dict, source: dict) -> list[RawPosting]:
    postings = []
    for job in data.get("jobs", []):
        if not job.get("title") or not job.get("absolute_url"):
            continue
        location = (job.get("location") or {}).get("name") or ""
        posted = job.get("first_published") or job.get("updated_at")
        description = html_to_text(job.get("content"))
        postings.append(
            RawPosting(
                source_id=source["id"],
                external_id=str(job.get("id")),
                title=job["title"].strip(),
                org_name=(job.get("company_name") or _org_name(source)).strip(),
                url=job["absolute_url"],
                apply_url=job["absolute_url"],
                location_text=location,
                extra_locations=tuple(
                    o.get("location") or o.get("name")
                    for o in job.get("offices") or []
                    if o.get("location") or o.get("name")
                ),
                workplace_text=location,
                departments=tuple(d["name"] for d in job.get("departments", []) if d.get("name")),
                summary=summarize(description),
                description=description,
                posted_at=posted[:10] if posted else None,
            )
        )
    return postings


def fetch(client: PoliteClient, source: dict) -> list[RawPosting]:
    """Ambil semua lowongan papan (lewat klien sopan: robots.txt + jeda 5 detik)."""
    return parse_jobs(client.get_json(api_url(source)), source)
