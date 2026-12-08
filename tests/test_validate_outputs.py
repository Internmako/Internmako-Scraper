import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import validate_outputs as vo  # noqa: E402

FIXTURE = Path(__file__).parent / "fixtures" / "example-vacancy.json"


@pytest.fixture
def curated(tmp_path, monkeypatch):
    """Arahkan validator ke folder sementara yang berisi contracts asli."""
    (tmp_path / "curated").mkdir()
    (tmp_path / "contracts").symlink_to(vo.CONTRACTS, target_is_directory=True)
    monkeypatch.setattr(vo, "ROOT", tmp_path)
    monkeypatch.setattr(vo, "CONTRACTS", tmp_path / "contracts")

    def write(items):
        (tmp_path / "curated" / "batch.json").write_text(json.dumps(items), encoding="utf-8")

    return write


def example():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def run_vacancies():
    errors: list[str] = []
    vo.check_vacancies(errors)
    return errors


def test_readme_example_is_valid(curated):
    curated([example()])
    assert run_vacancies() == []


def test_published_status_is_rejected(curated):
    v = example() | {"status": "open"}
    curated([v])
    assert any("status harus 'draft'" in e for e in run_vacancies())


def test_unknown_skill_and_program_are_rejected(curated):
    v = example() | {"skills": ["ngarang"], "studyProgramIds": ["biologi"]}
    curated([v])
    errors = run_vacancies()
    assert any("skill 'ngarang'" in e for e in errors)
    assert any("prodi 'biologi'" in e for e in errors)


def test_linkedin_url_is_rejected(curated):
    v = example() | {"applicationUrl": "https://www.linkedin.com/jobs/view/1"}
    curated([v])
    assert any("domain terlarang" in e for e in run_vacancies())


def test_bad_enum_and_date_are_rejected(curated):
    v = example() | {"region": "sulsel", "deadline": "15/01/2027"}
    curated([v])
    errors = run_vacancies()
    assert any("region" in e for e in errors)
    assert any("deadline harus" in e for e in errors)


def test_duplicate_ids_are_rejected(curated):
    curated([example(), example()])
    assert any("id dobel" in e for e in run_vacancies())


def test_repo_outputs_are_valid():
    assert vo.main() == 0
