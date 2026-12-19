"""Tag keahlian dari taksonomi `contracts/reference/skills.json` (A3a.2).

Nama dan alias dicocokkan sebagai kata utuh, tanpa peka huruf besar/kecil, ke judul dan
bagian deskripsi tentang pekerjaan (tugas, kualifikasi, peran). Bagian tentang perusahaan,
benefit, dan pernyataan hukum dilewati supaya keahlian perusahaan tidak ikut tertag.

Istilah pendek (≤ 3 karakter, mis. `ts`, `ml`, `qa`, `mc`) gampang salah baca, jadi:
- harus berdiri sendiri (tidak menempel huruf, angka, `&`, `'`, atau `.` lalu huruf), dan
- harus ditulis sebagai singkatan (huruf besar, atau persis seperti nama di taksonomi:
  `Git`, `R`, `C++`), dan
- untuk singkatan yang punya arti lain (`R`, `TS`, `JS`, `EO`, `MC`, `LAS`, `KIA`, ...), teks
  yang sama harus memuat kata konteks (mis. `MC` hanya kalau ada "acara"/"event").
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from internmako_scraper.normalize.table import REPO_ROOT

DEFAULT_SKILLS_PATH = REPO_ROOT / "contracts" / "reference" / "skills.json"
SHORT_MAX = 3
MAX_SKILLS = 30

# Bentuk penulisan lain yang tetap jelas untuk istilah pendek (selain HURUF BESAR).
SHORT_EXTRA_FORMS = {"iot": ("IoT",), "git": ("git",)}

# Istilah pendek yang punya arti lain: wajib ada salah satu kata konteks di teks yang sama.
SHORT_CONTEXT = {
    "r": ("python", "sql", "statistic", "statistik", "rstudio", "data", "programming"),
    "ts": ("typescript", "javascript", "react", "node", "frontend", "front-end", "angular"),
    "js": ("javascript", "typescript", "react", "node", "frontend", "front-end", "html", "vue"),
    "py": ("python",),
    "ml": ("machine learning", "model", "data", "ai", "deep learning", "python"),
    "eo": ("event", "acara"),
    "mc": ("acara", "event", "host", "ceremony", "pembawa"),
    "las": ("welding", "pengelasan", "bengkel", "fabrikasi", "fabrication"),
    "kia": ("kesehatan", "ibu", "anak", "maternal", "bidan", "puskesmas", "posyandu"),
    "mch": ("health", "kesehatan", "maternal", "child"),
    "doe": ("experiment", "eksperimen", "percobaan", "statistic", "statistik"),
    "eq": ("emotional", "emosional"),
    "ppi": ("infeksi", "infection", "rumah sakit", "hospital", "perawat", "nurse"),
    "sdm": ("sumber daya manusia", "hr", "human", "karyawan", "rekrut"),
}

# Pemisah: tidak boleh ada huruf/angka/&/' menempel, atau titik yang diikuti huruf ("R.Studio").
_BEFORE = r"(?<![A-Za-z0-9&'+#])"
_AFTER = r"(?![A-Za-z0-9&'+#])(?!\.[A-Za-z0-9])"

HEADING_MAX_CHARS = 60
# Judul bagian yang tidak tentang pekerjaan itu sendiri.
SKIP_HEADING = re.compile(
    r"^(?:about (?!the role|the job|this role|the position|the opportunity|you\b|the team)"
    r"|who we are|our (?:company|mission|story|culture|values)|life at"
    r"|benefits?|perks|what we offer|why (?:join|work)|compensation|salary|pay range"
    r"|equal (?:employment|opportunity)|eeo|diversity|accommodation|privacy"
    r"|tentang (?:kami|perusahaan)|fasilitas|keuntungan|gaji)",
    re.I,
)
HEADING_HINT = re.compile(
    r"^(?:qualifications?|requirements?|responsibilit|what you|who you|you (?:have|bring|will)"
    r"|your role|the role|about the role|about the team|about you|in this role|duties|skills"
    r"|minimum|preferred|nice to have|bonus|kualifikasi|persyaratan|syarat|tanggung jawab"
    r"|deskripsi|tugas|keahlian|kriteria|job description)",
    re.I,
)


@dataclass(frozen=True)
class SkillTerm:
    skill_id: str
    pattern: re.Pattern[str]
    context: tuple[str, ...] = ()

    def matches(self, text: str, lowered: str) -> bool:
        if not self.pattern.search(text):
            return False
        return not self.context or any(_has_word(lowered, w) for w in self.context)


def _has_word(lowered: str, word: str) -> bool:
    return re.search(rf"(?<![a-z0-9]){re.escape(word)}(?![a-z0-9])", lowered) is not None


def _term(skill_id: str, term: str, is_name: bool) -> SkillTerm | None:
    term = term.strip()
    if not term:
        return None
    if len(term) > SHORT_MAX:
        words = r"\s+".join(re.escape(w) for w in term.split())
        return SkillTerm(skill_id, re.compile(_BEFORE + words + _AFTER, re.I))
    key = term.lower()
    forms = {term.upper(), *SHORT_EXTRA_FORMS.get(key, ())}
    if is_name:
        forms.add(term)
    alternatives = "|".join(re.escape(f) for f in sorted(forms, key=len, reverse=True))
    pattern = re.compile(_BEFORE + f"(?:{alternatives})" + _AFTER)
    return SkillTerm(skill_id, pattern, SHORT_CONTEXT.get(key, ()))


@lru_cache(maxsize=4)
def load_skill_terms(path: Path = DEFAULT_SKILLS_PATH) -> tuple[SkillTerm, ...]:
    skills = json.loads(Path(path).read_text(encoding="utf-8"))
    terms = []
    for skill in skills:
        candidates = [(skill["name"], True)] + [(a, False) for a in skill.get("aliases", [])]
        for text, is_name in candidates:
            term = _term(skill["id"], text, is_name)
            if term:
                terms.append(term)
    return tuple(terms)


def _is_heading(line: str) -> bool:
    stripped = line.strip(" *#:-")
    if not stripped or len(stripped) > HEADING_MAX_CHARS or stripped.endswith("."):
        return False
    return line.rstrip().endswith(":") or bool(
        HEADING_HINT.match(stripped) or SKIP_HEADING.match(stripped)
    )


def job_sections(description: str) -> str:
    """Deskripsi tanpa bagian tentang perusahaan, benefit, dan pernyataan hukum."""
    keep: list[str] = []
    skipping = False
    for line in (description or "").splitlines():
        if _is_heading(line):
            skipping = bool(SKIP_HEADING.match(line.strip(" *#:-")))
            continue
        if not skipping:
            keep.append(line)
    return "\n".join(keep)


def tag_skills(*texts: str | None, terms: tuple[SkillTerm, ...] | None = None) -> list[str]:
    """Id keahlian yang disebut di teks, urut seperti di taksonomi, maks 30."""
    text = "\n".join(t for t in texts if t)
    if not text:
        return []
    lowered = text.lower()
    found: list[str] = []
    for term in terms or load_skill_terms():
        if term.skill_id not in found and term.matches(text, lowered):
            found.append(term.skill_id)
    return found[:MAX_SKILLS]


def skills_for_posting(title: str, description: str) -> list[str]:
    return tag_skills(title, job_sections(description))
