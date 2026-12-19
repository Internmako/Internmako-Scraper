"""Validasi file hasil (curated/, sources/, config/) terhadap kontrak aplikasi.

Jalankan lokal:  python scripts/validate_outputs.py
File yang belum ada dilewati; file yang ada wajib lolos semua cek.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "contracts"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:\d{2})?)?$")
DATE_FIELDS = ("openedAt", "deadline", "lastVerifiedAt")
APP_COMPUTED = ("fingerprint", "searchTokens", "createdAt", "updatedAt")
SOURCE_TYPES = {"manual_curated", "rss_api", "html_scraper", "partner_submission"}
TRACKS = {"corporate", "research", "government"}
REGIONS = {"makassar", "indonesia_other", "international"}
BLOCKED_HOSTS = ("linkedin.com", "lnkd.in", "instagram.com", "jobstreet.co.id", "jobstreet.com")
PY_ONLY_REGEX = [r"\(\?P<", r"\(\?P=", r"\\A", r"\\Z", r"\(\?>", r"[*+?}]\+", r"\(\?#"]


def load(path: Path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def known_skill_ids() -> set[str]:
    ids = {s["id"] for s in load(CONTRACTS / "reference" / "skills-v1.json")}
    latest = CONTRACTS / "reference" / "skills.json"
    if latest.exists():
        ids |= {s["id"] for s in load(latest)}
    return ids


def vacancy_schema_for_files() -> dict:
    """Skema lowongan, tapi tanggal boleh 'YYYY-MM-DD' dan field hitungan aplikasi tidak wajib."""
    schema = load(CONTRACTS / "vacancy.schema.json")
    schema["required"] = [r for r in schema.get("required", []) if r not in APP_COMPUTED]
    return schema


def blocked(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return any(host == h or host.endswith("." + h) for h in BLOCKED_HOSTS)


def check_vacancies(errors: list[str]) -> int:
    schema = vacancy_schema_for_files()
    validator = Draft202012Validator(schema)
    skills = known_skill_ids()
    programs = {p["id"] for p in load(CONTRACTS / "reference" / "study-programs.json")}
    seen: dict[str, str] = {}
    count = 0
    for path in sorted((ROOT / "curated").glob("*.json")):
        rel = path.relative_to(ROOT).as_posix()
        try:
            items = load(path)
        except json.JSONDecodeError as e:
            errors.append(f"{rel}: bukan JSON valid ({e.msg})")
            continue
        if not isinstance(items, list):
            errors.append(f"{rel}: harus array lowongan")
            continue
        for i, v in enumerate(items):
            where = f"{rel}[{i}]"
            if not isinstance(v, dict):
                errors.append(f"{where}: harus objek")
                continue
            count += 1
            vid = v.get("id", f"#{i}")
            where = f"{rel} '{vid}'"
            # Tanggal dicek terpisah (boleh YYYY-MM-DD), lalu diubah ke ISO untuk skema.
            doc = dict(v)
            for f in DATE_FIELDS:
                val = doc.get(f)
                if val is not None:
                    if not isinstance(val, str) or not DATE_RE.match(val):
                        errors.append(f"{where}: {f} harus YYYY-MM-DD atau null")
                    doc[f] = None
            for e in validator.iter_errors(doc):
                errors.append(f"{where}: {'/'.join(map(str, e.path)) or '(root)'}: {e.message}")
            if vid in seen:
                errors.append(f"{where}: id dobel (sudah ada di {seen[vid]})")
            seen[vid] = rel
            if v.get("status") != "draft":
                errors.append(f"{where}: status harus 'draft' (penerbitan dilakukan kurator)")
            for s in v.get("skills", []):
                if s not in skills:
                    errors.append(f"{where}: skill '{s}' tidak ada di taksonomi")
            for p in v.get("studyProgramIds", []):
                if p not in programs:
                    errors.append(f"{where}: prodi '{p}' tidak ada di study-programs.json")
            if not v.get("openToAllMajors") and not v.get("studyProgramIds"):
                errors.append(f"{where}: isi studyProgramIds atau set openToAllMajors: true")
            for f in ("applicationUrl", "sourceUrl"):
                if isinstance(v.get(f), str) and blocked(v[f]):
                    errors.append(f"{where}: {f} dari domain terlarang ({v[f]})")
            for f in APP_COMPUTED:
                if f in v:
                    errors.append(f"{where}: jangan isi '{f}', dihitung aplikasi")
    return count


def check_sources(errors: list[str]) -> int:
    path = ROOT / "sources" / "sources.json"
    if not path.exists():
        return 0
    items = load(path)
    if not isinstance(items, list):
        errors.append("sources/sources.json: harus array")
        return 0
    ids: set[str] = set()
    for i, s in enumerate(items):
        where = f"sources.json[{i}]"
        for key in ("id", "name", "baseUrl", "sourceType", "robotsAllowed"):
            if key not in s:
                errors.append(f"{where}: field '{key}' wajib ada")
        if s.get("sourceType") not in SOURCE_TYPES:
            errors.append(f"{where}: sourceType harus salah satu {sorted(SOURCE_TYPES)}")
        if not isinstance(s.get("robotsAllowed"), bool):
            errors.append(f"{where}: robotsAllowed harus true/false")
        if isinstance(s.get("baseUrl"), str) and blocked(s["baseUrl"]):
            errors.append(f"{where}: domain terlarang ({s['baseUrl']})")
        if s.get("sourceType") == "html_scraper" and s.get("robotsAllowed") is False:
            errors.append(
                f"{where}: robots.txt melarang, tidak boleh html_scraper (pakai manual_curated)"
            )
        interval = s.get("crawlIntervalHours")
        if interval is not None and (
            isinstance(interval, bool) or not isinstance(interval, (int, float)) or interval <= 0
        ):
            errors.append(f"{where}: crawlIntervalHours harus angka > 0")
        for key, allowed in (("tracks", TRACKS), ("regions", REGIONS)):
            vals = s.get(key)
            if vals is None:
                continue
            if not isinstance(vals, list) or any(v not in allowed for v in vals):
                errors.append(f"{where}: {key} harus array berisi {sorted(allowed)}")
        if s.get("id") in ids:
            errors.append(f"{where}: id dobel '{s.get('id')}'")
        ids.add(s.get("id"))
    return len(items)


def check_config(errors: list[str]) -> None:
    for path in sorted((ROOT / "config").glob("*.json")):
        rel = path.relative_to(ROOT).as_posix()
        try:
            data = load(path)
        except json.JSONDecodeError as e:
            errors.append(f"{rel}: bukan JSON valid ({e.msg})")
            continue
        for pat in _patterns(data):
            try:
                re.compile(pat)
            except re.error as e:
                errors.append(f"{rel}: regex tidak valid '{pat}' ({e})")
                continue
            for bad in PY_ONLY_REGEX:
                if re.search(bad, pat):
                    errors.append(f"{rel}: regex '{pat}' memakai fitur khusus Python")


def _patterns(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ("pattern", "regex") and isinstance(v, str):
                yield v
            else:
                yield from _patterns(v)
    elif isinstance(node, list):
        for v in node:
            yield from _patterns(v)


def main() -> int:
    errors: list[str] = []
    n_vac = check_vacancies(errors)
    n_src = check_sources(errors)
    check_config(errors)
    if errors:
        print(f"Validasi GAGAL ({len(errors)} masalah):")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"Validasi lulus. Lowongan: {n_vac}, sumber: {n_src}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
