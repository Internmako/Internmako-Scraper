import copy
import json

import pytest

from internmako_scraper.normalize.table import (
    DEFAULT_TABLE_PATH,
    NormalizationTableError,
    clean_text,
    contract_enums,
    load_table,
    parse_table,
)

ENUMS = contract_enums()


def base():
    return json.loads(DEFAULT_TABLE_PATH.read_text(encoding="utf-8"))


def test_repo_table_loads():
    table = load_table()
    assert table.version >= 1
    for name in ("region", "mode", "track", "pay"):
        assert table[name].default is None or table[name].default in ENUMS[name]
    assert table["region"].default is None  # lokasi tak dikenal tidak ditebak (A2.7)


def test_clean_text_strips_accents_and_punctuation():
    assert clean_text("  Kota MAKASSAR, Sul-Sel ") == "kota makassar sul sel"
    assert clean_text("São Paulo") == "sao paulo"
    assert clean_text(None) == ""


def test_rule_key_outside_contract_enum_is_rejected():
    data = base()
    data["region"]["rules"]["sulsel"] = {"keywords": ["makassar"]}
    data["region"]["order"] = ["sulsel"]
    with pytest.raises(NormalizationTableError, match="bukan nilai kontrak"):
        parse_table(data, ENUMS)


def test_default_outside_contract_enum_is_rejected():
    data = base()
    data["mode"]["default"] = "wfh"
    with pytest.raises(NormalizationTableError, match="mode.default"):
        parse_table(data, ENUMS)


def test_org_type_mapping_is_checked_against_contract():
    data = base()
    data["track"]["orgTypes"] = {"bumn": "bumn"}
    with pytest.raises(NormalizationTableError, match="track.orgTypes"):
        parse_table(data, ENUMS)
    data["track"]["orgTypes"] = {"koperasi": "corporate"}
    with pytest.raises(NormalizationTableError, match="track.orgTypes"):
        parse_table(data, ENUMS)


def test_order_must_match_rules():
    data = base()
    data["pay"]["rules"] = {"paid": {"keywords": ["paid"]}}
    data["pay"]["order"] = ["paid", "unpaid"]
    with pytest.raises(NormalizationTableError, match="order"):
        parse_table(data, ENUMS)


def test_bad_regex_and_missing_field_are_rejected():
    data = base()
    data["pay"]["rules"] = {"paid": {"regex": [{"regex": "("}]}}
    data["pay"]["order"] = ["paid"]
    with pytest.raises(NormalizationTableError, match="regex"):
        parse_table(data, ENUMS)
    data = base()
    del data["track"]
    with pytest.raises(NormalizationTableError, match="track"):
        parse_table(data, ENUMS)


def test_keywords_match_whole_words_and_exclude_wins():
    data = copy.deepcopy(base())
    data["track"]["rules"] = {
        "research": {"keywords": ["research", "lab"], "exclude": ["market research"]}
    }
    data["track"]["order"] = ["research"]
    table = parse_table(data, ENUMS)
    assert table["track"].classify("Research Intern") == "research"
    assert table["track"].classify("Market Research Intern") is None
    assert table["track"].classify("Label Intern") is None  # "lab" bukan kata utuh
    assert table["track"].normalize("") == "corporate"


def test_unknown_study_program_is_rejected():
    data = base()
    data["studyPrograms"] = {"rules": [{"keywords": ["data"], "programs": ["s1-ngarang"]}]}
    with pytest.raises(NormalizationTableError, match="s1-ngarang"):
        parse_table(data, ENUMS)


def test_null_default_means_unknown_and_missing_default_is_rejected():
    data = base()
    data["mode"]["default"] = None
    assert parse_table(data, ENUMS)["mode"].normalize("tanpa petunjuk") is None
    del data["mode"]["default"]
    with pytest.raises(NormalizationTableError, match="mode.default"):
        parse_table(data, ENUMS)


def test_case_sensitive_regex_uses_original_text():
    data = base()
    data["pay"]["rules"] = {"paid": {"regex": [{"regex": "\\bPAID\\b", "caseSensitive": True}]}}
    data["pay"]["order"] = ["paid"]
    table = parse_table(data, ENUMS)
    assert table["pay"].classify("PAID") == "paid"
    assert table["pay"].classify("paid") is None


def test_program_rule_exclude():
    from internmako_scraper.normalize.table import ProgramRule

    rule = ProgramRule(keywords=("hr",), programs=("s1-manajemen",), exclude=("engineer",))
    assert rule.matches("hr intern")
    assert not rule.matches("engineer intern hr technology")
