import json
from pathlib import Path

from conftest import FakeResponse

from internmako_scraper import run
from internmako_scraper.connectors import greenhouse, lever

FIX = Path(__file__).parent / "fixtures" / "connectors"
ALLOW = FakeResponse(200, "User-agent: *\nDisallow:\n")
SOURCES = [
    {
        "id": "greenhouse-contoh-startup",
        "name": "Contoh Startup (Greenhouse)",
        "sourceType": "rss_api",
        "baseUrl": "https://boards.greenhouse.io/contohstartup",
        "robotsAllowed": True,
        "orgType": "startup",
    },
    {
        "id": "lever-contoh-logistik",
        "name": "Contoh Logistik (Lever)",
        "sourceType": "rss_api",
        "baseUrl": "https://jobs.lever.co/contohlogistik",
        "robotsAllowed": True,
    },
    {
        "id": "manual-x",
        "name": "Manual X",
        "sourceType": "manual_curated",
        "baseUrl": "https://x.example/karier",
        "robotsAllowed": True,
    },
    {
        "id": "lever-dilarang",
        "name": "Dilarang (Lever)",
        "sourceType": "rss_api",
        "baseUrl": "https://jobs.lever.co/dilarang",
        "robotsAllowed": False,
    },
]


def routes():
    return {
        "https://boards-api.greenhouse.io/robots.txt": ALLOW,
        greenhouse.api_url(SOURCES[0]): FakeResponse(
            200, (FIX / "greenhouse-board.json").read_text("utf-8")
        ),
        "https://api.lever.co/robots.txt": ALLOW,
        lever.api_url(SOURCES[1]): FakeResponse(
            200, (FIX / "lever-postings.json").read_text("utf-8")
        ),
    }


def write_sources(tmp_path):
    path = tmp_path / "sources.json"
    path.write_text(json.dumps(SOURCES), encoding="utf-8")
    return path


def test_eligible_sources_only():
    assert [s["id"] for s in SOURCES if run.eligible(s)] == [
        "greenhouse-contoh-startup",
        "lever-contoh-logistik",
    ]


def test_dry_run_writes_local_json(tmp_path, make_client, capsys):
    client, session = make_client(routes())
    out = tmp_path / "out" / "hasil.json"
    code = run.main(
        ["--dry-run", "--sources", str(write_sources(tmp_path)), "--out", str(out)], client=client
    )
    assert code == 0
    items = json.loads(out.read_text(encoding="utf-8"))
    # Fixture berisi 6 posting; 2 bukan magang (Senior Product Manager, Engineering Manager).
    assert len(items) == 4
    assert all(v["status"] == "draft" for v in items)
    assert all("Manager" not in v["title"] for v in items)
    assert not any("dilarang" in c["url"] or "x.example" in c["url"] for c in session.calls)
    printed = capsys.readouterr().out
    assert "4 lowongan magang draft (dari 6 posting" in printed
    assert "bukan_magang=2" in printed
    report = json.loads((out.parent / "hasil-dropped.json").read_text(encoding="utf-8"))
    assert report["counts"] == {"bukan_magang": 2} and report["postings"] == []


def test_single_source_and_errors_do_not_stop_run(tmp_path, make_client):
    r = routes()
    r["https://boards-api.greenhouse.io/robots.txt"] = FakeResponse(
        200, "User-agent: *\nDisallow: /\n"
    )
    client, _ = make_client(r)
    out = tmp_path / "hasil.json"
    code = run.main(
        ["--dry-run", "--sources", str(write_sources(tmp_path)), "--out", str(out)], client=client
    )
    assert code == 0
    items = json.loads(out.read_text(encoding="utf-8"))
    assert {v["org"]["name"] for v in items} == {"Contoh Logistik"}


def test_source_filter(tmp_path, make_client):
    client, session = make_client(routes())
    out = tmp_path / "hasil.json"
    args = ["--dry-run", "--sources", str(write_sources(tmp_path)), "--out", str(out)]
    assert run.main(args + ["--source", "lever-contoh-logistik"], client=client) == 0
    assert all("greenhouse" not in c["url"] for c in session.calls)
    assert run.main(args + ["--source", "manual-x"], client=client) == 2


def test_without_dry_run_refuses(tmp_path, capsys):
    assert run.main(["--sources", str(write_sources(tmp_path))]) == 2
    assert "dry-run" in capsys.readouterr().out
