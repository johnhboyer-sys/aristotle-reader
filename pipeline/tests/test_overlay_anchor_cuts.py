"""An overlay translation (secondary, third, or `overlays:`) with `anchor_cuts: true` cuts its columns at its
`{column}}1` anchors, as a primary does.

Without it, build_overlay cut each column at a proportional estimate snapped to a sentence end, and a line-1 phrase
that fell before that cut was pinned to the end of its own column: the tick for line 1 sat at the column's last
sentence. The Bekker rules (docs/level-columns/bekker-tick-rules.md) place line 1 by the word links, often before the
estimate, so the overlays need the cut to follow the anchor.
"""

from __future__ import annotations

from aristotle_pipeline import stage1_archive

# 80 words, a sentence end every 24 words, two columns of 10 lines (as test_column_cut_extrapolation).
W = [f"w{i + 1:04d}" for i in range(80)]
SENT = " ".join(w + ("." if (i + 1) % 24 == 0 else "") for i, w in enumerate(W))
PROSE = f"<p>Part 1</p>\n<p>{SENT}</p>\n"


def _anchors(*pairs):
    return "".join(f'- bekker: "{ref}"\n  at: "{" ".join(W[i:i + 3])}"\n' for ref, i in pairs)


def _spine():
    col = lambda c: {"id": f"1:{c}", "book": 1, "column": c,
                     "lines": [{"n": n, "text": "λόγος"} for n in range(1, 11)]}
    return {"segments": [col("1a"), col("1b")]}


def _overlay(tmp_path, monkeypatch, anchors, **flags):
    (tmp_path / "tst").mkdir()
    (tmp_path / "tst" / "book-01.html").write_text(PROSE, encoding="utf-8")
    (tmp_path / "tst" / "anchors.yaml").write_text(anchors, encoding="utf-8")
    monkeypatch.setattr(stage1_archive, "SOURCES_DIR", tmp_path)
    cfg = {"id": "tst", "name": "Test", "model": "archive", "dir": "tst", "books": 1,
           "chapter_marker": "part", "anchors": "tst/anchors.yaml", **flags}
    chapters = [{"book": 1, "chapter": "1", "column": "1a", "line": 1}]
    out = stage1_archive.build_overlay(_spine(), chapters, cfg, "TST")
    return {sid: " ".join(p["text"] for p in ps) for sid, ps in out.items()}, out


ANCH = _anchors(("1a5", 16), ("1b1", 43), ("1b5", 56))


def test_anchor_cuts_cut_the_overlay_column_at_its_line_one_phrase(tmp_path, monkeypatch):
    text, out = _overlay(tmp_path, monkeypatch, ANCH, anchor_cuts=True)
    assert text["1:1b"].startswith("w0044 ")
    assert text["1:1a"].rstrip().endswith("w0043")
    t1 = [t for p in out["1:1b"] for t in p["bekker"] if t["n"] == 1]
    assert [(t["offset"], t["real"]) for t in t1] == [(0, True)]


def test_keep_unanchored_keeps_interpolated_ticks_for_lines_no_anchor_names(tmp_path, monkeypatch):
    # 1a has anchors for lines 5 only; lines 1 and 10 keep their interpolated ticks, in order around line 5's
    _, out = _overlay(tmp_path, monkeypatch, ANCH, anchor_cuts=True, keep_unanchored=True)
    ticks = sorted((t["n"], t["offset"], t["real"]) for p in out["1:1a"] for t in p["bekker"])
    assert [n for n, _, _ in ticks] == [1, 5, 10]
    assert [r for _, _, r in ticks] == [False, True, False]
    assert ticks[0][1] < ticks[1][1] < ticks[2][1]


def test_without_keep_unanchored_only_anchored_ticks_show(tmp_path, monkeypatch):
    _, out = _overlay(tmp_path, monkeypatch, ANCH, anchor_cuts=True)
    assert [t["n"] for p in out["1:1a"] for t in p["bekker"]] == [5]


def test_without_anchor_cuts_the_proportional_cut_stands(tmp_path, monkeypatch):
    # the old behaviour, kept for every overlay that does not ask: the cut snaps to the sentence end after w0048
    text, _ = _overlay(tmp_path, monkeypatch, ANCH)
    assert text["1:1b"].startswith("w0049 ")
