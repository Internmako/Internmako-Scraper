"""Akurasi normalisasi per field pada contoh berlabel.

Jalankan:  python -m internmako_scraper.normalize.accuracy [path-contoh.json]
Set held-out (posting nyata, tidak dipakai saat menulis aturan):
           python -m internmako_scraper.normalize.accuracy tests/fixtures/normalization-heldout.json
Field `internship` mengukur filter magang (`connectors.filters`), label `yes`/`no`.
Keluar dengan kode 1 kalau ada field di bawah ambang (default 95%).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from internmako_scraper.normalize.fields import (
    normalize_mode,
    normalize_pay,
    normalize_region,
    normalize_track,
)
from internmako_scraper.normalize.table import REPO_ROOT

DEFAULT_LABELED_PATH = REPO_ROOT / "tests" / "fixtures" / "normalization-labeled.json"
HELDOUT_PATH = REPO_ROOT / "tests" / "fixtures" / "normalization-heldout.json"
THRESHOLD = 0.95
# Label untuk "tidak dikenal" (fungsi normalisasi mengembalikan None).
UNKNOWN = "unknown"


def predict(case: dict) -> str:
    """Keluaran normalisasi untuk satu contoh `{field, input, expected}`; None -> "unknown"."""
    inp = case["input"]
    if case["field"] == "internship":
        from internmako_scraper.connectors.filters import is_internship

        return "yes" if is_internship(inp["title"], inp.get("employmentType")) else "no"
    if case["field"] == "track":
        return normalize_track(inp["title"], inp.get("orgType"), inp.get("orgName"))
    fn = {"region": normalize_region, "mode": normalize_mode, "pay": normalize_pay}
    return fn[case["field"]](inp) or UNKNOWN


@dataclass
class FieldResult:
    total: int = 0
    misses: list[tuple[object, str, str]] = field(default_factory=list)

    @property
    def accuracy(self) -> float:
        return 1 - len(self.misses) / self.total if self.total else 0.0


def evaluate(cases: list[dict]) -> dict[str, FieldResult]:
    results: dict[str, FieldResult] = defaultdict(FieldResult)
    for c in cases:
        r = results[c["field"]]
        r.total += 1
        got = predict(c)
        if got != c["expected"]:
            r.misses.append((c["input"], c["expected"], got))
    return dict(results)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("path", nargs="?", type=Path, default=DEFAULT_LABELED_PATH)
    parser.add_argument("--threshold", type=float, default=THRESHOLD)
    args = parser.parse_args(argv)
    cases = json.loads(args.path.read_text(encoding="utf-8"))
    results = evaluate(cases)
    ok = True
    print(f"Contoh berlabel: {len(cases)}")
    for name in sorted(results):
        r = results[name]
        flag = "OK" if r.accuracy >= args.threshold else "KURANG"
        ok &= r.accuracy >= args.threshold
        print(f"  {name:<7} {r.accuracy:6.1%}  ({r.total - len(r.misses)}/{r.total})  {flag}")
        for inp, expected, got in r.misses:
            print(f"      salah: {inp!r} -> {got} (label: {expected})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
