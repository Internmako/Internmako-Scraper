"""Konektor papan publik Lever (Postings API, tanpa autentikasi).

Endpoint: https://api.lever.co/v0/postings/{site}?mode=json (EU: api.eu.lever.co)
Dokumentasi: https://github.com/lever/postings-api
"""

from __future__ import annotations

from datetime import UTC, datetime
from urllib.parse import urlsplit

from internmako_scraper.connectors.base import RawPosting, html_to_text, summarize
from internmako_scraper.ingestion.http import PoliteClient

API_HOSTS = {"jobs.lever.co": "api.lever.co", "jobs.eu.lever.co": "api.eu.lever.co"}


def board_site(base_url: str) -> tuple[str, str]:
    """`https://jobs.lever.co/ninjavan` -> (`api.lever.co`, `ninjavan`)."""
    parts = urlsplit(base_url)
    host = (parts.hostname or "").lower()
    if host not in API_HOSTS:
        raise ValueError(f"bukan URL papan Lever: {base_url}")
    segments = [s for s in parts.path.split("/") if s]
    if not segments:
        raise ValueError(f"nama papan tidak ditemukan di {base_url}")
    return API_HOSTS[host], segments[0]


def api_url(source: dict) -> str:
    api_host, site = board_site(source["baseUrl"])
    return f"https://{api_host}/v0/postings/{site}?mode=json"


def _org_name(source: dict) -> str:
    return source["name"].replace("(Lever)", "").strip()


def _date_from_ms(value) -> str | None:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return None
    return datetime.fromtimestamp(value / 1000, tz=UTC).strftime("%Y-%m-%d")


def _pay_text(salary: dict | None) -> str:
    if not salary:
        return ""
    lo, hi, cur = salary.get("min"), salary.get("max"), salary.get("currency") or ""
    interval = salary.get("interval") or ""
    if lo is None and hi is None:
        return ""
    return f"{cur} {lo}-{hi} {interval}".strip()


def _description(p: dict) -> str:
    """Deskripsi + daftar (mis. "Requirements", "What you'll do") + penutup, teks polos."""
    parts = [p.get("descriptionPlain") or html_to_text(p.get("description"))]
    for item in p.get("lists") or []:
        if isinstance(item, dict):
            parts.append(f"{item.get('text') or ''}:\n{html_to_text(item.get('content'))}")
    parts.append(p.get("additionalPlain") or html_to_text(p.get("additional")))
    return "\n".join(x.strip() for x in parts if x and x.strip())


def parse_postings(data: list, source: dict) -> list[RawPosting]:
    postings = []
    for p in data if isinstance(data, list) else []:
        if not p.get("text") or not p.get("hostedUrl"):
            continue
        cats = p.get("categories") or {}
        workplace = p.get("workplaceType") or ""
        if workplace == "unspecified":
            workplace = ""
        location = cats.get("location") or ", ".join(cats.get("allLocations") or [])
        departments = tuple(x for x in (cats.get("department"), cats.get("team")) if x)
        postings.append(
            RawPosting(
                source_id=source["id"],
                external_id=str(p.get("id")),
                title=p["text"].strip(),
                org_name=_org_name(source),
                url=p["hostedUrl"],
                apply_url=p.get("applyUrl") or p["hostedUrl"],
                location_text=location,
                country=p.get("country") or "",
                workplace_text=workplace,
                employment_type=cats.get("commitment") or "",
                departments=departments,
                summary=summarize(p.get("descriptionPlain") or ""),
                description=_description(p),
                posted_at=_date_from_ms(p.get("createdAt")),
                pay_text=_pay_text(p.get("salaryRange")),
            )
        )
    return postings


def fetch(client: PoliteClient, source: dict) -> list[RawPosting]:
    """Ambil semua lowongan papan (lewat klien sopan: robots.txt + jeda 5 detik)."""
    return parse_postings(client.get_json(api_url(source)), source)
