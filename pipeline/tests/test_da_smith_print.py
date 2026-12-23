"""J. A. Smith's De anima as Oxford vol. III (1931) prints it, by John's answers
of 2026-12-23 (docs/english-sweep/da-smith): the two readings he kept, the verse,
the four paragraphs, the italics, and the Bekker numbers."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import yaml

from aristotle_pipeline import stage1_archive, stage1_italics

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "sources" / "da-smith"
CFG = yaml.safe_load((ROOT / "manifests" / "DA.yaml").read_text(encoding="utf-8"))["english"]["primary"]
PROSE = stage1_archive._load_prose(CFG)
FLAT = {b: re.sub(r"\s+", " ", " ".join(t for (bk, _), t in sorted(PROSE.items()) if bk == b)) for b in (1, 2, 3)}


def test_the_two_readings_john_kept():
    # 419a15: the print's own words. 411b14: the print has "rôle"; the site keeps "role".
    assert FLAT[2].count("extending continuously from the object of the organ,") == 1
    assert "the object to the organ" not in FLAT[2]
    assert FLAT[1].count("What is the separate role of each in relation to the body?") == 1
    assert "rôle" not in FLAT[1]


def test_verse_and_paragraphs_break_where_the_print_breaks():
    paras = stage1_archive._load_paragraphs(CFG, PROSE)
    opens = [PROSE[k][i:i + 40] for k, t in PROSE.items()
             for i in {m.end() for m in re.finditer("\n", t)} | {e["offset"] for e in paras.get(k, [])}]
    for line in ("For 'tis by Earth we see Earth,", "By Ether Ether divine,", "By Love Love, and Hate",
                 "In the same way Plato", "The kindly Earth", "Won of clear Water", "And four of Fire;",
                 "Nothing, therefore, will", "Such are the traditional opinions", "Certain thinkers say",
                 "We have now given an answer", "But is not this impossible?"):
        assert sum(o.startswith(line) for o in opens) == 1, line


def test_every_italic_is_found_on_its_words():
    spans = stage1_italics.load(CFG, PROSE)
    got = [PROSE[k][a:b] for k in sorted(spans) for a, b in spans[k]]
    assert len(got) == 240
    # Whole words: the reader's search marks sit inside the italics, never across an edge.
    for k, ss in spans.items():
        for a, b in ss:
            assert re.match(r"\b\w.*\w\b$|\b\w\b$", PROSE[k][a:b]), PROSE[k][a:b]
            assert not PROSE[k][a - 1].isalnum() and not PROSE[k][b].isalnum()
    assert got[:3] == ["is", "summa genera", "is"] and got[-1] == "has"


def test_a_source_edit_that_moves_the_words_stops_the_build():
    moved = dict(PROSE)
    moved[(1, 1)] = "X" + moved[(1, 1)]
    with pytest.raises(ValueError, match="not at offset"):
        stage1_italics.load(CFG, moved)


def _english(text_1: str, text_2: str) -> dict:
    return {"chunks": [
        {"book": 1, "column": "1a", "text": text_1, "markers": [{"kind": "section", "n": "1", "offset": 0}]},
        {"book": 1, "column": "1b", "text": text_2, "markers": [{"kind": "section", "n": "2", "offset": len(text_2) - 8}]},
    ]}


def test_italics_follow_the_words_across_columns_and_chapters(monkeypatch):
    prose = {(1, 1): "One two three.\nFour five six.", (1, 2): "New one."}
    monkeypatch.setattr(stage1_italics, "load", lambda cfg, p: {(1, 1): [(4, 7), (20, 24)], (1, 2): [(4, 7)]})
    e = _english("One two three.", "Four five six. New one.")
    stage1_italics.attach(e, {"dir": "x"}, prose)
    assert [[c["text"][a:b] for a, b in c["italics"]] for c in e["chunks"]] == [["two"], ["five", "one"]]


def test_an_italic_across_a_column_break_is_refused(monkeypatch):
    prose = {(1, 1): "One two three.\nFour five six.", (1, 2): "New one."}
    monkeypatch.setattr(stage1_italics, "load", lambda cfg, p: {(1, 1): [(8, 19)]})
    with pytest.raises(ValueError, match="across a column break"):
        stage1_italics.attach(_english("One two three.", "Four five six. New one."), {"dir": "x"}, prose)


# John's rules place them, not the print's margin (docs/english-sweep/da-smith/bekker-audit)
@pytest.mark.parametrize("ref, words", [
    ("405b15", "like, they say, is known"), ("411a20", "If the air sucked in"), ("412a3", "Let the foregoing suffice"),
    ("419a35", "I say 'in water' because"), ("429b25", "For interaction between two"), ("430a15", "while there is another"),
    ("404b25", "are by him expressly identified")])
def test_bekker_numbers_stand_where_the_line_begins(ref, words):
    at = {str(e["bekker"]): e["at"] for e in yaml.safe_load((SRC / "anchors.yaml").read_text(encoding="utf-8"))}
    assert at[ref].startswith(words)
    assert CFG["anchor_cuts"] is True


def test_every_bekker_number_is_found_once_and_in_order():
    refs, last = [], (0, 0, -1)
    for e in yaml.safe_load((SRC / "anchors.yaml").read_text(encoding="utf-8")):
        rx = re.compile(r"\s+".join(re.escape(w) for w in e["at"].split()))
        hits = [(*k, m.start()) for k, t in PROSE.items() for m in rx.finditer(t)]
        assert len(hits) == 1, e["bekker"]
        assert hits[0] > last, f"{e['bekker']} stands before the number ahead of it"
        last = hits[0]
        refs.append(str(e["bekker"]))
    assert len(refs) == len(set(refs)) == 489


def test_level_columns_count_smiths_words_as_they_now_stand():
    # pipeline/data/level ties Greek words to Smith's by their place in the chapter; a
    # dash that was a hyphen makes two words of one. docs/english-sweep/da-smith/level.py moves them.
    files = sorted((ROOT / "pipeline" / "data" / "level" / "DA").glob("book-*.json"))
    if not files:
        pytest.skip("no level data in this checkout")
    fold = lambda w: w.lower().replace("’", "'")
    off = []
    for book, path in enumerate(files, 1):
        rows = json.loads(path.read_text(encoding="utf-8"))["t"]["english"]["a"]
        assert rows
        for column, line, _, chapter, place, word in rows:
            words = re.findall(r"[A-Za-z’'-]+", PROSE[(book, int(chapter))])
            if place >= len(words) or fold(words[place]) != fold(word):
                off.append(f"{column}{line} {word}")
    assert not off, f"run docs/english-sweep/da-smith/level.py: {len(off)} words, {off[:5]}"
