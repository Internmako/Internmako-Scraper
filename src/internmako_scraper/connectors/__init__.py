"""Konektor sumber lowongan. `connector_for(source)` memilih konektor dari `baseUrl`."""

from __future__ import annotations

from collections.abc import Callable
from types import ModuleType
from urllib.parse import urlsplit

from internmako_scraper.connectors import (
    ashby,
    greenhouse,
    jsonld,
    lever,
    smartrecruiters,
    workable,
)

# host baseUrl -> modul konektor (punya fetch(client, source) -> list[RawPosting])
CONNECTORS: dict[str, ModuleType] = {
    **{h: greenhouse for h in greenhouse.BOARD_HOSTS},
    **{h: lever for h in lever.API_HOSTS},
    **{h: ashby for h in ashby.BOARD_HOSTS},
    **{h: workable for h in workable.BOARD_HOSTS},
    **{h: smartrecruiters for h in smartrecruiters.BOARD_HOSTS},
}


def connector_for(source: dict) -> Callable | None:
    """Fungsi `fetch` untuk sumber ini, atau None kalau belum ada konektornya.

    Sumber `html_scraper` dibaca lewat adaptor JobPosting JSON-LD (`connectors.jsonld`).
    """
    if source.get("sourceType") == "html_scraper":
        return jsonld.fetch
    host = (urlsplit(source.get("baseUrl", "")).hostname or "").lower()
    module = CONNECTORS.get(host)
    return module.fetch if module else None
