"""Lines a translation prints out of the order of their numbers.

Ross moves two passages of the Metaphysics: 1029b3-12 end VII.3, before
1029b1 opens VII.4 (our Greek is his, and does the same), and 1070a20 follows
1070a11 (our Greek keeps it after 19). The manifest declares each move
(`moved_lines`); an undeclared run backwards still fails.
"""

from __future__ import annotations

import json
import shutil
from types import SimpleNamespace

import pytest
import yaml

from aristotle_pipeline import stage1_archive, stage1_chapters, stage1_greek, stage7_emit
from aristotle_pipeline.config import REPO_ROOT, Manifest
from aristotle_pipeline.preflight import KNOWN_BACK, _validate_printed_order, validate
from aristotle_pipeline.refs import printed_order

FIXTURES = REPO_ROOT / "pipeline" / "tests" / "fixtures" / "preflight"


@pytest.fixture(scope="module")
def meta():
    """The public Metaphysics through stage 1: spine, chapters, English."""
    manifest = Manifest.for_work("Meta", public=True)
    spine = stage1_greek.parse_spine(stage1_greek.spine_source(manifest), manifest)
    cfg = manifest.data["chapters"]
    chapters = stage1_chapters.extract_chapters_grc(spine, cfg["grc_tei"], cfg["chapter_subtype"])
    primary = manifest.data["english"]["primary"]
    english = stage1_archive.build_english(manifest, spine, chapters, primary)
    return SimpleNamespace(manifest=manifest, spine=spine, chapters=chapters, english=english,
                           prose=stage1_archive._load_prose(primary),
                           chunk={c["column"]: c for c in english["chunks"]})


def _at(chunk, n, words=6):
    [tick] = [t for t in chunk["bekker"] if t["n"] == n]
    assert tick["real"]
    return " ".join(chunk["text"][tick["offset"]:].split()[:words])


def test_1029b_opens_on_line_3_and_chapter_4_on_line_1(meta):
    c = meta.chunk["1029b"]
    assert [t["n"] for t in c["bekker"]] == [3, 5, 10, 1, 15, 20, 25, 30]
    assert c["text"].startswith("For it is an advantage to advance to")
    assert _at(c, 3) == "For it is an advantage to"
    assert _at(c, 5) == "to that which is more knowable;"
    assert _at(c, 10) == "nothing of reality. But yet one"
    assert _at(c, 1) == "Since at the start we distinguished"
    assert _at(c, 15) == "For being you is not being"          # as before the move was declared
    [line1] = [t for t in c["bekker"] if t["n"] == 1]
    assert c["markers"] == [{"kind": "section", "n": "4", "offset": line1["offset"]}]
    assert meta.chunk["1029a"]["text"].endswith("so that we must look first among these.")


def test_1070a20_stands_between_10_and_15(meta):
    c = meta.chunk["1070a"]
    assert [t["n"] for t in c["bekker"]] == [1, 5, 10, 20, 15, 25, 30, 31, 35]
    assert _at(c, 20) == "for these are all matter, and"
    # The Greek keeps the manuscripts' order there.
    [seg] = [s for s in meta.spine["segments"] if s["column"] == "1070a"]
    assert [l["n"] for l in seg["lines"]] == list(range(1, 37))


def test_no_english_word_is_lost_doubled_or_moved(meta):
    built = " ".join(c["text"] for c in meta.english["chunks"]).split()
    source = " ".join(meta.prose[k] for k in sorted(meta.prose)).split()
    assert len(source) > 100_000
    assert built == source


def test_the_chapter_spans_follow_the_greek(meta):
    spans = stage7_emit.chapter_ranges(meta.spine, meta.chapters)
    assert spans[(7, "3")] == "1028b33–1029b12"
    assert spans[(7, "4")] == "1029b1–1030b13"
    assert stage7_emit.chapter_tails(meta.spine, meta.chapters) == {
        (7, "3"): {"column": "1029b", "from": 3, "to": 12}}


# --- the declaration itself -------------------------------------------------

def test_printed_order():
    run = {"from": 3, "to": 5, "before": 1}
    assert printed_order([1, 2, 3, 4, 5, 6], [run]) == [3, 4, 5, 1, 2, 6]
    assert printed_order([3, 4, 5, 1, 2, 6], [run]) == [3, 4, 5, 1, 2, 6]   # whatever the Greek does


@pytest.mark.parametrize("run", [
    {"from": 3, "to": 5, "before": 6},    # moves nothing
    {"from": 3, "to": 5, "before": 4},    # before itself
    {"from": 3, "to": 9, "before": 1},    # no line 9
    {"from": 3, "to": 5, "before": 9},
])
def test_a_run_that_cannot_be_is_an_error(run):
    with pytest.raises(ValueError, match="moved lines"):
        printed_order([1, 2, 3, 4, 5, 6], [run])


PROSE = ("<p>Part 1</p>\n<p>One opens it. Two here. Three here. Four here. Five here. "
         "Six here. Seven here. Eight here. Nine here. Ten ends it.</p>\n")


def _build(tmp_path, monkeypatch, anchors, moved, greek=range(1, 21)):
    (tmp_path / "tst").mkdir()
    (tmp_path / "tst" / "book-01.html").write_text(PROSE, encoding="utf-8")
    (tmp_path / "tst" / "anchors.yaml").write_text(
        yaml.safe_dump([{"bekker": b, "at": at} for b, at in anchors]), encoding="utf-8")
    monkeypatch.setattr(stage1_archive, "SOURCES_DIR", tmp_path)
    spine = {"segments": [{"id": "1:1a", "book": 1, "column": "1a",
                           "lines": [{"n": n, "text": "λόγος"} for n in greek]}]}
    cfg = {"id": "tst", "name": "Test", "dir": "tst", "books": 1, "chapter_marker": "part",
           "anchors": "tst/anchors.yaml", "moved_lines": moved}
    return stage1_archive.build_english(
        SimpleNamespace(work_id="TST"), spine, [{"book": 1, "chapter": "1", "column": "1a", "line": 1}], cfg)


