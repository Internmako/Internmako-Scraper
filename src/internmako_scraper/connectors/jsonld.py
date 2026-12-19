"""Adaptor `JobPosting` schema.org (JSON-LD) dari halaman karier publik.

Hanya membaca `<script type="application/ld+json">` yang memang disediakan situs untuk
mesin pencari. JSON rusak dilewati tanpa crash.
"""

from __future__ import annotations

import json
import re
from html.parser import HTMLParser

from internmako_scraper.connectors.base import RawPosting, html_to_text, summarize
from internmako_scraper.ingestion.http import PoliteClient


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


# --- Pemetaan JobPosting -> RawPosting -> lowongan draft (lewat ingestion.mapping) ---

DATE_PREFIX = re.compile(r"^\d{4}-\d{2}-\d{2}")


def _text(value) -> str:
    """Nilai schema.org yang bisa string, objek ber-`name`, atau array -> teks."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, dict):
        return _text(value.get("name") or value.get("@value") or "")
    if isinstance(value, list):
        return ", ".join(t for t in (_text(v) for v in value) if t)
    return ""


def _date(value) -> str | None:
    text = _text(value)
    m = DATE_PREFIX.match(text)
    return m.group(0) if m else None


def _location(jp: dict) -> str:
    places = jp.get("jobLocation") or []
    places = places if isinstance(places, list) else [places]
    out = []
    for place in places:
        addr = place.get("address") if isinstance(place, dict) else None
        if isinstance(addr, dict):
            parts = [
                _text(addr.get(k)) for k in ("addressLocality", "addressRegion", "addressCountry")
            ]
            text = ", ".join(p for p in parts if p)
        else:
            text = _text(addr) or _text(place)
        if text and text not in out:
            out.append(text)
    if not out:
        req = _text(jp.get("applicantLocationRequirements"))
        if req:
            out.append(req)
    return " / ".join(out)


def _first_address(jp: dict) -> dict:
    places = jp.get("jobLocation") or []
    places = places if isinstance(places, list) else [places]
    for place in places:
        addr = place.get("address") if isinstance(place, dict) else None
        if isinstance(addr, dict):
            return addr
    return {}


def _description(jp: dict) -> str:
    """Deskripsi + field terstruktur schema.org (tugas, kualifikasi, keahlian), teks polos."""
    parts = [html_to_text(_text(jp.get("description")))]
    for key, label in (
        ("responsibilities", "Responsibilities"),
        ("qualifications", "Qualifications"),
        ("skills", "Skills"),
        ("experienceRequirements", "Requirements"),
    ):
        text = html_to_text(_text(jp.get(key)))
        if text:
            parts.append(f"{label}:\n{text}")
    return "\n".join(p for p in parts if p)


def _workplace(jp: dict) -> str:
    kinds = _text(jp.get("jobLocationType")).upper()
    return "remote" if "TELECOMMUTE" in kinds else ""


def _salary(jp: dict) -> str:
    salary = jp.get("baseSalary")
    if not isinstance(salary, dict):
        return _text(salary)
    value = salary.get("value")
    currency = _text(salary.get("currency"))
    if isinstance(value, dict):
        lo, hi = value.get("minValue"), value.get("maxValue")
        amount = value.get("value")
        unit = _text(value.get("unitText"))
        nums = f"{lo}-{hi}" if lo is not None and hi is not None else _text(amount or lo or hi)
        return " ".join(x for x in (currency, nums, unit) if x)
    return " ".join(x for x in (currency, _text(value)) if x)


def job_posting_to_raw(jp: dict, source: dict, page_url: str) -> RawPosting | None:
    """`JobPosting` -> `RawPosting`. None kalau judul tidak ada."""
    title = _text(jp.get("title"))
    if not title:
        return None
    url = _text(jp.get("url")) or page_url
    ident = jp.get("identifier")
    ext = _text(ident.get("value") if isinstance(ident, dict) else ident) or url
    org = _text(jp.get("hiringOrganization")) or source.get("name", "")
    departments = tuple(
        x for x in (_text(jp.get("industry")), _text(jp.get("occupationalCategory"))) if x
    )
    addr = _first_address(jp)
    description = _description(jp)
    country = addr.get("addressCountry")
    if isinstance(country, dict):
        country = country.get("name")
    return RawPosting(
        source_id=source["id"],
        external_id=ext,
        title=title,
        org_name=org,
        url=page_url,
        apply_url=url,
        location_text=_location(jp),
        city=_text(addr.get("addressLocality")),
        country=_text(country),
        workplace_text=_workplace(jp),
        employment_type=_text(jp.get("employmentType")),
        departments=departments,
        summary=summarize(html_to_text(_text(jp.get("description")))),
        description=description,
        posted_at=_date(jp.get("datePosted")),
        deadline=_date(jp.get("validThrough")),
        pay_text=_salary(jp),
    )


def job_postings_to_raw(jps: list[dict], source: dict, page_url: str) -> list[RawPosting]:
    return [r for r in (job_posting_to_raw(jp, source, page_url) for jp in jps) if r]


# --- Pengambilan halaman yang patuh aturan ---

LOGIN_FORM_ACTION = re.compile(r"(login|log-in|signin|sign-in|sign_in|masuk|auth|sso)", re.I)
CAPTCHA_MARKERS = (
    "g-recaptcha",
    "grecaptcha",
    "h-captcha",
    "hcaptcha.com",
    "cf-turnstile",
    "challenges.cloudflare.com",
    "/cdn-cgi/challenge-platform",
    "cf_chl_",
    "captcha",
)


class PageSkipped(PermissionError):
    """Halaman tidak boleh/tidak bisa diambil otomatis (login, CAPTCHA, 401/403)."""


class _FormInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.password_input = False
        self.login_form = False

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "input" and a.get("type", "").lower() == "password":
            self.password_input = True
        if tag == "form" and LOGIN_FORM_ACTION.search(a.get("action", "") + " " + a.get("id", "")):
            self.login_form = True


def login_or_captcha(html: str) -> str | None:
    """Alasan kalau halaman berisi formulir login atau CAPTCHA/anti-bot, selain itu None."""
    lowered = (html or "").lower()
    for marker in CAPTCHA_MARKERS:
        if marker in lowered:
            return f"CAPTCHA/anti-bot ({marker})"
    inspector = _FormInspector()
    inspector.feed(html or "")
    inspector.close()
    if inspector.password_input:
        return "formulir login (input password)"
    if inspector.login_form:
        return "formulir login"
    return None


def fetch_page(client: PoliteClient, url: str) -> str:
    """HTML halaman karier. `RobotsDisallowed` kalau robots.txt melarang; `PageSkipped`
    kalau 401/403 atau halaman berisi login/CAPTCHA."""
    resp = client.get(url)
    if resp.status_code in (401, 403):
        raise PageSkipped(f"HTTP {resp.status_code}: butuh login atau ditolak ({url})")
    resp.raise_for_status()
    reason = login_or_captcha(resp.text)
    if reason:
        raise PageSkipped(f"{reason} di {url}")
    return resp.text


def fetch(client: PoliteClient, source: dict) -> list[RawPosting]:
    """Ambil `JobPosting` dari `baseUrl` sumber `html_scraper`."""
    url = source["baseUrl"]
    return job_postings_to_raw(extract_job_postings(fetch_page(client, url)), source, url)
