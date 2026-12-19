"""Akurasi normalisasi pada contoh berlabel (target PRD A2: >= 95% per field)."""

import json
from collections import defaultdict
from pathlib import Path

from internmako_scraper.normalize import (
    normalize_mode,
    normalize_pay,
    normalize_region,
    normalize_track,
)

LABELED = Path(__file__).parent / "fixtures" / "normalization-labeled.json"


def predict(case):
    inp = case["input"]
    if case["field"] == "track":
        return normalize_track(inp["title"], inp.get("orgType"), inp.get("orgName"))
    fn = {"region": normalize_region, "mode": normalize_mode, "pay": normalize_pay}
    return fn[case["field"]](inp)


def test_has_at_least_100_labeled_cases():
    cases = json.loads(LABELED.read_text(encoding="utf-8"))
    assert len(cases) >= 100
    assert {c["field"] for c in cases} == {"region", "mode", "track", "pay"}


def test_accuracy_per_field_at_least_95_percent():
    cases = json.loads(LABELED.read_text(encoding="utf-8"))
    total, misses = defaultdict(int), defaultdict(list)
    for c in cases:
        total[c["field"]] += 1
        got = predict(c)
        if got != c["expected"]:
            misses[c["field"]].append((c["input"], c["expected"], got))
    for field, n in total.items():
        acc = 1 - len(misses[field]) / n
        assert acc >= 0.95, f"{field}: {acc:.0%} salah: {misses[field]}"
