"""`anchors` with `anchor_cuts: true` on a Perseus text (Freese's Rhetoric,
Rackham's Ethics), whose columns and numbers otherwise come from its own page
and line milestones. The Rhetoric's places are a few from its audit, used as
test data only; the live manifests ask for none.
"""

from __future__ import annotations

import copy
import json

import pytest
import yaml

from aristotle_pipeline import stage1_chapters, stage1_english, stage1_greek
from aristotle_pipeline.config import Manifest

PLACES = {
    "1354a1": "Rhetoric is a counterpart of Dialectic; for both",
    "1354a5": "a certain point, endeavor to criticize or uphold",
    "1354a10": "chance; and such an examination all would at",
}


def _load(work):
    manifest = Manifest.for_work(work, public=True)
    spine = stage1_greek.parse_spine(stage1_greek.spine_source(manifest), manifest)
    c = manifest.data["chapters"]
    chapters = stage1_chapters.extract_chapters_grc(
        spine, c["grc_tei"], c.get("chapter_subtype", "chapter"), c.get("book_subtype", "book"),
        c.get("chapter_marker", "div"))
    return manifest, spine, chapters


@pytest.fixture(scope="module")
def rhet():
    return _load("Rhet")


def _write(tmp_path, entries):
    path = tmp_path / "anchors.yaml"          # absolute, so it wins over SOURCES_DIR
    path.write_text(yaml.safe_dump([e if isinstance(e, dict) else {"bekker": e[0], "at": e[1]}
                                    for e in entries]), encoding="utf-8")
    return str(path)


def _build(work, tmp_path, entries, monkeypatch, **more):
    """(plain, cut): the English as it is built now, and with the entries."""
    manifest, spine, chapters = work
    monkeypatch.setattr(stage1_english, "BUILD_DIR", tmp_path)
    out = []
    for primary in (None, {"id": "x", "anchors": _write(tmp_path, entries), "anchor_cuts": True, **more}):
        m = copy.deepcopy(manifest)
        m.data["english"] = {"primary": primary} if primary else {}
        path, _ = stage1_english.run(m, spine, copy.deepcopy(chapters))
        out.append(json.loads(path.read_text(encoding="utf-8")))
    return out


def _held(english):
    """{book: (letters, notes, breaks, sections)}, each at its count of letters."""
    out = {}
    for c in english["chunks"]:
        letters, notes, breaks, heads = out.setdefault(c["book"], ([], [], set(), set()))
        at = lambda off: len(letters) + len("".join(c["text"][:off].split()))
        notes += [(at(n["offset"]), n["text"]) for n in c["notes"]]
        if c.get("paraStart"):
            breaks.add(len(letters))
        for m in c["markers"]:
            (breaks if m["kind"] == "paragraph" else heads).add(
                at(m["offset"]) if m["kind"] == "paragraph" else (at(m["offset"]), m["kind"], m["n"]))
        letters += "".join(c["text"].split())
    return out


def _middle(chunk, words=12):
    """A phrase from the middle of a chunk's text, found once in it."""
    parts = chunk["text"].split()
    at = len(parts) // 2
    return " ".join(parts[at:at + words])


