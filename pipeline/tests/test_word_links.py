"""The word-link converter (aristotle_pipeline.word_links). The failing cases come first: each gate must
say no to the fault it is there for, and must fail when it examined nothing."""
import copy
import json

import pytest

from aristotle_pipeline import word_links as wl


def book(pieces, greek=None):
    """Segments with one Greek line each; pieces[i] = [(chapter, text), ...] of segment i's Ostwald."""
    greek = greek or [["Πᾶσα", "τέχνη"], ["καὶ", "πρᾶξις"]]
    return {"segments": [
        {"id": f"1:{col}", "column": col,
         "greek": [{"n": 1, "text": " ".join(g), "tokens": [{"t": t, "o": 0, "k": ""} for t in g]}],
         "third": [{"chapter": c, "text": t, "cont": False, "bekker": [{"n": 1, "offset": 0, "real": True}]} for c, t in p]}
        for col, g, p in zip(("1094a", "1094b"), greek, pieces)]}


BOOK = book([[("1", "Every art[^1.1] or craft,")], [("1", " and action.")]])
#             0     1        2  3                       4   5
SOURCE = {"v": 1, "work": "EN", "translation": "ostwald", "groups": [{
    "book": 1, "chapters": ["1"], "by": "merged",
    "greek": "1094a1.0=Πᾶσα 1094a1.1=τέχνη 1094b1.0=καὶ 1094b1.1=πρᾶξις",
    "words": "".join(wl.word_hash(w) for w in ["Every", "art", "or", "craft", "and", "action"]),
    "units": [[[0], [0], [], []], [[1], [1], [2, 3], []], [[2], [4], [], []], [[3], [5], [], [4]]]}]}


KEY = ("EN", 1, "ostwald")


def convert(b, source=SOURCE):
    return wl.convert_book(source, 1, b, slot="third")


def test_a_shifted_file_is_refused():
    data, _ = convert(BOOK)
    bad = copy.deepcopy(data)
    for g in bad["groups"]:
        for u in g["units"]:
            for kind in u[1:]:
                for w in kind:
                    w[0] += 1
    with pytest.raises(wl.WordLinkError, match="English"):
        wl.verify(bad, BOOK, key=KEY, slot="third", chapters=["1"])


def test_a_greek_word_the_book_lacks_is_refused():
    data, _ = convert(BOOK)
    for at, value in ((0, "1094a2"), (1, 7), (2, "ἄλλο")):
        bad = copy.deepcopy(data)
        bad["groups"][0]["units"][0][0][0][at] = value
        with pytest.raises(wl.WordLinkError, match="Greek"):
            wl.verify(bad, BOOK, key=KEY, slot="third", chapters=["1"])


def test_a_wrong_word_count_is_refused():
    data, _ = convert(BOOK)
    data["groups"][0]["words"][0] += 1
    with pytest.raises(wl.WordLinkError, match="count"):
        wl.verify(data, BOOK, key=KEY, slot="third", chapters=["1"])


def test_a_file_for_another_text_is_refused():
    data, _ = convert(BOOK)
    for name, value in (("work", "EE"), ("book", 2), ("translation", "ross")):
        with pytest.raises(wl.WordLinkError, match="says it is for"):
            wl.verify({**data, name: value}, BOOK, key=KEY, slot="third", chapters=["1"])


def test_a_link_is_dropped_when_the_change_leaves_two_words_it_could_be():
    tail = [f"w{chr(97 + i // 26)}{chr(97 + i % 26)}" for i in range(100)]
    letters = [w.replace("w", "x") for w in tail]
    old = ["alpha", "the", "beta", "the", "gamma", *letters]
    line_up = wl._line_up(old, ["alpha", "the", "gamma", *letters])
    assert 1 not in line_up and 3 not in line_up                       # either "the" may be the one that is left
    assert line_up[0] == 0 and line_up[4] == 2 and line_up[104] == 102
    back = wl._line_up(["alpha", "the", "gamma", *letters], old)       # the same words put in
    assert 1 not in back and back[0] == 0 and back[2] == 4
    # A longer run that slides, and a change beside words that cannot be taken for others.
    assert set(wl._line_up(list("abcabcz"), list("abcz"))) == {6}
    assert wl._line_up(list("abcd"), list("abxd")) == {0: 0, 1: 1, 3: 3}
    assert wl._line_up(list("abcd"), list("acd")) == {0: 0, 2: 1, 3: 2}


