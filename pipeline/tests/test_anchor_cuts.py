"""A primary archive translation can take its column breaks from its anchors.

Without `anchor_cuts`, build_english cuts each chapter across its columns in
proportion to the Greek, and the anchors only pin gutter ticks inside those
proportional chunks. With it, a `{column}1` anchor is where that column's
English begins (Lin: Joachim's printed column marks, checked against the Greek).
"""

from __future__ import annotations

import re
import sys
from types import SimpleNamespace

import pytest
import yaml

from aristotle_pipeline import stage1_archive

PROSE = ("<p>Part 1</p>\n<p>Alpha one is the first sentence here. Alpha two is short. "
         "Beta one opens the second column. Beta two. Beta three. Beta four ends it.</p>\n")
ANCHORS = '- bekker: "1b1"\n  at: "Alpha two is short."\n- bekker: "1b5"\n  at: "Beta three."\n'


def _spine():
    col = lambda c: {"id": f"1:{c}", "book": 1, "column": c,
                     "lines": [{"n": n, "text": "λόγος"} for n in range(1, 11)]}
    return {"segments": [col("1a"), col("1b")]}


def _build(tmp_path, monkeypatch, anchors=ANCHORS, spine=None, **flags):
    (tmp_path / "tst").mkdir()
    (tmp_path / "tst" / "book-01.html").write_text(PROSE, encoding="utf-8")
    (tmp_path / "tst" / "anchors.yaml").write_text(anchors, encoding="utf-8")
    monkeypatch.setattr(stage1_archive, "SOURCES_DIR", tmp_path)
    cfg = {"id": "tst", "name": "Test", "dir": "tst", "books": 1, "chapter_marker": "part",
           "anchors": "tst/anchors.yaml", **flags}
    chapters = [{"book": 1, "chapter": "1", "column": "1a", "line": 1}]
    eng = stage1_archive.build_english(SimpleNamespace(work_id="TST"), spine or _spine(),
                                       chapters, cfg)
    return {c["column"]: c for c in eng["chunks"]}


def test_proportional_without_the_flag(tmp_path, monkeypatch):
    chunks = _build(tmp_path, monkeypatch)
    assert not chunks["1b"]["text"].startswith("Alpha two")


def test_anchor_cuts_column_at_its_line_one(tmp_path, monkeypatch):
    chunks = _build(tmp_path, monkeypatch, anchor_cuts=True)
    assert chunks["1a"]["text"] == "Alpha one is the first sentence here."
    assert chunks["1b"]["text"].startswith("Alpha two is short.")
    # Both anchors resolve to real ticks in their own column.
    ticks = {t["n"]: t for t in chunks["1b"]["bekker"] if t["real"]}
    assert ticks[1]["offset"] == 0
    assert chunks["1b"]["text"][ticks[5]["offset"]:].startswith("Beta three.")


# A column break that cannot be placed where its anchor says must stop the
# build, not fall back to the proportional cut and print a count.
@pytest.mark.parametrize("anchors", [
    '- bekker: "1b1"\n  at: "Beta"\n',                     # four places: ambiguous
    '- bekker: "1b1"\n  at: "Gamma never appears"\n',      # not in the prose
    '- bekker: "1b1"\n  at: "Alpha one is the first"\n',   # at offset 0: no cut there
])
def test_a_break_that_cannot_be_placed_raises(tmp_path, monkeypatch, anchors):
    with pytest.raises(ValueError, match="1b1"):
        _build(tmp_path, monkeypatch, anchors=anchors, anchor_cuts=True)


# MA 698a1: "Elsewhere we have investigated in detail the movement of animals" -- the chapter opens
# the column with words of a later line. The entry says so; without the mark it stops the build.
INSIDE = ('- bekker: "1a1"\n  at: "the first sentence"\n  inside: true\n'
          '- bekker: "1b1"\n  at: "Alpha two is short."\n')


def test_a_marked_number_stands_inside_the_chapter_that_opens_its_column(tmp_path, monkeypatch):
    chunks = _build(tmp_path, monkeypatch, anchor_cuts=True, anchors=INSIDE)
    assert chunks["1a"]["text"] == "Alpha one is the first sentence here."
    one = next(t for t in chunks["1a"]["bekker"] if t["real"] and t["n"] == 1)
    assert chunks["1a"]["text"][one["offset"]:].startswith("the first sentence")


