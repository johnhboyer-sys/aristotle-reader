"""`chapters.extra` can take the place of a chapter the grc TEI has, mid-line.

Ethics VI.2: the Perseus TEI opens it at 1138b35, where Bywater prints Bekker's
chapter number; by Bywater's own numbers, which every other chapter follows, it
opens at 1139a17, "Τρία δή ἐστιν" (docs/english-sweep/en-vi2-start/).
"""

from __future__ import annotations

import pytest

from aristotle_pipeline import stage1_chapters, stage1_greek
from aristotle_pipeline.config import Manifest


@pytest.fixture(scope="module")
def en():
    m = Manifest.for_work("EN", public=True)
    return m.data["chapters"], stage1_greek.parse_spine(stage1_greek.spine_source(m), m)


def _chapters(en, extra):
    c, spine = en
    return stage1_chapters.extract_chapters_grc(
        spine, c["grc_tei"], c["chapter_subtype"], extra=extra)


def _starts(chapters):
    return {(c["book"], c["chapter"]): (c["column"], c["line"], c["wordIndex"], c.get("wordAnchor"))
            for c in chapters}


def test_vi_2_moves_and_no_other_chapter_does(en):
    before, after = _chapters(en, None), _chapters(en, en[0]["extra"])
    b, a = _starts(before), _starts(after)
    assert b[6, "2"] == ("1138b", "35", 0, True)
    assert a[6, "2"] == ("1139a", "17", 6, True)
    assert len(before) == len(after) == 116
    assert {k: v for k, v in b.items() if k != (6, "2")} == {k: v for k, v in a.items() if k != (6, "2")}
    assert [(c["book"], c["chapter"], c["bookstart"]) for c in before] == \
           [(c["book"], c["chapter"], c["bookstart"]) for c in after]


def test_the_word_is_the_one_meant(en):
    line = next(l for s in en[1]["segments"] if s["column"] == "1139a" for l in s["lines"] if l["n"] == 17)
    assert line["text"].split()[6:8] == ["Τρία", "δή"]


@pytest.mark.parametrize("word", [40, -1, "Τρία"])
def test_a_word_the_line_does_not_have_stops_the_build(en, word):
    with pytest.raises(ValueError, match="1139a17"):
        _chapters(en, [{"book": 6, "n": 2, "bekker": "1139a17", "word": word}])
