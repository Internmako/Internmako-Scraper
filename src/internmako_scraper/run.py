"""Jalankan konektor untuk sumber `rss_api` dan `html_scraper` di `sources/sources.json`.

    python -m internmako_scraper.run --dry-run
    python -m internmako_scraper.run --dry-run --source greenhouse-xendit --out out/xendit.json

Hanya posisi magang/intern/trainee di Indonesia, atau remote yang terbuka untuk pelamar
Indonesia, yang disimpan (`connectors.filters.filter_postings`). Jumlah yang dibuang per alasan
dicetak dan ditulis ke `<keluaran>-dropped.json`.
Hanya mode `--dry-run` yang tersedia: hasil ditulis ke file JSON lokal (default
`out/dry-run-YYYY-MM-DD.json`), tidak pernah ke database. Semua lowongan berstatus `draft`.
Setiap request lewat `PoliteClient` (robots.txt, jeda >= 5 detik per domain, User-Agent resmi).
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

import requests

from internmako_scraper import is_blocked_host
from internmako_scraper.connectors import connector_for
from internmako_scraper.connectors.base import RawPosting
from internmako_scraper.connectors.filters import REASON_NOT_INTERNSHIP, filter_postings
from internmako_scraper.connectors.jsonld import PageSkipped
from internmako_scraper.ingestion.http import BlockedHostError, PoliteClient, TooManyFailures
from internmako_scraper.ingestion.mapping import map_postings
from internmako_scraper.ingestion.robots import RobotsDisallowed
from internmako_scraper.normalize.table import REPO_ROOT

log = logging.getLogger("internmako_scraper.run")
DEFAULT_SOURCES = REPO_ROOT / "sources" / "sources.json"
DEFAULT_OUT_DIR = Path("out")


def eligible(source: dict) -> bool:
    host = urlsplit(source.get("baseUrl", "")).hostname or ""
    return (
        source.get("sourceType") in ("rss_api", "html_scraper")
        and source.get("robotsAllowed") is True
        and not is_blocked_host(host)
        and connector_for(source) is not None
    )


def collect(sources: list[dict], client: PoliteClient) -> tuple[list[RawPosting], list[str]]:
    """Ambil posting dari semua sumber; error per sumber dicatat, bukan menghentikan semua."""
    postings: list[RawPosting] = []
    errors: list[str] = []
    for source in sources:
        fetch = connector_for(source)
        try:
            got = fetch(client, source)
        except TooManyFailures as e:
            errors.append(f"{source['id']}: {e}")
            log.error("berhenti: %s", e)
            break
        except (
            RobotsDisallowed,
            BlockedHostError,
            PageSkipped,
            requests.RequestException,
            ValueError,
        ) as e:
            errors.append(f"{source['id']}: {type(e).__name__}: {e}")
            log.warning("lewati %s: %s", source["id"], e)
            continue
        log.info("%s: %d lowongan", source["id"], len(got))
        postings.extend(got)
    return postings, errors


def main(argv: list[str] | None = None, client: PoliteClient | None = None) -> int:
    parser = argparse.ArgumentParser(description="Jalankan konektor lowongan (dry-run).")
    parser.add_argument("--dry-run", action="store_true", help="tulis hasil ke file JSON lokal")
    parser.add_argument("--sources", type=Path, default=DEFAULT_SOURCES)
    parser.add_argument("--source", action="append", help="id sumber (boleh diulang)")
    parser.add_argument("--out", type=Path, help="file keluaran JSON")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    if not args.dry_run:
        print("Hanya --dry-run yang didukung: scraper ini tidak menulis ke database.")
        return 2

    all_sources = json.loads(args.sources.read_text(encoding="utf-8"))
    chosen = [s for s in all_sources if eligible(s)]
    if args.source:
        unknown = set(args.source) - {s["id"] for s in chosen}
        if unknown:
            print(f"Sumber tidak ada / tidak bisa diambil otomatis: {sorted(unknown)}")
            return 2
        chosen = [s for s in chosen if s["id"] in args.source]

    today = date.today().isoformat()
    postings, errors = collect(chosen, client or PoliteClient())
    kept, dropped = filter_postings(postings)
    vacancies, held = map_postings(kept, {s["id"]: s for s in chosen}, today)
    counts = Counter(reason for _, reason in dropped)

    out = args.out or DEFAULT_OUT_DIR / f"dry-run-{today}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(vacancies, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    held_path = out.with_name(f"{out.stem}-unresolved.json")
    if held:
        held_path.write_text(
            json.dumps(held, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"{len(held)} posting ditahan (lokasi tidak dikenal) -> {held_path}")
    dropped_path = out.with_name(f"{out.stem}-dropped.json")
    report = {
        "counts": dict(sorted(counts.items())),
        # Daftar per posting hanya untuk magang (yang bukan magang terlalu banyak).
        "postings": [
            {
                "sourceId": p.source_id,
                "title": p.title,
                "location": p.location_text,
                "url": p.url,
                "reason": reason,
            }
            for p, reason in dropped
            if reason != REASON_NOT_INTERNSHIP
        ],
    }
    dropped_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", "utf-8")
    print("dibuang: " + (", ".join(f"{k}={v}" for k, v in sorted(counts.items())) or "0"))
    print(
        f"{len(vacancies)} lowongan magang draft (dari {len(postings)} posting, "
        f"{len(chosen)} sumber) -> {out}"
    )
    for e in errors:
        print(f"  error: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
