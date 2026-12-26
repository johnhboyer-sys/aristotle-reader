"""A column break in the English of the chapter before the one our Greek has there.

Six places from the audits, used as test data only: Platt's Generation of
Animals, Ogle's Parts of Animals, Thompson's History of Animals and Solomon's
Eudemian Ethics. In three (GA 716a1, 722a1, HA 511b1) our Greek opens the next
chapter in the column's first line, and the last words of the chapter before
belong to that line: `anchor_cuts` breaks the column there and the heading
follows. In two (755b1, 673b1) the translator opens the chapter a column later
than our Greek; the lines before his heading are declared `into` the column
before, at its end. In the last (EE 1241a1) he opens the chapter on the
column's first word: `cut: true` breaks it there. The manifests' own flags are
set aside, so each case says for itself what it needs.

On 2026-12-24 our Greek openings at five of the six were moved to where the
translators have them (docs/english-sweep/chapter-breaks/), so the site no
longer needs these breaks. The cases build with the openings that stood before,
because another work can still need them; `MOVED` names what is set back.
"""

from __future__ import annotations

import json

import pytest
import yaml

from aristotle_pipeline import stage1_archive, stage1_chapters, stage1_greek, stage7_emit
from aristotle_pipeline.config import REPO_ROOT, Manifest

BREAK = {"cut": True, "number": False}
GA = [{"bekker": "716a1", "at": "Plants, however, must be investigated separately."},
      {"bekker": "722a1", "at": "from all the body."},
      {"bekker": "755a36", "at": "So much for the growth of such eggs"},
      {"bekker": "755b1", "at": "its reason."},
      {"bekker": "755b2", "at": "A proof that these fish also are oviparous", **BREAK}]
PA = [{"bekker": "673a32", "at": "The purposes, then, for which the viscera"},
      {"bekker": "673b1", "at": "it is of this, solidified and coagulated"},
      {"bekker": "673b4", "at": "The viscera are enclosed each in a membrane", **BREAK}]
GA_MOVE = {"column": "755b", "from": 1, "to": 1, "into": "755a"}
PA_MOVE = {"column": "673b", "from": 1, "to": 3, "into": "673a"}
OFF = {"anchor_cuts": False, "moved_lines": []}


MOVED = "docs/english-sweep/chapter-breaks/proposed-changes.json"


def _before(work, extra):
    """The manifest's extra openings without the ones the 2026-12-24 change added."""
    changes = json.loads((REPO_ROOT / MOVED).read_text(encoding="utf-8"))["changes"]
    gone = {(c["book"], c["chapter"]) for c in changes if c["work"] == work and c["change"] == "greek start"}
    return [e for e in extra or [] if (e["book"], str(e["n"])) not in gone] or None


def _load(work, before=True):
    manifest = Manifest.for_work(work, public=True)
    spine = stage1_greek.parse_spine(stage1_greek.spine_source(manifest), manifest)
    c = manifest.data["chapters"]
    chapters = stage1_chapters.extract_chapters_grc(
        spine, c["grc_tei"], c.get("chapter_subtype", "chapter"), c.get("book_subtype", "book"),
        c.get("chapter_marker", "div"), c.get("grc_book"),
        _before(work, c.get("extra")) if before else c.get("extra"), c.get("skip"))
    return manifest, spine, chapters


@pytest.fixture(scope="module")
def works():
    return {w: _load(w) for w in ("GA", "PA", "HA", "EE")}


def _build(works, tmp_path, work, entries, **flags):
    manifest, spine, chapters = works[work]
    path = tmp_path / "anchors.yaml"
    path.write_text(yaml.safe_dump(entries), encoding="utf-8")
    cfg = {**manifest.data["english"]["primary"], **OFF, "anchors": str(path), **flags}
    eng = stage1_archive.build_english(manifest, spine, chapters, cfg)
    prose = stage1_archive._load_prose(cfg)
    assert " ".join(c["text"] for c in eng["chunks"]).split() \
        == " ".join(prose[k] for k in sorted(prose)).split()        # no word lost, doubled or moved
    return {c["column"]: c for c in eng["chunks"]}


def _heading(chunk, n):
    [off] = [m["offset"] for m in chunk["markers"] if m["kind"] == "section" and m["n"] == n]
    return chunk["text"][:off], chunk["text"][off:]


