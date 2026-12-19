"""NE Ross: an anchors file's phrases override the gloss map's offsets for the lines they name.

The rules (docs/level-columns/bekker-tick-rules.md) place Ross's ticks as phrases, like every other translation.
Ross's ticks come from the gloss aligner's map, so the phrases are laid over that map before the chunks are cut.
"""

from __future__ import annotations

from aristotle_pipeline import stage1_ross

TEXT = "Alpha beta gamma delta epsilon. Zeta eta theta iota kappa lambda. Mu nu xi omicron pi."


def _map():
    return {"1:1": {"anchors": [{"citation": "1a1", "offset": 0, "confidence": "certain"},
                                {"citation": "1a5", "offset": 6, "confidence": "reliable"}]}}


def _file(tmp_path, monkeypatch, body):
    (tmp_path / "a.yaml").write_text(body, encoding="utf-8")
    monkeypatch.setattr(stage1_ross, "SOURCES_DIR", tmp_path)


def test_phrase_moves_a_line_and_adds_one(tmp_path, monkeypatch):
    _file(tmp_path, monkeypatch, '- bekker: "1a5"\n  at: "Zeta eta theta"\n- bekker: "1a10"\n  at: "Mu nu xi"\n')
    out = stage1_ross._apply_anchor_phrases(_map(), "a.yaml", {(1, 1): TEXT})
    got = {a["citation"]: (a["offset"], a["confidence"]) for a in out["1:1"]["anchors"]}
    assert got == {"1a1": (0, "certain"), "1a5": (TEXT.index("Zeta"), "certain"),
                   "1a10": (TEXT.index("Mu"), "certain")}
    assert [a["offset"] for a in out["1:1"]["anchors"]] == sorted(a["offset"] for a in out["1:1"]["anchors"])


def test_cut_flag_carries_over(tmp_path, monkeypatch):
    _file(tmp_path, monkeypatch, '- bekker: "1a5"\n  at: "Zeta eta theta"\n  cut: true\n')
    out = stage1_ross._apply_anchor_phrases(_map(), "a.yaml", {(1, 1): TEXT})
    assert next(a for a in out["1:1"]["anchors"] if a["citation"] == "1a5")["cut"] is True


def test_phrase_not_found_once_raises(tmp_path, monkeypatch):
    # a phrase that resolves nowhere, or twice, is a bad anchors file: fail the build, don't keep the map silently
    _file(tmp_path, monkeypatch, '- bekker: "1a5"\n  at: "no such words here"\n')
    try:
        stage1_ross._apply_anchor_phrases(_map(), "a.yaml", {(1, 1): TEXT})
    except ValueError as e:
        assert "1a5" in str(e)
    else:
        raise AssertionError("an unresolved phrase must raise")


def test_input_map_is_not_changed(tmp_path, monkeypatch):
    _file(tmp_path, monkeypatch, '- bekker: "1a5"\n  at: "Zeta eta theta"\n')
    m = _map()
    stage1_ross._apply_anchor_phrases(m, "a.yaml", {(1, 1): TEXT})
    assert m == _map()
