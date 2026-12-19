import json

import pytest

from internmako_scraper.linkcheck.phrases import DEFAULT_PHRASES_PATH, load_phrases


def test_phrase_list_covers_id_en_and_google_forms():
    phrases = load_phrases()
    assert set(phrases) == {"id", "en", "google_forms"}
    assert sum(len(v) for v in phrases.values()) >= 30
    assert "lowongan sudah ditutup" in phrases["id"]
    assert "no longer accepting applications" in phrases["en"]
    assert "is no longer accepting responses" in phrases["google_forms"]
    assert "tidak lagi menerima tanggapan" in phrases["google_forms"]


def test_no_duplicate_phrases():
    raw = json.loads(DEFAULT_PHRASES_PATH.read_text(encoding="utf-8"))["phrases"]
    flat = [p.lower() for group in raw.values() for p in group]
    assert len(flat) == len(set(flat))


def test_missing_group_is_rejected(tmp_path):
    bad = tmp_path / "p.json"
    bad.write_text(json.dumps({"version": 1, "phrases": {"id": ["x"]}}), encoding="utf-8")
    with pytest.raises(ValueError, match="en"):
        load_phrases(bad)
