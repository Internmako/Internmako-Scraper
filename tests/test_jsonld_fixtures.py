"""Fixture HTML dengan bentuk JSON-LD berbeda -> lowongan draft yang lolos validator."""

import json
import sys
from pathlib import Path

import pytest

from internmako_scraper.connectors.jsonld import extract_job_postings, job_postings_to_raw
from internmako_scraper.ingestion.mapping import postings_to_vacancies

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import validate_outputs as vo  # noqa: E402

DIR = Path(__file__).parent / "fixtures" / "jsonld"
CASES = json.loads((DIR / "cases.json").read_text(encoding="utf-8"))
SOURCE = {"id": "karier-contoh", "name": "Contoh", "orgType": "corporate"}


def vacancies_for(name):
    html = (DIR / name).read_text(encoding="utf-8")
    url = f"https://karier.contoh.example/{name}"
    raws = job_postings_to_raw(extract_job_postings(html), SOURCE, url)
    return postings_to_vacancies(raws, {SOURCE["id"]: SOURCE}, "2026-12-19")


def test_at_least_five_fixture_shapes():
    assert len(CASES) >= 5


@pytest.mark.parametrize("name", sorted(CASES))
def test_fixture_maps_expected_fields(name):
    got = vacancies_for(name)
    assert len(got) == len(CASES[name])
    for v, exp in zip(got, CASES[name], strict=True):
        for key, value in exp.items():
            assert v[key] == value, (name, key)
        assert v["status"] == "draft"


def test_all_fixture_vacancies_pass_validator(tmp_path, monkeypatch):
    items = [v for name in sorted(CASES) for v in vacancies_for(name)]
    (tmp_path / "curated").mkdir()
    (tmp_path / "curated" / "jsonld.json").write_text(json.dumps(items), encoding="utf-8")
    monkeypatch.setattr(vo, "ROOT", tmp_path)
    errors: list[str] = []
    vo.check_vacancies(errors)
    assert errors == []
