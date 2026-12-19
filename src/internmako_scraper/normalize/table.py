"""Pemuat tabel normalisasi (`config/normalization.json`).

Tabel dicek terhadap enum kontrak (`contracts/vacancy.schema.json`): setiap nilai hasil
(kunci aturan, urutan, dan default) wajib ada di enum field-nya. Nilai di luar enum ditolak
dengan `NormalizationTableError`, supaya keluaran normalisasi selalu lolos validator.

Bentuk satu field:

    "mode": {
      "order": ["hybrid", "remote", "onsite"],      # urutan pengecekan (yang pertama cocok menang)
      "rules": {"remote": {"keywords": ["wfh"], "exclude": [], "regex": []}},
      "default": "onsite"                            # dipakai kalau tidak ada aturan yang cocok
    }

`default` boleh `null`: artinya "tidak dikenal" (mis. lokasi asing yang tidak ada di tabel),
dan fungsi normalisasi mengembalikan None supaya pemanggil yang memutuskan.

`keywords` dan `exclude` dicocokkan per kata utuh setelah teks dirapikan (huruf kecil,
tanpa aksen, tanda baca jadi spasi). `regex` berisi objek `{"regex": "..."}` yang harus
kompatibel dengan JavaScript, dicocokkan ke teks huruf kecil; dengan `"caseSensitive": true`
dicocokkan ke teks asli (mis. kode wilayah huruf besar "Toronto, ON, CA").
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_TABLE_PATH = REPO_ROOT / "config" / "normalization.json"
DEFAULT_SCHEMA_PATH = REPO_ROOT / "contracts" / "vacancy.schema.json"
DEFAULT_PROGRAMS_PATH = REPO_ROOT / "contracts" / "reference" / "study-programs.json"

# Field tabel -> field enum di kontrak lowongan.
FIELDS = ("region", "mode", "track", "pay")


class NormalizationTableError(ValueError):
    """Tabel normalisasi rusak atau memakai nilai di luar enum kontrak."""


def contract_enums(schema_path: Path = DEFAULT_SCHEMA_PATH) -> dict[str, frozenset[str]]:
    """Ambil enum `region`, `mode`, `track`, `pay`, dan `org.type` dari kontrak."""
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    props = schema["properties"]
    enums = {f: frozenset(props[f]["enum"]) for f in FIELDS}
    enums["org.type"] = frozenset(props["org"]["properties"]["type"]["enum"])
    return enums


def known_program_ids(path: Path = DEFAULT_PROGRAMS_PATH) -> frozenset[str]:
    """Id prodi yang sah, dari `contracts/reference/study-programs.json`."""
    return frozenset(p["id"] for p in json.loads(path.read_text(encoding="utf-8")))


def clean_text(text: str | None) -> str:
    """Huruf kecil, tanpa aksen, selain huruf/angka jadi spasi, spasi dirapatkan."""
    if not text:
        return ""
    t = unicodedata.normalize("NFKD", text)
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return t.strip()


def contains_phrase(cleaned: str, phrase: str) -> bool:
    """True kalau `phrase` (sudah dirapikan) muncul sebagai kata utuh di `cleaned`."""
    return bool(phrase) and f" {phrase} " in f" {cleaned} "


@dataclass(frozen=True)
class Rule:
    keywords: tuple[str, ...]
    exclude: tuple[str, ...]
    regex: tuple[re.Pattern[str], ...]
    regex_case: tuple[re.Pattern[str], ...] = ()

    def matches(self, cleaned: str, lowered: str, original: str = "") -> bool:
        if any(contains_phrase(cleaned, x) for x in self.exclude):
            return False
        if any(contains_phrase(cleaned, k) for k in self.keywords):
            return True
        if any(p.search(lowered) for p in self.regex):
            return True
        return any(p.search(original) for p in self.regex_case)


@dataclass(frozen=True)
class FieldTable:
    name: str
    order: tuple[str, ...]
    rules: dict[str, Rule]
    default: str | None

    def classify(self, text: str | None) -> str | None:
        """Nilai aturan pertama (menurut `order`) yang cocok, atau None."""
        cleaned = clean_text(text)
        lowered = (text or "").lower()
        if not cleaned and not lowered:
            return None
        for value in self.order:
            rule = self.rules.get(value)
            if rule and rule.matches(cleaned, lowered, text or ""):
                return value
        return None

    def normalize(self, text: str | None) -> str | None:
        return self.classify(text) or self.default


@dataclass(frozen=True)
class ProgramRule:
    keywords: tuple[str, ...]
    programs: tuple[str, ...]
    # Kata yang membatalkan aturan kalau muncul di teks yang sama (mis. "HR Technology"
    # di judul engineer bukan lowongan SDM).
    exclude: tuple[str, ...] = ()

    def matches(self, cleaned: str) -> bool:
        return any(contains_phrase(cleaned, k) for k in self.keywords) and not any(
            contains_phrase(cleaned, x) for x in self.exclude
        )


@dataclass(frozen=True)
class NormalizationTable:
    version: int
    fields: dict[str, FieldTable]
    track_by_org_type: dict[str, str]
    program_rules: tuple[ProgramRule, ...] = ()

    def study_programs(self, *texts: str | None) -> list[str]:
        """Id prodi dari semua aturan yang kata kuncinya muncul di salah satu teks."""
        cleaned = [clean_text(t) for t in texts if t]
        out: list[str] = []
        for rule in self.program_rules:
            if any(rule.matches(c) for c in cleaned):
                out.extend(p for p in rule.programs if p not in out)
        return out

    def __getitem__(self, name: str) -> FieldTable:
        return self.fields[name]


def _str_list(value, where: str) -> tuple[str, ...]:
    if value is None:
        return ()
    if not isinstance(value, list) or not all(isinstance(v, str) and v.strip() for v in value):
        raise NormalizationTableError(f"{where}: harus array string tidak kosong")
    return tuple(clean_text(v) for v in value)


def _regex_list(value, where: str, case_sensitive: bool = False) -> tuple[re.Pattern[str], ...]:
    """Pola dengan `caseSensitive` sama dengan argumen; yang lain dilewati."""
    if value is None:
        return ()
    if not isinstance(value, list):
        raise NormalizationTableError(f"{where}: harus array objek {{'regex': ...}}")
    out = []
    for i, item in enumerate(value):
        pat = item.get("regex") if isinstance(item, dict) else None
        if not isinstance(pat, str):
            raise NormalizationTableError(f"{where}[{i}]: harus objek {{'regex': '...'}}")
        if bool(item.get("caseSensitive")) != case_sensitive:
            continue
        try:
            out.append(re.compile(pat))
        except re.error as e:
            raise NormalizationTableError(f"{where}[{i}]: regex tidak valid ({e})") from e
    return tuple(out)


def _check_enum(value, allowed: frozenset[str], where: str) -> str:
    if value not in allowed:
        raise NormalizationTableError(
            f"{where}: '{value}' bukan nilai kontrak (boleh: {sorted(allowed)})"
        )
    return value


def _parse_field(name: str, raw, allowed: frozenset[str]) -> FieldTable:
    if not isinstance(raw, dict):
        raise NormalizationTableError(f"{name}: harus objek")
    if "default" not in raw:
        raise NormalizationTableError(f"{name}.default: wajib ada (boleh null)")
    default = raw["default"]
    if default is not None:
        _check_enum(default, allowed, f"{name}.default")
    rules_raw = raw.get("rules", {})
    if not isinstance(rules_raw, dict):
        raise NormalizationTableError(f"{name}.rules: harus objek")
    rules: dict[str, Rule] = {}
    for value, rule in rules_raw.items():
        _check_enum(value, allowed, f"{name}.rules")
        if not isinstance(rule, dict):
            raise NormalizationTableError(f"{name}.rules.{value}: harus objek")
        rules[value] = Rule(
            keywords=_str_list(rule.get("keywords"), f"{name}.rules.{value}.keywords"),
            exclude=_str_list(rule.get("exclude"), f"{name}.rules.{value}.exclude"),
            regex=_regex_list(rule.get("regex"), f"{name}.rules.{value}.regex"),
            regex_case=_regex_list(rule.get("regex"), f"{name}.rules.{value}.regex", True),
        )
    order = raw.get("order", list(rules))
    if not isinstance(order, list):
        raise NormalizationTableError(f"{name}.order: harus array")
    for value in order:
        _check_enum(value, allowed, f"{name}.order")
    if set(order) != set(rules):
        raise NormalizationTableError(f"{name}.order: harus memuat persis kunci {sorted(rules)}")
    return FieldTable(name=name, order=tuple(order), rules=rules, default=default)


def _parse_programs(raw, program_ids: frozenset[str]) -> tuple[ProgramRule, ...]:
    if raw is None:
        return ()
    rules_raw = raw.get("rules") if isinstance(raw, dict) else None
    if not isinstance(rules_raw, list):
        raise NormalizationTableError("studyPrograms.rules: harus array")
    rules = []
    for i, rule in enumerate(rules_raw):
        where = f"studyPrograms.rules[{i}]"
        if not isinstance(rule, dict):
            raise NormalizationTableError(f"{where}: harus objek")
        keywords = _str_list(rule.get("keywords"), f"{where}.keywords")
        programs = rule.get("programs")
        if not keywords or not isinstance(programs, list) or not programs:
            raise NormalizationTableError(f"{where}: keywords dan programs wajib diisi")
        for prog in programs:
            if prog not in program_ids:
                raise NormalizationTableError(
                    f"{where}: prodi '{prog}' tidak ada di study-programs.json"
                )
        exclude = _str_list(rule.get("exclude", []), f"{where}.exclude")
        rules.append(ProgramRule(keywords=keywords, programs=tuple(programs), exclude=exclude))
    return tuple(rules)


def parse_table(
    data, enums: dict[str, frozenset[str]], program_ids: frozenset[str] | None = None
) -> NormalizationTable:
    """Ubah JSON tabel jadi `NormalizationTable`, menolak nilai di luar enum kontrak
    dan id prodi yang tidak ada di `contracts/reference/study-programs.json`."""
    if not isinstance(data, dict):
        raise NormalizationTableError("tabel normalisasi harus objek")
    version = data.get("version")
    if not isinstance(version, int) or isinstance(version, bool):
        raise NormalizationTableError("version: harus bilangan bulat")
    fields = {}
    for name in FIELDS:
        if name not in data:
            raise NormalizationTableError(f"field '{name}' wajib ada")
        fields[name] = _parse_field(name, data[name], enums[name])
    by_org = data["track"].get("orgTypes", {})
    if not isinstance(by_org, dict):
        raise NormalizationTableError("track.orgTypes: harus objek")
    for org_type, track in by_org.items():
        _check_enum(org_type, enums["org.type"], "track.orgTypes (kunci)")
        _check_enum(track, enums["track"], f"track.orgTypes.{org_type}")
    programs = _parse_programs(
        data.get("studyPrograms"), program_ids if program_ids is not None else known_program_ids()
    )
    return NormalizationTable(
        version=version,
        fields=fields,
        track_by_org_type=dict(by_org),
        program_rules=programs,
    )


def load_table(
    path: Path = DEFAULT_TABLE_PATH, schema_path: Path = DEFAULT_SCHEMA_PATH
) -> NormalizationTable:
    """Muat dan validasi tabel normalisasi dari file."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise NormalizationTableError(f"{path}: bukan JSON valid ({e.msg})") from e
    return parse_table(data, contract_enums(schema_path))


@lru_cache(maxsize=1)
def default_table() -> NormalizationTable:
    """Tabel dari `config/normalization.json`, dimuat sekali."""
    return load_table()