def test_history_of_animals_511b1(works, tmp_path):
    chunks = _build(works, tmp_path, "HA", [{"bekker": "511b1", "at": "both parts external and parts internal"}],
                    anchor_cuts=True)
    head, tail = _heading(chunks["511b"], "2")
    assert head.startswith("both parts external and parts internal") and tail.startswith("In sanguineous animals")
    assert chunks["511b"]["bekker"][0] == {"n": 1, "offset": 0, "real": True}


def test_eudemian_ethics_1241a1_breaks_on_the_chapters_first_word(works, tmp_path):
    entries = [{"bekker": "1240b38", "at": "The various senses then of loving"},
               {"bekker": "1241a1", "at": "It is appropriate to the inquiry", "cut": True}]
    chunks = _build(works, tmp_path, "EE", entries, anchor_cuts=True)
    head, tail = _heading(chunks["1240b"], "7")
    assert "The various senses then of loving" in head and not tail
    assert chunks["1241a"]["text"].startswith("It is appropriate to the inquiry")
    assert chunks["1241a"]["bekker"][0] == {"n": 1, "offset": 0, "real": True}
    assert chunks["1240b"]["bekker"][-1]["n"] == 38


@pytest.mark.parametrize("column, chapter, before, after", [
    ("716a", "2", "Plants, however, must be investigated separately.", "Of the generation of animals"),
    ("722a", "18", "from all the body.", "On examining the question"),
])
def test_the_chapter_before_keeps_its_last_words_in_the_new_column(works, tmp_path, column, chapter, before, after):
    chunks = _build(works, tmp_path, "GA", GA, anchor_cuts=True, moved_lines=[GA_MOVE])
    head, tail = _heading(chunks[column], chapter)
    assert head.strip() == before and tail.startswith(after)
    assert chunks[column]["bekker"][0] == {"n": 1, "offset": 0, "real": True}


@pytest.mark.parametrize("work, entries, move, host, home, chapter, moved, before, after", [
    ("GA", GA, GA_MOVE, "755a", "755b", "5", "its reason.", "its reason.", "A proof that these fish"),
    ("PA", PA, PA_MOVE, "673a", "673b", "11", "it is of this, solidified", "differ from other parts.",
     "The viscera are enclosed"),
])
def test_a_chapter_the_translator_opens_a_column_later(
        works, tmp_path, work, entries, move, host, home, chapter, moved, before, after):
    chunks = _build(works, tmp_path, work, entries, anchor_cuts=True, moved_lines=[move])
    head, tail = _heading(chunks[host], chapter)
    assert head.strip().endswith(before) and not tail          # the heading ends the column
    assert chunks[host]["markers"][-1]["later"] is True
    assert chunks[home]["text"].startswith(after)
    last = chunks[host]["bekker"][-1]
    assert (last["n"], last["column"]) == (1, home)
    assert chunks[host]["text"][last["offset"]:].startswith(moved)
    assert 1 not in [t["n"] for t in chunks[home]["bekker"]]


def test_such_a_break_undeclared_still_stops_the_build(works, tmp_path):
    entries = [e for e in GA if e["bekker"] != "755b2"]
    with pytest.raises(ValueError, match="755b1.*did not become column breaks"):
        _build(works, tmp_path, "GA", entries, anchor_cuts=True)


def test_the_flag_off_changes_nothing(works, tmp_path):
    manifest, spine, chapters = works["GA"]
    cfg = {**manifest.data["english"]["primary"], **OFF}
    live = stage1_archive.build_english(manifest, spine, chapters, cfg)
    off = _build(works, tmp_path, "GA", GA)
    assert {c: k["text"] for c, k in off.items()} == {k["column"]: k["text"] for k in live["chunks"]}


def test_the_chapter_spans_stay_the_greeks(works):
    def spans(loaded):
        _, spine, chapters = loaded
        s = stage7_emit.chapter_ranges(spine, chapters)
        return s[1, "2"], s[1, "18"], s[3, "5"]
    assert spans(works["GA"]) == ("716a1–716b12", "722a1–726a27", "755a36–756b12")
    assert spans(_load("GA", before=False)) == ("716a2–716b12", "722a1–726a27", "755b1–756b12")
