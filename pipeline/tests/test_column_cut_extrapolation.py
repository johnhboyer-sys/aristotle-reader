"""A column's English begins where its own ticks say line 1 falls.

build_chunks cuts a column at a proportional estimate snapped to a sentence end,
so the line-1 tick sat at a sentence break, up to several lines from the words
the column opens with. When the anchors file has real ticks for the column,
build_english now extrapolates back from them to line 1 (at the column's own
chars-per-line) and cuts at that word. No real ticks: the cut is unchanged.
"""

from __future__ import annotations

from types import SimpleNamespace

from aristotle_pipeline import stage1_archive

# 80 words of 6 chars, 4 per Bekker line; each column has 10 lines (40 words).
# A sentence ends every 24 words, so the sentence snap for the 1a|1b cut (word
# 40) lands at word 48: two lines late. Column 1b's English truly opens at w0041.
W = [f"w{i + 1:04d}" for i in range(80)]
SENT = " ".join(w + ("." if (i + 1) % 24 == 0 else "") for i, w in enumerate(W))
PROSE = f"<p>Part 1</p>\n<p>{SENT}</p>\n"


def _word(i):  # 0-based word index -> phrase of three words
    return " ".join(W[i:i + 3])


def _anchors(*pairs):
    return "".join(f'- bekker: "{ref}"\n  at: "{_word(i)}"\n' for ref, i in pairs)


def _spine():
    col = lambda c: {"id": f"1:{c}", "book": 1, "column": c,
                     "lines": [{"n": n, "text": "λόγος"} for n in range(1, 11)]}
    return {"segments": [col("1a"), col("1b")]}


def _build(tmp_path, monkeypatch, anchors, **flags):
    (tmp_path / "tst").mkdir()
    (tmp_path / "tst" / "book-01.html").write_text(PROSE, encoding="utf-8")
    (tmp_path / "tst" / "anchors.yaml").write_text(anchors, encoding="utf-8")
    monkeypatch.setattr(stage1_archive, "SOURCES_DIR", tmp_path)
    cfg = {"id": "tst", "name": "Test", "dir": "tst", "books": 1, "chapter_marker": "part",
           "anchors": "tst/anchors.yaml", **flags}
    chapters = [{"book": 1, "chapter": "1", "column": "1a", "line": 1}]
    eng = stage1_archive.build_english(SimpleNamespace(work_id="TST"), _spine(), chapters, cfg)
    return {c["column"]: c for c in eng["chunks"]}


def test_cut_lands_at_the_extrapolated_word_not_the_sentence_end(tmp_path, monkeypatch):
    # 1b5 at w0057, 1b10 at w0077: 24 chars a line, so line 1 is w0041.
    chunks = _build(tmp_path, monkeypatch, _anchors(("1b5", 56), ("1b10", 76)))
    assert chunks["1b"]["text"].startswith("w0041 ")
    assert chunks["1a"]["text"].endswith("w0040")
    t1 = chunks["1b"]["bekker"][0]
    assert (t1["n"], t1["offset"]) == (1, 0)


def test_explicit_line_one_anchor_still_wins(tmp_path, monkeypatch):
    chunks = _build(tmp_path, monkeypatch,
                    _anchors(("1b1", 43), ("1b5", 56), ("1b10", 76)), anchor_cuts=True)
    assert chunks["1b"]["text"].startswith("w0044 ")


def test_a_column_without_real_ticks_is_unchanged(tmp_path, monkeypatch):
    # Only the first column has ticks: 1b is all interpolated, so the sentence snap stands.
    chunks = _build(tmp_path, monkeypatch, _anchors(("1a5", 16), ("1a10", 36)))
    assert chunks["1b"]["text"].startswith("w0049 ")