MOVE = {"column": "1a", "from": 15, "to": 16, "before": 6}


def test_a_declared_run_builds(tmp_path, monkeypatch):
    eng = _build(tmp_path, monkeypatch, [("1a5", "Two"), ("1a15", "Three"), ("1a10", "Six")], [MOVE])
    [c] = eng["chunks"]
    assert [t["n"] for t in c["bekker"]] == [1, 5, 15, 10, 20]
    assert c["moved"] == [{"from": 15, "to": 16, "before": 6}]


@pytest.mark.parametrize("anchors, moved, says", [
    ([("1a5", "Two"), ("1a10", "Six")], [MOVE], "no anchor in 1a15-16"),
    # a second, undeclared run back in a column that declares one
    ([("1a5", "Four"), ("1a15", "Two"), ("1a10", "Six")], [MOVE], "runs back"),
    ([("1a5", "Two")], [{**MOVE, "column": "9a"}], "no such column"),
])
def test_a_declaration_the_text_does_not_bear_out_stops_the_build(tmp_path, monkeypatch, anchors, moved, says):
    with pytest.raises(ValueError, match=says):
        _build(tmp_path, monkeypatch, anchors, moved)


# The other way round: the Greek is printed out of order and the English is not
# (Physics 205a). The column opens on a higher number than its lowest, so
# without the entry the low numbers get no tick.
def _greek_moved(tmp_path, monkeypatch, moved, greek=(*range(7, 13), *range(1, 7))):
    return _build(tmp_path, monkeypatch, [("1a1", "One"), ("1a5", "Four"), ("1a10", "Eight")], moved, greek)


def test_a_column_whose_greek_moves_keeps_the_english_numbers(tmp_path, monkeypatch):
    [c] = _greek_moved(tmp_path, monkeypatch, [{"column": "1a", "by_number": True}])["chunks"]
    assert [(t["n"], t["real"]) for t in c["bekker"]] == [(1, True), (5, True), (10, True)]
    assert c["moved"] == []


def test_without_the_entry_its_low_numbers_are_lost(tmp_path, monkeypatch):
    [c] = _greek_moved(tmp_path, monkeypatch, [])["chunks"]
    assert 1 not in [t["n"] for t in c["bekker"]] and "moved" not in c


def test_by_number_on_a_column_already_in_order_is_an_error(tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="keeps the numbers too"):
        _greek_moved(tmp_path, monkeypatch, [{"column": "1a", "by_number": True}], range(1, 13))


# --- an undeclared run backwards --------------------------------------------

def _preflight(tmp_path, numbers, moved=None):
    case = tmp_path / "case"
    shutil.copytree(FIXTURES / "valid", case)
    book_path = case / "data" / "VAL" / "book-01.json"
    book = json.loads(book_path.read_text(encoding="utf-8"))
    seg = book["segments"][0]
    line = seg["greek"][0]
    seg["greek"] += [{**line, "n": n, "tokens": []} for n in range(line["n"] + 1, 7)]
    seg["english"]["bekker"] = [{"n": n, "offset": i, "real": True} for i, n in enumerate(numbers)]
    if moved:
        seg["english"]["moved"] = moved
    book_path.write_text(json.dumps(book), encoding="utf-8")
    man_path = case / "manifests" / "VAL.yaml"
    man = yaml.safe_load(man_path.read_text(encoding="utf-8"))
    man["english"] = {"primary": {"id": "tst"}}
    man_path.write_text(yaml.safe_dump(man), encoding="utf-8")
    return [p[2] for p in validate(case / "data", case / "manifests") if "run back" in p[2]]


def test_preflight_fails_an_undeclared_run_backwards(tmp_path):
    assert _preflight(tmp_path, [1, 2, 5, 3, 6])


def test_preflight_passes_the_same_run_declared(tmp_path):
    assert not _preflight(tmp_path, [1, 2, 5, 3, 6], [{"from": 5, "to": 5, "before": 3}])


def test_preflight_passes_numbers_that_rise(tmp_path):
    assert not _preflight(tmp_path, [1, 2, 3, 5, 6])


def test_the_metaphysics_undeclared_would_fail(meta):
    """Take the declarations away and both places are reported."""
    lines = {s["id"]: s["lines"] for s in meta.spine["segments"]}
    manifest = SimpleNamespace(work_id="Meta", data=meta.manifest.data)
    for column, back in (("1029b", [(10, 1)]), ("1070a", [(20, 15)])):
        c = meta.chunk[column]
        seg = {"id": c["id"], "greek": lines[c["id"]], "english": {k: v for k, v in c.items() if k != "moved"}}
        problems = []
        _validate_printed_order(manifest, "book.json", seg, problems)
        assert len(problems) == 1 and str(back) in problems[0][2]
        seg["english"]["moved"] = c["moved"]
        problems.clear()
        _validate_printed_order(manifest, "book.json", seg, problems)
        assert not problems


def test_known_back_holds_neither_moved_place():
    assert ("Meta", "7:1029b") not in KNOWN_BACK and ("Meta", "12:1070a") not in KNOWN_BACK