@pytest.mark.parametrize("work", ["Rhet", "EN"])
def test_a_break_moves_and_nothing_is_lost(work, tmp_path, monkeypatch):
    """Break every third column a few words late, so that words, notes and
    paragraph starts pass from it to the column before."""
    loaded = _load(work)
    entries, ids = [], []
    manifest, spine, chapters = loaded
    plain = stage1_english.parse_english(manifest.perseus_eng(), manifest)
    heads = {(c["book"], c["column"]) for c in chapters}
    whole = {b: " ".join(" ".join(c["text"].split()) for c in plain["chunks"] if c["book"] == b)
             for b in {c["book"] for c in plain["chunks"]}}
    for prev, c in list(zip(plain["chunks"], plain["chunks"][1:]))[::3]:
        if prev["book"] != c["book"] or {(c["book"], c["column"])} & heads:
            continue
        at = " ".join(c["text"].split()[40:50])
        if sum(t.count(at) for t in whole.values()) == 1:
            entries.append((f"{c['column']}1", at))
            ids.append(c["id"])
    assert len(entries) > 15
    before, after = _build(loaded, tmp_path, entries, monkeypatch)
    assert _held(before) == _held(after)
    assert any(c["notes"] for c in after["chunks"])
    text = {c["id"]: " ".join(c["text"].split()) for c in after["chunks"]}
    assert all(text[i].startswith(at) for i, (_, at) in zip(ids, entries))
    moved = {ref[:-1] for ref, _ in entries}
    was = {c["id"]: c["text"] for c in before["chunks"]}
    kept = [c for i, c in enumerate(after["chunks"][:-1])
            if c["column"] not in moved and after["chunks"][i + 1]["column"] not in moved]
    assert kept and all(c["text"] == was[c["id"]] for c in kept)      # no entry: the Perseus page mark


def test_numbers_stand_on_their_words(rhet, tmp_path, monkeypatch):
    _, after = _build(rhet, tmp_path, PLACES.items(), monkeypatch)
    first = after["chunks"][0]
    real = {f"1354a{t['n']}": first["text"][t["offset"]:] for t in first["bekker"] if t["real"]}
    assert real.keys() == PLACES.keys()       # and none of the file's own milestones
    assert all(real[ref].startswith(at) for ref, at in PLACES.items())


def test_an_entry_without_a_number_only_breaks(rhet, tmp_path, monkeypatch):
    before, _ = _build(rhet, tmp_path, PLACES.items(), monkeypatch)
    at = _middle(before["chunks"][1])
    _, after = _build(rhet, tmp_path, [*PLACES.items(), {"bekker": "1354b7", "at": at, "cut": True, "number": False}],
                      monkeypatch)
    assert after["chunks"][1]["column"] == "1354b" and after["chunks"][1]["text"].startswith(at)
    assert 7 not in [t["n"] for t in after["chunks"][1]["bekker"]]


def test_a_number_in_another_columns_english_is_reported(rhet, tmp_path, monkeypatch, capsys):
    before, _ = _build(rhet, tmp_path, PLACES.items(), monkeypatch)
    _build(rhet, tmp_path, [*PLACES.items(), ("1355a5", _middle(before["chunks"][1]))], monkeypatch)
    assert "1 outside their column: ['1355a5']" in capsys.readouterr().out


@pytest.mark.parametrize("fault, says", [
    ("twice", "not found exactly once"), ("absent", "not found exactly once"), ("order", "do not follow each other"),
    ("start", "do not follow each other"), ("greek", "the Greek has no 1420b in book 3"),
    ("heading", "chapters away from their column: .*1355b"),
])
def test_a_bad_entry_stops_the_build(rhet, tmp_path, monkeypatch, fault, says):
    before, _ = _build(rhet, tmp_path, PLACES.items(), monkeypatch)
    by = {c["id"]: c for c in before["chunks"]}
    late = " ".join(by["1:1355b"]["text"].split()[-8:])
    entry = {"twice": ("1354b1", "of the"), "absent": ("1354b1", "no such words here"),
             "order": ("1355a1", _middle(by["1:1354a"])), "start": ("1354a1", _middle(by["1:1354a"])),
             "greek": ("1420b1", " ".join(before["chunks"][-1]["text"].split()[-7:])),
             "heading": ("1355b1", late)}[fault]
    with pytest.raises(ValueError, match=says):
        _build(rhet, tmp_path, [entry], monkeypatch)


@pytest.mark.parametrize("more", [{"anchor_cuts": False}, {"moved_lines": [{"column": "1354a", "from": 1, "to": 1, "before": 5}]}])
def test_what_this_path_does_not_read_stops_the_build(rhet, tmp_path, monkeypatch, more):
    with pytest.raises(ValueError, match="a Perseus primary takes"):
        _build(rhet, tmp_path, PLACES.items(), monkeypatch, **more)
