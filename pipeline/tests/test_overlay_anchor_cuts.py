"""`anchor_cuts: true` on a second or third translation.

The primary's column breaks could already come from its anchors file
(test_anchor_cuts.py); an overlay ignored the flag, so an audited `{column}1`
had no effect in Wallace's De anima. The places below are a small part of his
audit's proposal, used as test data only.
"""

from __future__ import annotations

import pytest
import yaml

from aristotle_pipeline import stage1_archive, stage1_chapters, stage1_greek
from aristotle_pipeline.config import Manifest

PLACES = {
    "402b1": "small difference. Another question, we shall have to",
    "402b5": "Special care must be taken to discover whether",
    "402b10": "begin by investigating the whole soul or should",
    "412a5": "to determine what soul is, and what is",
    "412a10": "the form is perfect realization (a conception which",
    "412b1": "Organs however, we must remember, is a name",
    "412b5": "it would be that soul is the earlier",
    "413a1": "but it is in the sense in which",
    "413a5": "certain parts of it (if it naturally admit",
}


@pytest.fixture(scope="module")
def da():
    manifest = Manifest.for_work("DA", public=True)
    spine = stage1_greek.parse_spine(stage1_greek.spine_source(manifest), manifest)
    c = manifest.data["chapters"]
    chapters = stage1_chapters.extract_chapters_grc(
        spine, c["grc_tei"], c.get("chapter_subtype", "chapter"), c.get("book_subtype", "book"),
        c.get("chapter_marker", "div"), c.get("grc_book"), c.get("extra"), c.get("skip"))
    return spine, chapters, manifest.data["english"]["secondary"]


def _build(da, tmp_path, places, **flags):
    spine, chapters, cfg = da
    path = tmp_path / "anchors.yaml"      # absolute, so it wins over SOURCES_DIR
    path.write_text(yaml.safe_dump([{"bekker": b, "at": at} for b, at in places.items()]), encoding="utf-8")
    return stage1_archive.build_overlay(spine, chapters, {**cfg, "anchor_cuts": False, "anchors": str(path), **flags}, "DA")


def _on_their_words(chunks, places):
    """The places whose number stands on its phrase, in its own column."""
    out = set()
    for seg_id, pieces in chunks.items():
        for p in pieces:
            for t in p["bekker"]:
                ref = f"{seg_id.split(':')[1]}{t['n']}"
                if ref in places and " ".join(p["text"][t["offset"]:].split()).startswith(places[ref]):
                    out.add(ref)
    return out


def test_column_starts_and_numbers_stand_on_their_words(da, tmp_path):
    chunks = _build(da, tmp_path, PLACES, anchor_cuts=True)
    assert _on_their_words(chunks, PLACES) == set(PLACES)
    starts = [r for r in PLACES if r.endswith(("a1", "b1"))]
    assert len(starts) >= 3
    for ref in starts:
        [seg] = [s for s in chunks if s.endswith(":" + ref[:-1])]
        assert " ".join(chunks[seg][0]["text"].split()).startswith(PLACES[ref])


def test_without_the_flag_the_column_starts_do_not_take(da, tmp_path):
    chunks = _build(da, tmp_path, PLACES)
    assert _on_their_words(chunks, PLACES) != set(PLACES)


def test_no_word_is_lost_doubled_or_moved(da, tmp_path):
    spine, _, cfg = da
    chunks = _build(da, tmp_path, PLACES, anchor_cuts=True)
    built = " ".join(p["text"] for s in spine["segments"] for p in chunks.get(s["id"], [])).split()
    prose = stage1_archive._load_prose(cfg)
    assert built == " ".join(prose[k] for k in sorted(prose)).split() and len(built) > 30_000


@pytest.mark.parametrize("ref, at", [
    ("412b5", "words Wallace never wrote"),
    ("412b5", "the soul"),                     # many places
])
def test_a_phrase_not_there_exactly_once_stops_the_build(da, tmp_path, ref, at):
    with pytest.raises(ValueError, match=ref):
        _build(da, tmp_path, {**PLACES, ref: at}, anchor_cuts=True)


def test_a_break_in_the_wrong_chapter_stops_the_build(da, tmp_path):
    with pytest.raises(ValueError, match="402b1.*did not become column breaks"):
        _build(da, tmp_path, {**PLACES, "402b1": PLACES["412b1"], "412b1": PLACES["402b1"]}, anchor_cuts=True)


def test_a_number_in_another_columns_english_gets_no_tick(da, tmp_path, capsys):
    places = {**PLACES, "412a10": PLACES["402b5"], "402b5": PLACES["412a10"]}
    chunks = _build(da, tmp_path, places, anchor_cuts=True)
    assert "2 outside their column" in capsys.readouterr().out
    assert _on_their_words(chunks, places) == set(places) - {"412a10", "402b5"}


@pytest.mark.parametrize("cuts", [True, False])
def test_a_number_given_twice_is_refused(da, tmp_path, cuts):
    spine, chapters, cfg = da
    path = tmp_path / "anchors.yaml"
    entries = [{"bekker": b, "at": at} for b, at in PLACES.items()]
    twice = [*entries, {"bekker": "402b5", "at": PLACES["402b10"]}]
    path.write_text(yaml.safe_dump(twice), encoding="utf-8")
    cfg = {**cfg, "anchor_cuts": cuts, "anchors": str(path)}
    with pytest.raises(ValueError, match=r"numbered twice: \['402b5'\]"):
        stage1_archive.build_overlay(spine, chapters, cfg, "DA")
    # A break and a number may share a citation: only one of them prints.
    path.write_text(yaml.safe_dump([*entries, {"bekker": "402b5", "at": PLACES["402b10"], "number": False}]), encoding="utf-8")
    stage1_archive.build_overlay(spine, chapters, cfg, "DA")


def test_no_anchors_file_gives_a_number_twice():
    files = sorted(stage1_archive.SOURCES_DIR.glob("*/anchors*.yaml"))
    assert len(files) > 50
    for path in files:
        stage1_archive._no_number_twice(path.parent.name, yaml.safe_load(path.read_text(encoding="utf-8")) or [])
