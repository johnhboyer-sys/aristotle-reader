"""The Rhetoric's books begin where the standard editions begin them, and every
word of Freese and of Roberts reaches the built books.

Books II and III open mid-column (1377b16, 1403b6). Cut at 1378a16 and 1404a6, as
they once were, 227 and 382 words of Freese had no Greek to stand beside and were
dropped, tolerated by an allow-list. The books here are built the way the build
does it (stage 1, stage 3's tokens, stage 7's books) and compared with the two
sources, which are read by this file's own small readers and not the pipeline's.
"""
import copy
import html
import importlib
import json
import pkgutil
import re
from pathlib import Path

import pytest
from lxml import etree

import aristotle_pipeline
from aristotle_pipeline import __main__ as main
from aristotle_pipeline import config, stage3_tokenize, stage7_emit

ROOT = Path(__file__).parents[2]
FREESE = ROOT / "sources" / "tlg0086.tlg038.perseus-eng2.xml"
ROBERTS = ROOT / "sources" / "rhet-roberts"
OPENINGS = {
    1: ("1354a", 1, "Ἡ ῥητορική ἐστιν", "Rhetoric is a counterpart", "Rhetoric is the counterpart"),
    2: ("1377b", 16, "Ἐκ τίνων μὲν οὖν", "Such then are the materials", "We have now considered the materials"),
    3: ("1403b", 6, "Ἐπειδὴ τρία ἐστὶν", "There are three things which", "In making a speech one must"),
}
words = lambda t: re.findall(r"\w+", t)
reader_words = lambda t: [w.lower().replace("’", "'") for w in re.findall(r"[A-Za-z’'-]+", t)]


def build(tmp, books=None):
    """The Rhetoric's three books as emitted, under `tmp`."""
    manifest = copy.deepcopy(config.Manifest.for_work("Rhet"))
    if books:
        manifest.data["books"] = books
        manifest.data["english"].pop("primary", None)
        for flag in ("anchors", "anchor_cuts"):   # Roberts's numbers name the right columns and stop this build
            manifest.data["english"]["secondary"].pop(flag, None)
    with pytest.MonkeyPatch.context() as mp:
        for info in pkgutil.walk_packages(aristotle_pipeline.__path__, "aristotle_pipeline."):
            module = importlib.import_module(info.name)
            if hasattr(module, "BUILD_DIR"):
                mp.setattr(module, "BUILD_DIR", tmp)
        main._stage1(manifest)
    read = lambda name: json.loads((tmp / "stage1" / name).read_text(encoding="utf-8"))
    spine, english = read("greek_spine.json"), read("english_chunks.json")
    tokens = stage3_tokenize.tokenize(spine)[0]
    out = tmp / "out"
    out.mkdir()
    stage7_emit.emit_books(spine, tokens, english, stage7_emit.chapter_ranges(spine, english["chapters"]),
                           out, read("ross_chunks.json"))
    return {n: json.loads((out / f"book-0{n}.json").read_text(encoding="utf-8"))["segments"] for n in (1, 2, 3)}


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    return build(tmp_path_factory.mktemp("rhet"))


def freese_source():
    """{book: words}, notes and headings left out."""
    def text(el, out):
        if isinstance(el.tag, str) and etree.QName(el).localname not in ("note", "head"):
            out.append(el.text or "")
            for child in el:
                text(child, out)
                out.append(child.tail or "")
    books = {}
    for div in etree.parse(str(FREESE)).iter("{*}div"):
        if div.get("subtype") == "book":
            out = []
            text(div, out)
            books[int(div.get("n"))] = words(" ".join(out))
    return books


def roberts_source():
    """{(book, chapter): words}, from the archive's "Part N" headings."""
    parts = {}
    for book in (1, 2, 3):
        page = (ROBERTS / f"book-0{book}.html").read_text(encoding="utf-8")
        page = html.unescape(re.sub(r"<[^>]+>", " ", page))
        for part in re.split(r"(?m)^\s*Part (?=\d+\s*$)", page)[1:]:
            n, body = re.match(r"(\d+)\s*(.*)", part, re.S).groups()
            parts[(book, int(n))] = words(re.sub(r"(?s)\bTHE END\b.*|-{10,}.*", "", body))
    return parts