@pytest.mark.parametrize("anchors", [
    INSIDE.replace("  inside: true\n", ""),                       # not marked
    INSIDE.replace("the first sentence", "Beta three."),          # marked, but in the next column
])
def test_any_other_number_must_open_its_column(tmp_path, monkeypatch, anchors):
    with pytest.raises(ValueError, match="1a1.*did not become column breaks"):
        _build(tmp_path, monkeypatch, anchor_cuts=True, anchors=anchors)


def test_the_mark_does_not_help_a_column_that_a_chapter_does_not_open(tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="1b1.*did not become column breaks"):
        _build(tmp_path, monkeypatch, anchor_cuts=True,
               anchors='- bekker: "1b1"\n  at: "Alpha one is the first"\n  inside: true\n')


# De Plantis: Bekker's 815b opens at line 10 (a translator's prologue fills
# lines 1-9 above the work), so the column has no line 1. Its cut is the
# entry marked `cut: true` on the column's first spine line.
def test_anchor_cuts_column_whose_first_line_is_not_one(tmp_path, monkeypatch):
    spine = _spine()
    for ln in spine["segments"][1]["lines"]:
        ln["n"] += 9                                   # 1b runs 10..19
    monkeypatch.setattr(globals()["stage1_archive"], "SOURCES_DIR", tmp_path)
    (tmp_path / "tst").mkdir()
    (tmp_path / "tst" / "book-01.html").write_text(PROSE, encoding="utf-8")
    (tmp_path / "tst" / "anchors.yaml").write_text(
        '- bekker: "1b10"\n  at: "Alpha two is short."\n  cut: true\n- bekker: "1b15"\n  at: "Beta three."\n',
        encoding="utf-8")
    cfg = {"id": "tst", "name": "Test", "dir": "tst", "books": 1, "chapter_marker": "part",
           "anchors": "tst/anchors.yaml", "anchor_cuts": True}
    chapters = [{"book": 1, "chapter": "1", "column": "1a", "line": 1}]
    eng = stage1_archive.build_english(SimpleNamespace(work_id="TST"), spine, chapters, cfg)
    chunks = {c["column"]: c for c in eng["chunks"]}
    assert chunks["1a"]["text"] == "Alpha one is the first sentence here."
    assert chunks["1b"]["text"].startswith("Alpha two is short.")


def test_a_mid_column_entry_is_not_a_cut(tmp_path, monkeypatch):
    # 1b5 is not 1b's first line, so it pins a tick but cuts nothing: the
    # column break falls back to the proportional estimate, as without the flag.
    with_flag = _build(tmp_path, monkeypatch, anchors='- bekker: "1b5"\n  at: "Beta three."\n',
                       anchor_cuts=True)
    assert not with_flag["1b"]["text"].startswith("Beta three.")


# Rh. Al. 1420b opens at line 5, under the last lines of the Rhetoric: the
# column has no line 1, so its break is the entry marked `cut: true`.
def _spine_b_from_5():
    s = _spine()
    s["segments"][1]["lines"] = [{"n": n, "text": "λόγος"} for n in range(5, 11)]
    return s


def _build_b5(tmp_path, monkeypatch, anchors):
    return _build(tmp_path, monkeypatch, anchors=anchors, spine=_spine_b_from_5(), anchor_cuts=True)


def test_a_column_opening_below_line_one_cuts_at_its_marked_entry(tmp_path, monkeypatch):
    chunks = _build_b5(tmp_path, monkeypatch,
                       '- bekker: "1b5"\n  at: "Beta one opens"\n  cut: true\n')
    assert chunks["1a"]["text"].endswith("Alpha two is short.")
    assert chunks["1b"]["text"].startswith("Beta one opens the second column.")


def test_an_unmarked_entry_below_line_one_does_not_cut(tmp_path, monkeypatch):
    chunks = _build_b5(tmp_path, monkeypatch, '- bekker: "1b5"\n  at: "Beta one opens"\n'
                                              '- bekker: "1b10"\n  at: "Beta three."\n')
    assert not chunks["1b"]["text"].startswith("Beta one opens")


# Another work's alignment map may hold a certain anchor on a column's first
# spine line. Only an anchors-file entry marked `cut: true` may cut there, so
# build_chunks must cut such a column as main does (Codex, 2026-11-06).
def test_an_alignment_anchor_below_line_one_does_not_cut():
    from aristotle_pipeline import stage1_ross
    prose = {(1, 1): "Alpha one. Beta one. Beta two. Beta three. Beta four."}
    amap = {"1:1": {"anchors": [{"citation": "1b5", "offset": 11, "confidence": "certain"}]}}
    chapters = [{"book": 1, "chapter": "1", "column": "1a", "line": 1}]
    pieces = stage1_ross.build_chunks(_spine_b_from_5(), chapters, prose, amap)
    assert not pieces["1:1b"][0]["text"].startswith("Beta one.")


