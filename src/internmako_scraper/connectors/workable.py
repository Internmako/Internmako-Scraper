"""Konektor papan publik Workable (widget API akun, tanpa autentikasi).

Endpoint: https://apply.workable.com/api/v1/widget/accounts/{akun}
robots.txt `apply.workable.com` (cek 2026-12-19): `User-agent: *` · `Disallow:` (kosong).
"""

from __future__ import annotations

from urllib.parse import urlsplit

from internmako_scraper.connectors.base import RawPosting
from internmako_scraper.ingestion.http import PoliteClient

API_URL = "https://apply.workable.com/api/v1/widget/accounts/{account}"
BOARD_HOSTS = {"apply.workable.com"}


def account_name(base_url: str) -> str:
    """`https://apply.workable.com/ajaib/` -> `ajaib`."""
    parts = urlsplit(base_url)
    if (parts.hostname or "").lower() not in BOARD_HOSTS:
        raise ValueError(f"bukan URL papan Workable: {base_url}")
    segments = [s for s in parts.path.split("/") if s]
    if segments[:4] == ["api", "v1", "widget", "accounts"]:
        segments = segments[4:]
    if not segments or segments[0] == "j":
        raise ValueError(f"nama akun tidak ditemukan di {base_url}")
    return segments[0]


def api_url(source: dict) -> str:
    return API_URL.format(account=account_name(source["baseUrl"]))


def _org_name(data: dict, source: dict) -> str:
    return (data.get("name") or source["name"].replace("(Workable)", "")).strip()


def _location(job: dict) -> str:
    places = []
    for loc in job.get("locations") or [{"city": job.get("city"), "country": job.get("country")}]:
        text = ", ".join(x for x in (loc.get("city"), loc.get("country")) if x)
        if text and text not in places:
            places.append(text)
    return " / ".join(places)


def _first_place(job: dict) -> dict:
    places = job.get("locations") or [{"city": job.get("city"), "country": job.get("country")}]
    return places[0] or {}


def parse_jobs(data: dict, source: dict) -> list[RawPosting]:
    if not isinstance(data, dict):
        return []
    org = _org_name(data, source)
    postings = []
    for job in data.get("jobs", []):
        url = job.get("url") or job.get("shortlink")
        if not job.get("title") or not url:
            continue
        posted = job.get("published_on") or job.get("created_at")
        place = _first_place(job)
        postings.append(
            RawPosting(
                source_id=source["id"],
                external_id=str(job.get("shortcode") or url.rstrip("/").rsplit("/", 1)[-1]),
                title=job["title"].strip(),
                org_name=org,
                url=url,
                apply_url=job.get("application_url") or url,
                location_text=_location(job),
                city=(place.get("city") or "").strip(),
                country=(place.get("country") or place.get("countryCode") or "").strip(),
                workplace_text="remote" if job.get("telecommuting") else "",
                employment_type=job.get("employment_type") or "",
                departments=tuple(x for x in (job.get("department"), job.get("function")) if x),
                posted_at=posted[:10] if posted else None,
            )
        )
    return postings


def fetch(client: PoliteClient, source: dict) -> list[RawPosting]:
    """Ambil semua lowongan akun (lewat klien sopan: robots.txt + jeda 5 detik)."""
    return parse_jobs(client.get_json(api_url(source)), source)
