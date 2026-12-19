"""Pemuat frasa "lowongan sudah ditutup" (`config/closed-phrases.json`)."""

from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PHRASES_PATH = REPO_ROOT / "config" / "closed-phrases.json"
REQUIRED_GROUPS = ("id", "en", "google_forms")


def clean_text(text: str | None) -> str:
    """Huruf kecil, tanpa aksen, selain huruf/angka jadi spasi, spasi dirapatkan."""
    if not text:
        return ""
    t = unicodedata.normalize("NFKD", text)
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def load_phrases(path: Path = DEFAULT_PHRASES_PATH) -> dict[str, tuple[str, ...]]:
    """Frasa per kelompok (`id`, `en`, `google_forms`), sudah dirapikan dengan `clean_text`."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    groups = data.get("phrases")
    if not isinstance(groups, dict):
        raise ValueError(f"{path}: 'phrases' harus objek")
    out = {}
    for name in REQUIRED_GROUPS:
        items = groups.get(name)
        if not isinstance(items, list) or not items:
            raise ValueError(f"{path}: kelompok frasa '{name}' wajib berisi array")
        cleaned = tuple(clean_text(p) for p in items if isinstance(p, str) and clean_text(p))
        if len(cleaned) != len(items):
            raise ValueError(f"{path}: frasa '{name}' harus string tidak kosong")
        out[name] = cleaned
    return out


@lru_cache(maxsize=1)
def default_phrases() -> dict[str, tuple[str, ...]]:
    return load_phrases()
