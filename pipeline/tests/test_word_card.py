"""The word card's definitions and the order of its readings (word_card.py)."""
import json

import pytest

from aristotle_pipeline import word_card
from aristotle_pipeline.parse_filter import MORPHOLOGY_OVERRIDES
from aristotle_pipeline.word_card import DEFINITIONS, READING_ORDER, dress, fault


def reading(lemma, gloss="g", parse="p"):
    return {"lemma": lemma, "gloss": gloss, "parse": parse, "lsj": [lemma]}


@pytest.mark.parametrize(("lemma", "gloss", "why"), [
    ("i)atriko/s", "of", "cut short"),                       # John's own example
    ("sukofante/w", "to be a", "cut short"),
    ("qewre/w", "to be a θεωρός I", "untranslated Greek"),
    ("logo/w", 'introduce <foreign lang="greek">λόγος</foreign> into', "markup"),
    ("za/w", " ", "blank"),
])
def test_a_definition_no_reader_can_use_is_a_fault(lemma, gloss, why):
    assert fault(lemma, gloss) == why


@pytest.mark.parametrize(("lemma", "gloss"), [
    ("u(/dwr", "water"), ("e)n", "in"), ("ei(=s", "one"),
    ("xa/ris", "favour, grace, thanks; (χάριν) for the sake of"),
])
def test_a_sound_definition_is_not(lemma, gloss):
    assert fault(lemma, gloss) == ""


def test_the_tables_hold_what_was_asked_for():
    assert len(DEFINITIONS) > 1500 and len(READING_ORDER) > 1500
    assert "medic" in DEFINITIONS["i)atriko/s"]
    assert READING_ORDER["yuxh=s"] == "yuxh/" and READING_ORDER["trei=s"] == "trei=s"
    assert not any(fault(k, v) for k, v in DEFINITIONS.items())


def test_a_definition_too_long_for_the_card_is_caught():
    assert [k for k, v in DEFINITIONS.items() if len(v) > 64] == []


def test_forms_the_overrides_decide_are_left_to_them():
    assert not {k for k in READING_ORDER if "lemma" in MORPHOLOGY_OVERRIDES.get(k, {})}


def test_the_likeliest_word_comes_first_and_nothing_else_moves():
    given = [reading("yuxa/zw", parse="1"), reading("x", parse="2"), reading("yuxh/", parse="3"), reading("yuxh/", parse="4")]
    before = json.dumps(given)
    out = dress("yuxh=s", given, {"yuxh/": "soul"}, {"yuxh=s": "yuxh/"})
    assert [p["parse"] for p in out] == ["3", "4", "1", "2"]
    assert [p["gloss"] for p in out] == ["soul", "soul", "g", "g"]
    assert json.dumps(given) == before


def test_a_gloss_that_speaks_of_the_form_itself_stays():
    note = [reading("ei)=ta", "then, next (crasis: καὶ εἶτα)")]
    assert dress("ka)=ita", note, {"ei)=ta": "then"}, {}) == note
    form, own = next((k, e) for k, e in MORPHOLOGY_OVERRIDES.items() if "gloss" in e)
    given = [reading("x", own["gloss"]), reading("y", "g")]
    out = dress(form, given, {"x": "new", "y": "new"}, {})
    assert [p["gloss"] for p in out] == [own["gloss"], "new"]


def test_an_order_naming_a_word_the_form_has_not_got_does_nothing():
    given = [reading("a"), reading("b")]
    assert dress("f", given, {}, {"f": "c"}) == given


def _dist(tmp_path, data):
    work = tmp_path / "EN"
    work.mkdir()
    (work / "analyses.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return tmp_path


def test_check_fails_on_old_data_and_passes_once_applied(tmp_path, capsys):
    dist = _dist(tmp_path, {"i)atrikh/": [reading("i)atriko/s", "of")]})
    assert word_card.check(dist) == 1
    assert word_card.apply(dist) == 1
    assert word_card.check(dist) == 0
    assert word_card.apply(dist) == 0      # the second time changes nothing
    capsys.readouterr()


def test_check_says_so_when_it_examined_nothing(tmp_path):
    with pytest.raises(SystemExit, match="nothing examined"):
        word_card.check(tmp_path)
