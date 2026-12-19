"""Konektor papan publik Ashby (Job Posting API, tanpa autentikasi).

Endpoint: https://api.ashbyhq.com/posting-api/job-board/{papan}?includeCompensation=true
Dokumentasi: https://developers.ashbyhq.com/docs/public-job-posting-api

Catatan (cek 2026-12-19): robots.txt `api.ashbyhq.com` menjawab 401, jadi `PoliteClient`
menolak request ke API ini. Konektor siap dipakai kalau robots.txt mengizinkan.
"""

from __future__ import annotations

from urllib.parse import urlsplit

from internmako_scraper.connectors.base import RawPosting, html_to_text, summarize
from internmako_scraper.ingestion.http import PoliteClient

API_URL = "https://api.ashbyhq.com/posting-api/job-board/{board}?includeCompensation=true"
BOARD_HOSTS = {"jobs.ashbyhq.com"}


def board_name(base_url: str) -> str:
    """`https://jobs.ashbyhq.com/contoh` -> `contoh`."""
    parts = urlsplit(base_url)
    if (parts.hostname or "").lower() not in BOARD_HOSTS:
        raise ValueError(f"bukan URL papan Ashby: {base_url}")
    segments = [s for s in parts.path.split("/") if s]
    if not segments:
        raise ValueError(f"nama papan tidak ditemukan di {base_url}")
    return segments[0]


def api_url(source: dict) -> str:
    return API_URL.format(board=board_name(source["baseUrl"]))


def _org_name(source: dict) -> str:
    return source["name"].replace("(Ashby)", "").strip()


def _location(job: dict) -> str:
    names = [job.get("location") or ""]
    names += [x.get("location") or "" for x in job.get("secondaryLocations") or []]
    addr = ((job.get("address") or {}).get("postalAddress") or {}).get("addressCountry")
    if addr and not any(addr.lower() in n.lower() for n in names):
        names.append(addr)
    return ", ".join(n for n in names if n)


def _workplace(job: dict) -> str:
    wt = (job.get("workplaceType") or "").lower()
    mapping = {"onsite": "onsite", "remote": "remote", "hybrid": "hybrid"}
    if wt in mapping:
        return mapping[wt]
    return "remote" if job.get("isRemote") else ""


def parse_jobs(data: dict, source: dict) -> list[RawPosting]:
    postings = []
    for job in data.get("jobs", []) if isinstance(data, dict) else []:
        if job.get("isListed") is False or not job.get("title") or not job.get("jobUrl"):
            continue
        published = job.get("publishedAt")
        comp = (job.get("compensation") or {}).get("compensationTierSummary") or ""
        departments = tuple(x for x in (job.get("department"), job.get("team")) if x)
        description = job.get("descriptionPlain") or html_to_text(job.get("descriptionHtml"))
        postings.append(
            RawPosting(
                source_id=source["id"],
                external_id=str(job.get("id") or job["jobUrl"].rstrip("/").rsplit("/", 1)[-1]),
                title=job["title"].strip(),
                org_name=_org_name(source),
                url=job["jobUrl"],
                apply_url=job.get("applyUrl") or job["jobUrl"],
                location_text=_location(job),
                workplace_text=_workplace(job),
                employment_type=job.get("employmentType") or "",
                departments=departments,
                summary=summarize(description),
                posted_at=published[:10] if published else None,
                pay_text=comp,
            )
        )
    return postings


def fetch(client: PoliteClient, source: dict) -> list[RawPosting]:
    """Ambil semua lowongan papan (lewat klien sopan: robots.txt + jeda 5 detik)."""
    return parse_jobs(client.get_json(api_url(source)), source)