# --- a phrase is found whole, or not taken ------------------------------------

@pytest.mark.parametrize("text, phrase, at", [
    ("All injustice is hard. But justice is hard to find.", "justice is hard", 27),
    ("All injustice is hard.", "justice is hard", None),
    ("Of the justices. Of the just man.", "Of the just", 17),
    ("cannot be 2X5X3X6 and at", "X3X6 and at", 13),      # Metaphysics 1093a1: a line begins inside the sum
    ("line 1920 and line 20", "20", 19),
    ("the word\u2014(now this) is", "(now this)", 9),       # a phrase that opens and closes on marks of its own
    ("the word\u2014now this", "\u2014now this", 8),
    ("the just,\nman", "the just, man", 0),
])
def test_a_phrase_does_not_begin_or_end_inside_a_word(text, phrase, at):
    found = [m.start() for m in re.finditer(stage1_archive._phrase_pattern(phrase), text)]
    assert found == ([] if at is None else [at])
    assert stage1_archive._find_whole(text, phrase) == (-1 if at is None else at)


def test_a_long_phrase_is_held_to_whole_words_like_any_other():
    phrase = "One two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen"[:79]
    assert stage1_archive._find_whole(f"The {phrase}n and more", phrase) == -1
    assert stage1_archive._find_whole(f"The {phrase}, and more", phrase) == 4


def test_only_the_phrases_known_to_be_cut_are_read_without_their_last_word():
    """The tool that wrote ee-rackham/anchors.yaml took 80 characters, and three
    of its phrases stop inside a word."""
    [(rel, cut)] = stage1_archive.CUT_PHRASES.items()
    entries = {str(e["bekker"]): e["at"] for e in stage1_archive._anchor_entries(rel)}
    source = {str(e["bekker"]): e["at"] for e in yaml.safe_load((stage1_archive.SOURCES_DIR / rel).read_text(encoding="utf-8"))}
    assert cut <= set(source)
    assert {ref for ref in source if entries[ref] != source[ref]} == cut
    prose = " ".join(stage1_archive.parse_translation(stage1_archive.SOURCES_DIR / "ee-rackham", 5, "number").values())
    for ref in cut:
        assert source[ref].startswith(entries[ref] + " ") and len(entries[ref].split()) > 1
        # The words left are whole, stand once, and stand where the cut phrase does.
        assert len(re.findall(stage1_archive._phrase_pattern(entries[ref]), prose)) == 1
        assert stage1_archive._find_whole(prose, source[ref]) == -1
        assert stage1_archive._find_whole(prose, entries[ref]) == re.search(r"\s+".join(map(re.escape, source[ref].split())), prose).start()


def test_no_column_breaks_inside_a_word(tmp_path, monkeypatch):
    prose = PROSE.replace("Beta one opens", "Unbeta one opens")
    monkeypatch.setattr(sys.modules[__name__], "PROSE", prose)
    with pytest.raises(ValueError, match=r"1b1 \(0 matches\)"):
        _build(tmp_path, monkeypatch, anchors='- bekker: "1b1"\n  at: "beta one opens"\n', anchor_cuts=True)


# The column cut can part a phrase: its first words then end the column. First
# words found anywhere else are not the line.
@pytest.mark.parametrize("text, at", [
    ("It opens so. One two three four five", 13),          # cut after the fifth word
    ("It opens so. One two three four five six", 13),
    ("It opens so. One two three four", 13),
    ("It opens so. One two three", -1),                    # too few to go by
    ("Nothing of it here.", -1),
])
def test_the_first_words_of_a_phrase_end_the_column(text, at):
    assert stage1_archive._find_phrase(text, "One two three four five six seven") == at


@pytest.mark.parametrize("text, says", [
    ("One two three four five six eight, and more.", "first 6 words.*not at its end"),   # the seventh was corrected
    ("One two three four. Then one. One two three four", "more than once"),
])
def test_first_words_anywhere_else_stop_the_build(text, says):
    with pytest.raises(stage1_archive.ShortMatch, match=says):
        stage1_archive._find_phrase(text, "One two three four five six seven")