def test_examining_nothing_is_a_failure():
    data, _ = convert(BOOK)
    with pytest.raises(wl.WordLinkError, match="nothing"):
        wl.verify({**data, "groups": []}, BOOK, key=KEY, slot="third", chapters=[])
    with pytest.raises(wl.WordLinkError, match="nothing"):
        wl.convert_book({**SOURCE, "groups": []}, 1, BOOK, slot="third")


def test_a_file_without_all_the_chapters_of_the_source_is_refused():
    data, _ = convert(BOOK)
    for chapters in (["1", "2"], [], ["2"]):
        with pytest.raises(wl.WordLinkError, match="do not have the same"):
            wl.verify(data, BOOK, key=KEY, slot="third", chapters=chapters)
    with pytest.raises(wl.WordLinkError, match="written twice"):
        wl.verify({**data, "groups": data["groups"] * 2}, BOOK, key=KEY, slot="third", chapters=["1"])


def test_a_book_the_reader_offers_must_be_written(tmp_path):
    out, src = tmp_path / "EN", tmp_path / "src" / "EN"
    out.mkdir()
    src.mkdir(parents=True)
    (out / "book-01.json").write_text(json.dumps(BOOK), encoding="utf-8")
    (src / "ostwald.json").write_text(json.dumps(SOURCE), encoding="utf-8")
    emit = lambda **promised: wl.emit_word_links(work_id="EN", out_dir=out, source_dir=tmp_path / "src", promised=promised)
    assert len(wl.emit_word_links(work_id="EN", out_dir=out, source_dir=tmp_path / "src", promised={("EN", "ostwald"): [1]})) == 1
    written = out / "word-links" / "ostwald-01.json"
    other = out / "word-links" / "notes.json"
    other.write_text("{}", encoding="utf-8")
    assert written.exists()
    assert emit() == [] and not written.exists() and other.exists()        # offered nowhere: no file, and none left from before
    other.unlink()
    assert emit() == [] and not (out / "word-links").exists()
    with pytest.raises(wl.WordLinkError, match=r"\('ostwald', 2\)"):
        wl.emit_word_links(work_id="EN", out_dir=out, source_dir=tmp_path / "src", promised={("EN", "ostwald"): [1, 2]})


def test_the_readers_list_is_read():
    works = wl.WORKS_TS.read_text(encoding="utf-8")
    assert wl.promised_books(works) == {}                                  # held back since 26 Dec 2026
    back = works.replace("short: 'Ostwald', slot: 'third' }", "short: 'Ostwald', slot: 'third', wordLinks: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] }")
    assert wl.promised_books(back) == {("EN", "ostwald"): list(range(1, 11))}
    assert wl.promised_books("    id: 'EN',\n      { id: 'ross', name: 'x' },\n  wordLinks?: number[];\n") == {}
    with pytest.raises(wl.WordLinkError, match="cannot read"):
        wl.promised_books("    id: 'EN',\n      { id: 'ross', wordLinks: ALL },\n")


def test_losing_many_links_is_a_failure():
    with pytest.raises(wl.WordLinkError, match="kept"):
        convert(book([[("1", "All skill and")], [("1", " practice.")]]))


def test_a_gated_or_unknown_translation_is_refused():
    for t in ("rackham", "ackrill", "irwin", "tredennick", "ross"):
        with pytest.raises(wl.WordLinkError, match="not cleared"):
            wl.convert_book({**SOURCE, "translation": t}, 1, BOOK, slot="third")


def test_positions_and_words():
    data, report = convert(BOOK)
    [g] = data["groups"]
    assert (g["chapters"], g["words"]) == (["1"], [6])
    assert g["units"][1] == [[["1094a1", 1, "τέχνη"]], [[1, "art"]], [[2, "or"], [3, "craft"]], []]
    assert (report["kept"], report["moved"], report["dropped"]) == (7, 0, 0)
    assert wl.verify(data, BOOK, key=KEY, slot="third", chapters=["1"]) == 7


def test_positions_do_not_depend_on_where_the_columns_or_ticks_stand():
    moved = book([[("1", "Every art[^1.1] or")], [("1", " craft, and action.")]])
    moved["segments"][1]["third"][0]["bekker"] = [{"n": 5, "offset": 9, "real": False}]
    assert convert(moved)[0] == convert(BOOK)[0]


