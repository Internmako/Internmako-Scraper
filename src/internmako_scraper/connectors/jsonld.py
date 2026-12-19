"""Adaptor `JobPosting` schema.org (JSON-LD) dari halaman karier publik.

Hanya membaca `<script type="application/ld+json">` yang memang disediakan situs untuk
mesin pencari. JSON rusak dilewati tanpa crash.
"""

from __future__ import annotations

import json
from html.parser import HTMLParser


class _LdJsonScripts(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.blocks: list[str] = []
        self._buf: list[str] | None = None

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            kind = (dict(attrs).get("type") or "").split(";")[0].strip().lower()
            if kind == "application/ld+json":
                self._buf = []

    def handle_endtag(self, tag):
        if tag == "script" and self._buf is not None:
            self.blocks.append("".join(self._buf))
            self._buf = None

    def handle_data(self, data):
        if self._buf is not None:
            self._buf.append(data)


def ld_json_blocks(html: str) -> list[str]:
    """Isi mentah semua blok `<script type="application/ld+json">`."""
    parser = _LdJsonScripts()
    parser.feed(html or "")
    parser.close()
    return parser.blocks


def _load(block: str):
    text = block.strip()
    for prefix, suffix in (("<!--", "-->"), ("<![CDATA[", "]]>")):
        if text.startswith(prefix) and text.endswith(suffix):
            text = text[len(prefix) : -len(suffix)].strip()
    try:
        return json.loads(text)
    except (json.JSONDecodeError, ValueError):
        return None


def _is_job_posting(node: dict) -> bool:
    types = node.get("@type")
    types = types if isinstance(types, list) else [types]
    return any(isinstance(t, str) and t.split("/")[-1] == "JobPosting" for t in types)


def _walk(node, out: list[dict]) -> None:
    if isinstance(node, list):
        for item in node:
            _walk(item, out)
    elif isinstance(node, dict):
        if _is_job_posting(node):
            out.append(node)
        elif "@graph" in node:
            _walk(node["@graph"], out)


def extract_job_postings(html: str) -> list[dict]:
    """Semua objek `JobPosting` di halaman: objek tunggal, array, atau di dalam `@graph`."""
    found: list[dict] = []
    for block in ld_json_blocks(html):
        data = _load(block)
        if data is not None:
            _walk(data, found)
    return found