def test_a_corrected_word_stops_a_primary_and_an_overlay(tmp_path, monkeypatch):
    (tmp_path / "a.yaml").write_text('- bekker: "1a5"\n  at: "Alpha one is the first word here."\n', encoding="utf-8")
    monkeypatch.setattr(stage1_archive, "SOURCES_DIR", tmp_path)
    text = "Alpha one is the first sentence here. Alpha two is short."
    with pytest.raises(stage1_archive.ShortMatch, match="a.yaml: 1a5: only the first 5 words"):
        stage1_archive._resolve_anchors("a.yaml", [{"id": "1:1a", "book": 1, "column": "1a", "text": text}])
    with pytest.raises(stage1_archive.ShortMatch, match="a.yaml: 1a5: only the first 5 words"):
        stage1_archive._inject_real_ticks({"1:1a": [{"text": text, "bekker": []}]}, "a.yaml", "tst")


def test_a_whole_phrase_in_a_later_piece_comes_before_first_words_in_an_earlier(tmp_path, monkeypatch):
    (tmp_path / "a.yaml").write_text('- bekker: "1a5"\n  at: "One two three four five six"\n', encoding="utf-8")
    monkeypatch.setattr(stage1_archive, "SOURCES_DIR", tmp_path)
    pieces = [{"text": "One two three four and no more.", "bekker": []}, {"text": "So: One two three four five six.", "bekker": []}]
    stage1_archive._inject_real_ticks({"1:1a": pieces}, "a.yaml", "tst")
    assert [[(t["n"], t["offset"]) for t in p["bekker"]] for p in pieces] == [[], [(5, 4)]]


def test_each_number_stands_in_the_piece_that_holds_its_phrase(tmp_path, monkeypatch):
    (tmp_path / "a.yaml").write_text("".join(f'- bekker: "{b}"\n  at: "{at}"\n' for b, at in [
        ("1b1", "Three is"), ("1a5", "One is"), ("1a10", "Two is"), ("1a15", "Words that are not there")]), encoding="utf-8")
    monkeypatch.setattr(stage1_archive, "SOURCES_DIR", tmp_path)
    piece = lambda text: {"text": text, "bekker": []}
    chunks = {"1:1a": [piece("So One is here."), piece("Two is here. The end")], "1:1b": [piece("Three is here."), piece("Four.")]}
    stage1_archive._inject_real_ticks(chunks, "a.yaml", "tst")
    # 1a15, whose phrase is nowhere, is pinned to the last sentence of its own column.
    assert {k: [[(t["n"], t["offset"]) for t in p["bekker"]] for p in ps] for k, ps in chunks.items()} == {
        "1:1a": [[(5, 3)], [(10, 0), (15, 13)]], "1:1b": [[(1, 0)], []]}


# --- a manifest that names an anchors file gets numbers from it ----------------

@pytest.mark.parametrize("content, says", [
    (None, "not there"), ("", "no entry gives a number"), ("[]", "no entry gives a number"),
    ('- bekker: "1b1"\n  at: "Beta one opens"\n  number: false\n', "no entry gives a number"),
])
def test_an_anchors_file_without_numbers_stops_the_build(tmp_path, monkeypatch, content, says):
    if content is not None:
        (tmp_path / "a.yaml").write_text(content, encoding="utf-8")
    monkeypatch.setattr(stage1_archive, "SOURCES_DIR", tmp_path)
    prose = {(1, 1): "Beta one opens the second column."}
    for read in (lambda: stage1_archive.anchor_places("a.yaml", prose),
                 lambda: stage1_archive._column_starts("a.yaml", prose),
                 lambda: stage1_archive.cut_at_anchors(_spine(), [], prose, "a.yaml"),
                 lambda: stage1_archive._resolve_anchors("a.yaml", []),
                 lambda: stage1_archive._inject_real_ticks({"1:1b": [{"text": prose[1, 1], "bekker": []}]}, "a.yaml", "tst")):
        with pytest.raises(ValueError, match=says):
            read()


def test_an_anchors_file_none_of_whose_numbers_is_placed_stops_the_build(tmp_path, monkeypatch):
    anchors = '- bekker: "9a5"\n  at: "Beta three."\n'
    with pytest.raises(ValueError, match="none of its numbers has a place"):
        _build(tmp_path, monkeypatch, anchors=anchors)
    monkeypatch.setattr(stage1_archive, "SOURCES_DIR", tmp_path)
    with pytest.raises(ValueError, match="none of its numbers has a place"):
        stage1_archive._inject_real_ticks({"1:1a": [{"text": "Beta three.", "bekker": []}]}, "tst/anchors.yaml", "tst")