def test_a_changed_word_loses_only_its_own_links():
    big = [[("1", "Every art[^1.1] or skill,")], [("1", " and so action.")]]
    src = copy.deepcopy(SOURCE)
    data, report = wl.convert_book(src, 1, book(big), slot="third", floor=0.5)
    units = data["groups"][0]["units"]
    assert units[1][2] == [[2, "or"]]                 # craft → skill: dropped
    assert units[3][1] == [[6, "action"]]             # one word added before it: moved
    assert (report["kept"], report["moved"], report["dropped"]) == (6, 1, 1)
    assert wl.verify(data, book(big), key=KEY, slot="third", chapters=["1"]) == 6


def test_a_word_cut_in_two_and_whole_again_keeps_its_links():
    """A column used to break inside a word (EN 1111a1: "w" | "ho acts in ignorance"), and the alignment has the two pieces."""
    src = copy.deepcopy(SOURCE)
    src["groups"][0]["words"] = "".join(wl.word_hash(w) for w in ["Every", "art", "or", "cr", "aft", "and", "action"])
    src["groups"][0]["units"] = [[[0], [0], [], []], [[1], [1], [2, 3, 4], []], [[2], [5], [], []], [[3], [6], [], [5]]]
    data, report = convert(BOOK, src)
    assert data["groups"][0]["units"] == convert(BOOK)[0]["groups"][0]["units"]
    assert (report["links"], report["kept"], report["rejoined"], report["dropped"], report["changed"]) == (8, 7, 1, 0, [])
    # Two words that are not the halves of the one now there are a change like any other.
    data, report = wl.convert_book(src, 1, book([[("1", "Every art[^1.1] or skill,")], [("1", " and action.")]]), slot="third", floor=0.5)
    assert (report["kept"], report["rejoined"], report["dropped"]) == (6, 0, 2)


def test_halves_that_lost_a_hyphen_between_them_are_rejoined():
    # Ostwald VII.4, 1148a10: "suchand 10-such" is "such-and-such" again, its margin number moved out.
    line_up = {0: 0, 3: 2}
    wl._rejoin(line_up, [wl.word_hash(w) for w in ("to", "suchand", "-such", "eg")], ["to", "such-and-such", "eg"])
    assert line_up == {0: 0, 1: 1, 2: 1, 3: 2}
    other = {0: 0, 3: 2}
    wl._rejoin(other, [wl.word_hash(w) for w in ("to", "suchand", "-such", "eg")], ["to", "so-and-such", "eg"])
    assert other == {0: 0, 3: 2}


def test_a_corrected_sigma_keeps_its_link():
    b = book([[("1", "Every art[^1.1] or craft,")], [("1", " and action.")]], [["Πᾶσα", "τέχνη"], ["καὶ", "πρᾶξισ"]])
    assert convert(b)[0]["groups"][0]["units"][3][0] == [["1094b1", 1, "πρᾶξισ"]]


def test_joined_chapters_count_through():
    """VI.1-2: the Greek and Ostwald divide them differently, so one group holds both."""
    src = copy.deepcopy(SOURCE); src["groups"][0]["chapters"] = ["1", "2"]
    data, _ = wl.convert_book(src, 1, book([[("1", "Every art[^1.1] or craft,")], [("2", "and action.")]]), slot="third")
    assert data["groups"][0]["words"] == [4, 2]
    assert data["groups"][0]["units"][3][1] == [[5, "action"]]


def test_a_chapter_heading_may_move_inside_a_joined_group():
    """Ethics VI.2 opens at 1138b35 or at 1139a17: the English pieces are cut elsewhere, the links are the same."""
    src = copy.deepcopy(SOURCE)
    src["groups"][0]["chapters"] = ["1", "2"]
    early = book([[("1", "Every art[^1.1] or craft,"), ("2", "and")], [("2", " action.")]])
    late = book([[("1", "Every art[^1.1] or")], [("1", " craft,"), ("2", "and action.")]])
    a, b = (wl.convert_book(src, 1, x, slot="third")[0] for x in (early, late))
    assert a == b and a["groups"][0]["words"] == [4, 2]
    assert wl.verify(a, early, key=KEY, slot="third", chapters=["1", "2"]) == wl.verify(b, late, key=KEY, slot="third", chapters=["1", "2"]) == 7


