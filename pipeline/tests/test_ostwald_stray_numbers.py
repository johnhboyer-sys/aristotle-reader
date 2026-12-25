"""No margin number of the printed Ostwald stands inside a sentence.

The transcription carries the edition's Bekker numbers as words of their own, and
the parser takes them out as gutter marks. Eight were stuck to a note mark, a quote,
a dash or a bracket, so they printed in the text and their lines had no mark; one of
them was the page 1143b, which left the rest of VI.11 and VI.12 counted on 1143a.
Fixed in sources/ostwald/ostwald-ethics.md on 2026-12-24 by moving each number clear
of its word. No scan is free to read, so each was judged by its place in the count.
"""
import functools
import json
import re
from pathlib import Path

import pytest

from aristotle_pipeline import stage1_ostwald

ROOT = Path(__file__).parents[2]
SOURCE = ROOT / "sources" / "ostwald" / "ostwald-ethics.md"
NOTE = re.compile(r"\[\^[\w.]+\]")
# What a digit may be: an argument's number, (1) or (2*c*); a sum in V.4 and V.5; a
# reference to I. 7.
ALLOWED = re.compile(r"\(\d(?:\*[a-z]\*)?\)|\bby 2 \*x\*|\*b\*/(?:2|10)\b|\(I\. 7\)")
# (chapter, the line whose mark was lost, the words it was stuck to, as they stood)
STUCK = [
    ((2, 1), "1103a25", "fulfillment 25.[^49]"), ((5, 1), "1129a30", '"collarbone 30"'),
    ((5, 10), "1137a35", '"equitable 35"'), ((6, 11), "1143b1", "definitions 1143b[^284]"),
    ((7, 1), "1145a30", "person 30—it"), ((7, 3), "1146b20", "reaction 20⟩"),
    ((7, 4), "1148a10", 'suchand 10-such,"'), ((8, 1), "1155a35", 'together 35,"[^390]'),
]


@functools.cache
def parsed():
    return stage1_ostwald.parse_ostwald(SOURCE)


def strays(text):
    return re.findall(r".{0,20}\d+[ab]?.{0,10}", ALLOWED.sub("", NOTE.sub("", text)))


def test_no_margin_number_is_left_in_the_text():
    prose = parsed()[0]
    assert len(prose) == 116
    assert sum(len(ALLOWED.findall(NOTE.sub("", t))) for t in prose.values()) > 100
    found = {k: strays(t) for k, t in prose.items() if strays(t)}
    assert not found


@pytest.mark.parametrize("chapter,line,stuck", STUCK)
def test_the_check_sees_each_one_as_it_stood(chapter, line, stuck, tmp_path):
    md = tmp_path / "o.md"
    md.write_text(f"# BOOK I\n\n## 1. *T*\n\n1094a Words before {stuck} words after.\n", encoding="utf-8")
    assert strays(stage1_ostwald.parse_ostwald(md)[0][(1, 1)])


@pytest.mark.parametrize("chapter,line,stuck", STUCK)
def test_each_line_has_its_mark_again(chapter, line, stuck):
    marks = [a["citation"] for a in parsed()[1]["%d:%d" % chapter]["anchors"]]
    assert marks.count(line) == 1


def test_vi_11_and_12_count_on_from_1143b():
    key = stage1_ostwald._bekker_key
    marks = [a["citation"] for c in ("6:11", "6:12") for a in parsed()[1][c]["anchors"]]
    assert marks == sorted(marks, key=key)
    assert "1143b5" in marks and "1143b20" in marks


def test_the_level_columns_count_ostwalds_words_as_they_stand():
    # pipeline/data/level/EN ties Greek to English by the word's place in its chapter:
    # VI.11 lost a word ("b", from 1143b) and VII.4 two became one (such-and-such).
    # Only those two books: the reader counts the built columns, and in others a word
    # is cut in two where a column ends.
    words = {k: [w.lower().replace("’", "'") for w in re.findall(r"[A-Za-z’'-]+", NOTE.sub("", t))]
             for k, t in parsed()[0].items()}
    for book in (6, 7):
        path = ROOT / "pipeline" / "data" / "level" / "EN" / f"book-{book:02d}.json"
        rows = json.loads(path.read_text(encoding="utf-8"))["t"]["third"]["a"]
        assert rows
        off = [r for r in rows if words[(book, int(r[3]))][r[4]:r[4] + 1] != [r[5].lower().replace("’", "'")]]
        assert not off, f"book {book}: {len(off)}, {off[:3]}"