def freese_built(segments):
    return words(" ".join((s.get("english") or {}).get("text", "") for s in segments))


def roberts_built(books):
    out = {}
    for n, segments in books.items():
        for s in segments:
            for piece in s.get("ross") or []:
                out.setdefault((n, int(piece["chapter"])), []).extend(words(piece["text"]))
    return out


@pytest.mark.parametrize("book", (1, 2, 3))
def test_each_book_opens_at_its_first_line(built, book):
    column, line, greek, freese, roberts = OPENINGS[book]
    first = built[book][0]
    assert (first["column"], first["greek"][0]["n"]) == (column, line)
    assert first["greek"][0]["text"].startswith(greek)
    assert first["english"]["text"].startswith(freese)
    assert first["ross"][0]["text"].startswith(roberts)
    start = first["chapterStarts"][0]
    assert (start["chapter"], start["beforeLine"], start["engOffset"]) == ("1", line, 0)


def test_no_word_of_freese_is_missing_or_doubled(built):
    source = freese_source()
    assert {b: len(w) > 15000 for b, w in source.items()} == {1: True, 2: True, 3: True}
    for book, want in source.items():
        got = freese_built(built[book])
        assert len(got) == len(want), f"book {book}: {len(want)} words in the source, {len(got)} built"
        assert got == want


def test_no_word_of_roberts_is_missing_or_doubled(built):
    source, got = roberts_source(), roberts_built(built)
    assert len(source) == 60 and all(len(w) > 100 for w in source.values())
    assert got.keys() == source.keys()
    assert not [k for k in source if got[k] != source[k]]


def test_the_check_sees_the_old_boundaries_lose_freese(tmp_path):
    old = build(tmp_path, [{"n": 1, "start": "1354a1", "end": "1378a15"},
                           {"n": 2, "start": "1378a16", "end": "1404a5"},
                           {"n": 3, "start": "1404a6", "end": "1420a8"}])
    source = freese_source()
    lost = {b: len(source[b]) - len(freese_built(old[b])) for b in source}
    assert lost[1] == 0 and lost[2] > 200 and lost[3] > 350


def test_the_level_columns_name_words_that_stand_there(built):
    # pipeline/data/level/Rhet; docs/rhet-book-starts/level.py moved it with the books.
    for book, segments in built.items():
        size = {(s["column"], f"{g['n']}{g.get('sub', '')}"): len(g["tokens"]) for s in segments for g in s["greek"]}
        prose = {"english": {}, "secondary": {}}
        chapter = None
        for s in segments:
            text, at = (s.get("english") or {}).get("text", ""), 0
            for start in s.get("chapterStarts") or []:
                prose["english"].setdefault(chapter, []).extend(reader_words(text[at:start["engOffset"]]))
                at, chapter = start["engOffset"], start["chapter"]
            prose["english"].setdefault(chapter, []).extend(reader_words(text[at:]))
            for piece in s.get("ross") or []:
                prose["secondary"].setdefault(piece["chapter"], []).extend(reader_words(piece["text"]))
        level = json.loads((ROOT / "pipeline/data/level/Rhet" / f"book-0{book}.json").read_text(encoding="utf-8"))["t"]
        for slot in ("english", "secondary"):
            rows = level[slot]["a"]
            assert rows
            off = [f"{c}{n} {word}" for c, n, tok, ch, at, word in rows
                   if tok >= size.get((c, n), 0)
                   or prose[slot][ch][at:at + 1] != [word.lower().replace("’", "'")]]
            assert not off, f"book {book} {slot}: {len(off)}, {off[:5]}"
            assert rows[0][3] == "1" and f"{rows[0][0]}{rows[0][1]}" <= {1: "1354a2", 2: "1377b17", 3: "1403b7"}[book]
