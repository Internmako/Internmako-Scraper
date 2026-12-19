"""Akurasi normalisasi pada contoh berlabel (target PRD A2: >= 95% per field)."""

import json

from internmako_scraper.normalize.accuracy import DEFAULT_LABELED_PATH, THRESHOLD, evaluate, main


def cases():
    return json.loads(DEFAULT_LABELED_PATH.read_text(encoding="utf-8"))


def test_has_at_least_100_labeled_cases():
    assert len(cases()) >= 100
    assert {c["field"] for c in cases()} == {"region", "mode", "track", "pay"}


def test_accuracy_per_field_at_least_95_percent():
    for name, r in evaluate(cases()).items():
        assert r.accuracy >= THRESHOLD, f"{name}: {r.accuracy:.0%} salah: {r.misses}"


def test_report_prints_every_field(capsys):
    assert main([]) == 0
    out = capsys.readouterr().out
    for name in ("region", "mode", "track", "pay"):
        assert name in out


def test_report_fails_below_threshold(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text(
        json.dumps([{"field": "pay", "input": "Unpaid", "expected": "paid"}]), encoding="utf-8"
    )
    assert main([str(bad)]) == 1
    assert "KURANG" in capsys.readouterr().out


def test_heldout_set_from_real_postings():
    from internmako_scraper.normalize.accuracy import HELDOUT_PATH

    heldout = json.loads(HELDOUT_PATH.read_text(encoding="utf-8"))
    assert len(heldout) >= 60
    old_inputs = {json.dumps(c["input"], sort_keys=True) for c in cases()}
    assert not any(json.dumps(c["input"], sort_keys=True) in old_inputs for c in heldout)
    for name, r in evaluate(heldout).items():
        assert r.accuracy >= THRESHOLD, f"held-out {name}: {r.accuracy:.0%} salah: {r.misses}"