def test_the_checked_in_ethics_source():
    src = json.loads((wl.SOURCE_DIR / "EN" / "ostwald.json").read_text(encoding="utf-8"))
    assert len(src["groups"]) == 115 and {g["book"] for g in src["groups"]} == set(range(1, 11))
    assert [(g["book"], g["chapters"]) for g in src["groups"] if g["by"] == "john"] == [(1, ["3"]), (1, ["4"]), (1, ["5"])]
    for g in src["groups"]:
        n = len(g["greek"].split(" "))
        assert sorted(t for u in g["units"] for t in u[0]) == list(range(n))
        assert len(g["words"]) % 4 == 0 and set(g) == {"book", "chapters", "by", "greek", "words", "units"}


# --- corrections read by hand, kept apart from the alignment --------------------------------------------
def fix(**over):
    return {"book": 1, "chapters": ["1"], "greek": "1094b1.0", "to": "lit", "words": [[5, "action"]], "why": "test", **over}


def corrected(*rows, source=SOURCE):
    return wl.apply_corrections(source, {"v": 1, "work": "EN", "translation": "ostwald", "corrections": list(rows)})


def test_a_correction_that_no_longer_fits_is_refused():
    for bad, why in ((fix(words=[[5, "deed"]]), "is not"), (fix(words=[[60, "action"]]), "is not"), (fix(greek="1094b9.0"), "no unit"),
                     (fix(chapters=["9"]), "no chapter"), (fix(why=""), "reason"), (fix(to="maybe"), "kind"),
                     (fix(greek="1094a1.1", words=[[1, "art"]]), "changes nothing"), (fix(to="none"), "changes nothing")):
        with pytest.raises(wl.WordLinkError, match=why):
            corrected(bad)


def test_a_correction_never_touches_johns_reading():
    john = copy.deepcopy(SOURCE)
    john["groups"][0]["by"] = "john"
    with pytest.raises(wl.WordLinkError, match="John"):
        corrected(fix(), source=john)


def test_a_correction_adds_moves_and_removes_and_leaves_the_source_alone():
    before = copy.deepcopy(SOURCE)
    out = corrected(fix(), fix(greek="1094a1.1", to="sup", words=[[2, "or"]]), fix(greek="1094b1.1", to="none", words=[[4, "and"]]))
    units = out["groups"][0]["units"]
    assert units[2] == [[2], [4, 5], [], []]
    assert units[1] == [[1], [1], [3], [2]]
    assert units[3] == [[3], [5], [], []]
    assert SOURCE == before


def test_greek_words_can_be_joined_into_one_unit_or_taken_out_of_one():
    before = copy.deepcopy(SOURCE)
    join = {"book": 1, "chapters": ["1"], "greek": "1094b1.0", "join": ["1094a1.1"], "why": "one phrase"}
    out = corrected(join)
    old, new = SOURCE["groups"][0]["units"], out["groups"][0]["units"]
    whole = next(u for u in new if u[0] == [1, 2])
    assert len(new) == len(old) - 1 and sorted(t for u in new for t in u[0]) == sorted(t for u in old for t in u[0])
    assert [sorted({*old[1][k], *old[2][k]}) for k in (1, 2, 3)] == whole[1:]
    again = corrected(join, {"book": 1, "chapters": ["1"], "greek": "1094a1.1", "split": ["1094b1.0"], "why": "test"})["groups"][0]["units"]
    assert again[1][0] == [1] and again[1][1:] == whole[1:] and again[2] == [[2], [], [], []]
    for bad, why in ((join | {"join": ["1094a1.1"], "greek": "1094a1.1"}, "does not name"), (join | {"join": ["1099a1.0"]}, "does not name"),
                     ({**join, "split": ["1094a1.1"]}, "does not name")):
        with pytest.raises(wl.WordLinkError, match=why):
            corrected(bad)
    with pytest.raises(wl.WordLinkError, match="already one"):
        corrected(join, join)
    with pytest.raises(wl.WordLinkError, match="not in one"):
        corrected({"book": 1, "chapters": ["1"], "greek": "1094a1.1", "split": ["1094b1.0"], "why": "test"})
    assert SOURCE == before
