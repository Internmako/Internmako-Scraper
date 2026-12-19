import json

from internmako_scraper.connectors.jsonld import extract_job_postings


def page(*blocks):
    scripts = "".join(f'<script type="application/ld+json">{b}</script>' for b in blocks)
    return f"<html><head>{scripts}</head><body><h1>Karier</h1></body></html>"


JP = {"@context": "https://schema.org", "@type": "JobPosting", "title": "Magang Data"}


def test_single_object():
    assert [j["title"] for j in extract_job_postings(page(json.dumps(JP)))] == ["Magang Data"]


def test_array_and_graph():
    arr = json.dumps([JP, {"@type": "Organization", "name": "X"}, JP | {"title": "Magang HR"}])
    graph = json.dumps({"@context": "https://schema.org", "@graph": [{"@type": "WebPage"}, JP]})
    titles = [j["title"] for j in extract_job_postings(page(arr, graph))]
    assert titles == ["Magang Data", "Magang HR", "Magang Data"]


def test_type_as_list_or_url():
    a = JP | {"@type": ["JobPosting", "Thing"]}
    b = JP | {"@type": "https://schema.org/JobPosting", "title": "B"}
    assert len(extract_job_postings(page(json.dumps(a), json.dumps(b)))) == 2


def test_broken_json_is_skipped():
    html = page("{ not json", json.dumps(JP), "")
    assert [j["title"] for j in extract_job_postings(html)] == ["Magang Data"]


def test_comment_wrapped_and_other_scripts_ignored():
    html = (
        '<script type="application/ld+json"><!-- ' + json.dumps(JP) + " --></script>"
        '<script type="text/javascript">var x = {"@type": "JobPosting"};</script>'
    )
    assert len(extract_job_postings(html)) == 1


def test_no_jsonld():
    assert extract_job_postings("<html><body>Tidak ada</body></html>") == []
    assert extract_job_postings("") == []
