"""An anchor's whole phrase, found in any piece of its column, wins over a prefix match in an earlier piece.

Both resolvers searched a column's pieces in order and, within each, fell back to the phrase's first 8, 6, 5, then 4
words. So when an earlier piece held only the phrase's first four words, the tick landed there, out of line order
(NE Peters 1145b35 sat between lines 10 and 15, in the previous chapter's piece).
"""

from __future__ import annotations

from aristotle_pipeline import stage1_archive

PHRASE = "alpha beta gamma delta two"
FIRST = "Once alpha beta gamma delta one, and more words here."
SECOND = "Then alpha beta gamma delta two follows."


def _anchors(tmp_path, monkeypatch):
    (tmp_path / "a.yaml").write_text(f'- bekker: "1a5"\n  at: "{PHRASE}"\n', encoding="utf-8")
    monkeypatch.setattr(stage1_archive, "SOURCES_DIR", tmp_path)


def test_overlay_tick_goes_to_the_piece_with_the_whole_phrase(tmp_path, monkeypatch):
    _anchors(tmp_path, monkeypatch)
    chunks = {"1:1a": [{"text": FIRST, "bekker": []}, {"text": SECOND, "bekker": []}]}
    stage1_archive._inject_real_ticks(chunks, "a.yaml", "t")
    first, second = chunks["1:1a"]
    assert first["bekker"] == []
    assert second["bekker"] == [{"n": 5, "offset": SECOND.index("alpha"), "real": True}]


def test_primary_tick_goes_to_the_chunk_with_the_whole_phrase(tmp_path, monkeypatch):
    _anchors(tmp_path, monkeypatch)
    chunks = [{"id": "1:1a", "book": 1, "column": "1a", "text": FIRST},
              {"id": "2:1a", "book": 2, "column": "1a", "text": SECOND}]
    line_ms = stage1_archive._resolve_anchors("a.yaml", chunks)
    assert line_ms == {"2:1a": [(5, SECOND.index("alpha"))]}


def test_a_prefix_still_places_a_phrase_found_whole_nowhere(tmp_path, monkeypatch):
    # the fallback stays for a phrase the cut split: only its first words are in the column
    _anchors(tmp_path, monkeypatch)
    chunks = {"1:1a": [{"text": FIRST, "bekker": []}]}
    stage1_archive._inject_real_ticks(chunks, "a.yaml", "t")
    assert chunks["1:1a"][0]["bekker"] == [{"n": 5, "offset": FIRST.index("alpha"), "real": True}]
