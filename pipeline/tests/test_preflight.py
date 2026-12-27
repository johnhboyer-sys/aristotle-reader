import subprocess
import sys
from pathlib import Path

import pytest

from aristotle_pipeline import preflight

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "pipeline" / "tests" / "fixtures" / "preflight"


def _run_preflight(name: str) -> subprocess.CompletedProcess[str]:
    fixture = FIXTURES / name
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "aristotle_pipeline.preflight",
            str(fixture / "data"),
            str(fixture / "manifests"),
        ],
        cwd=ROOT / "pipeline",
        text=True,
        capture_output=True,
        check=False,
    )


def test_preflight_valid_fixture_passes():
    result = _run_preflight("valid")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "preflight ok:" in result.stdout


def test_preflight_broken_fixture_reports_bekker_order_and_dangling_reference():
    result = _run_preflight("broken")

    assert result.returncode != 0
    output = result.stdout + result.stderr
    assert "Greek Bekker lines are out of order" in output
    assert "chapter '1' has dangling Bekker anchor 1094a5" in output


def _write_footnote_case(tmp_path, notes, prose_marker, titles=None):
    """A minimal valid work, plus a footnotes.json to exercise the reachability
    check: every note must be openable from the page, and every marker must
    resolve."""
    import json
    import shutil

    src = FIXTURES / "valid"
    case = tmp_path / "case"
    shutil.copytree(src, case)
    work = case / "data" / "VAL"
    book = json.loads((work / "book-01.json").read_text())
    seg = book["segments"][0]
    seg["english"]["text"] = f"Some prose{prose_marker} and more."
    (work / "book-01.json").write_text(json.dumps(book))
    (work / "footnotes.json").write_text(json.dumps(notes))
    if titles is not None:
        (work / "third-titles.json").write_text(json.dumps(titles))
    return subprocess.run(
        [sys.executable, "-m", "aristotle_pipeline.preflight",
         str(case / "data"), str(case / "manifests")],
        cwd=ROOT / "pipeline", text=True, capture_output=True, check=False,
    )


def test_preflight_reports_a_note_nothing_can_open(tmp_path):
    result = _write_footnote_case(tmp_path, {"1": "cited", "2": "orphan"}, "[^1]")

    assert result.returncode != 0
    assert "note 2 is never cited" in result.stdout


def test_preflight_reports_a_marker_with_no_note_and_an_empty_note(tmp_path):
    result = _write_footnote_case(tmp_path, {"1": "cited", "2": "   "}, "[^1][^9]")

    assert result.returncode != 0
    assert "note 9 is cited in the prose but has no definition" in result.stdout
    assert "note 2 is empty" in result.stdout


def test_preflight_counts_a_chapter_title_as_a_citation(tmp_path):
    # Ostwald hangs six notes off his chapter headings; the reader renders the
    # marker there, so a title citation must satisfy the check.
    result = _write_footnote_case(
        tmp_path, {"1": "cited", "2": "hung on a heading"}, "[^1]",
        titles={"ostwald": {"1": {"1": "A Chapter Title[^2]"}}},
    )

    assert result.returncode == 0, result.stdout + result.stderr


def test_preflight_rejects_data_emitted_from_a_different_manifest(tmp_path):
    """Meta-public.yaml and Pol-public.yaml swap the PRIMARY translation
    (Tredennick/Rackham → Ross/Jowett). The public-gating check only compares
    the secondary/third/overlay slots, so a data dir built from the private
    manifest — Loeb prose in every book and in the search index — used to pass
    preflight against the public one. The emitted manifest.json names the
    translation it was built with; it has to be the one the selected manifest
    names."""
    import json
    import shutil

    case = tmp_path / "case"
    shutil.copytree(FIXTURES / "valid", case)
    emitted = case / "data" / "VAL" / "manifest.json"
    doc = json.loads(emitted.read_text(encoding="utf-8"))
    doc["work"]["english_translation"] = "Hugh Tredennick (Loeb, 1933)"
    emitted.write_text(json.dumps(doc), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "aristotle_pipeline.preflight",
         str(case / "data"), str(case / "manifests")],
        cwd=ROOT / "pipeline", text=True, capture_output=True, check=False,
    )
    assert result.returncode != 0
    assert "emitted from a different manifest" in result.stdout
    assert "Hugh Tredennick (Loeb, 1933)" in result.stdout


_NO_FILE = object()


def _bounds_case(tmp_path, chapter_bounds, chapters=_NO_FILE, declares_chapters=False,
                 offsets_doc=_NO_FILE):
    """The valid fixture with a search/offsets.json carrying `chapter_bounds`
    (None: no offsets.json at all), checked by the chapter-bounds gate alone.
    `chapters` replaces chapters.json, `offsets_doc` the whole offsets.json,
    and `declares_chapters` gives the manifest a chapters block."""
    import json
    import shutil

    from aristotle_pipeline import preflight

    case = tmp_path / "case"
    shutil.copytree(FIXTURES / "valid", case)
    offsets = case / "data" / "VAL" / "search" / "offsets.json"
    if offsets_doc is not _NO_FILE:
        offsets.write_text(json.dumps(offsets_doc), encoding="utf-8")
    elif chapter_bounds is None:
        offsets.unlink()
    else:
        offsets.write_text(json.dumps({"chapter_bounds": chapter_bounds}), encoding="utf-8")
    if chapters is not _NO_FILE:
        (case / "data" / "VAL" / "chapters.json").write_text(json.dumps(chapters), encoding="utf-8")
    data = {"chapters": {"source": "explicit"}} if declares_chapters else {}
    manifests = [preflight.WorkManifest(work_id="VAL", path=Path("VAL.yaml"), data=data)]
    problems = []
    examined = preflight._validate_chapter_bounds(case / "data", manifests, problems)
    return examined, problems


def test_chapter_bounds_agreeing_with_chapters_json_pass(tmp_path):
    examined, problems = _bounds_case(
        tmp_path, [{"book": 1, "chapter": "1", "start": 0, "accuracy": "exact"}])
    assert (examined, problems) == (1, [])


def test_chapter_bounds_missing_a_chapter_are_reported(tmp_path):
    """The search pager lays results out by chapter_bounds: a work whose
    offsets.json lost chapters (the Isagoge kept 1 of 17) pages as one unit."""
    examined, problems = _bounds_case(tmp_path, [])
    assert examined == 1
    assert problems == [("VAL", "search/offsets.json",
                         "chapter_bounds has 0 chapter(s) but chapters.json has 1; "
                         "first missing: book 1 chapter '1'")]


def test_chapter_bounds_without_offsets_json_are_reported(tmp_path):
    examined, problems = _bounds_case(tmp_path, None)
    assert examined == 0
    assert ("VAL", "search/offsets.json", "missing: no chapter_bounds to check") in problems


def test_chapter_bounds_gate_says_when_it_examined_no_work(tmp_path):
    from aristotle_pipeline import preflight

    problems = []
    assert preflight._validate_chapter_bounds(tmp_path, [], problems) == 0
    assert problems == [("-", "search/offsets.json",
                         "examined no work: no chapter_bounds were compared, "
                         "so this check is not running")]


def test_chapter_bounds_gate_reports_a_malformed_chapters_json(tmp_path):
    """chapters.json = null used to be skipped here and by _validate_chapters
    alike, so the work went unchecked without a word."""
    examined, problems = _bounds_case(
        tmp_path, [{"book": 1, "chapter": "1", "start": 0, "accuracy": "exact"}], chapters=None)
    assert ("VAL", "chapters.json",
            "malformed: expected an object of book -> list of chapter refs") in problems


def test_chapter_bounds_gate_refuses_empty_chapter_data_the_manifest_declares(tmp_path):
    """chapters.json = {} and offsets.json = {} agree at zero, but the manifest
    declares chapters, so zero is a lost chapter list, not a match."""
    examined, problems = _bounds_case(
        tmp_path, None, chapters={}, declares_chapters=True, offsets_doc={})
    assert ("VAL", "chapters.json",
            "lists no chapters though the manifest declares them") in problems
    assert ("VAL", "search/offsets.json", "has no chapter_bounds list") in problems


def _starts_case(tmp_path, chapter_bounds):
    """The valid fixture's offsets.json with `chapter_bounds`, checked by the
    shared-start gate alone."""
    import json
    import shutil

    from aristotle_pipeline import preflight

    case = tmp_path / "case"
    shutil.copytree(FIXTURES / "valid", case)
    offsets = case / "data" / "VAL" / "search" / "offsets.json"
    offsets.write_text(json.dumps({"chapter_bounds": chapter_bounds}), encoding="utf-8")
    manifests = [preflight.WorkManifest(work_id="VAL", path=Path("VAL.yaml"), data={})]
    problems = []
    examined = preflight._validate_shared_chapter_starts(case / "data", manifests, problems)
    return examined, problems


def test_chapter_bounds_at_distinct_starts_pass(tmp_path):
    examined, problems = _starts_case(tmp_path, [
        {"book": 1, "chapter": "1", "start": 0, "accuracy": "exact"},
        {"book": 1, "chapter": "2", "start": 9, "accuracy": "line-snapped"},
    ])
    assert (examined, problems) == (1, [])


def test_chapter_bounds_sharing_a_start_are_reported(tmp_path):
    """The pager gives every chapter but the last at a shared start no tokens:
    De Mirabilibus once had 123/124, 148/149 and 153/154/155 so."""
    examined, problems = _starts_case(tmp_path, [
        {"book": 1, "chapter": "122", "start": 0, "accuracy": "exact"},
        {"book": 1, "chapter": "153", "start": 8484, "accuracy": "exact"},
        {"book": 1, "chapter": "154", "start": 8484, "accuracy": "line-snapped"},
        {"book": 1, "chapter": "155", "start": 8484, "accuracy": "line-snapped"},
    ])
    assert examined == 1
    assert problems == [("VAL", "search/offsets.json",
                         "chapters '153', '154', '155' share start 8484: "
                         "all but the last page with no text")]


def test_chapter_starts_gate_says_when_it_examined_no_work(tmp_path):
    from aristotle_pipeline import preflight

    problems = []
    assert preflight._validate_shared_chapter_starts(tmp_path, [], problems) == 0
    assert problems == [("-", "search/offsets.json",
                         "examined no work: no chapter starts were compared, "
                         "so this check is not running")]


def test_chapter_bounds_with_no_integer_start_are_reported(tmp_path):
    """`0` and `"0"` are one position to the pager but two keys to a dict, and
    a bound with no start at all shares nothing; neither may pass unread."""
    examined, problems = _starts_case(tmp_path, [
        {"book": 1, "chapter": "1", "start": 0, "accuracy": "exact"},
        {"book": 1, "chapter": "2", "start": "0", "accuracy": "exact"},
        {"book": 1, "chapter": "3", "accuracy": "exact"},
    ])
    assert examined == 1
    assert problems == [
        ("VAL", "search/offsets.json", "chapter '2' has start '0', not a non-negative integer"),
        ("VAL", "search/offsets.json", "chapter '3' has start None, not a non-negative integer"),
    ]


def _held_case(tmp_path: Path, hold: bool) -> subprocess.CompletedProcess[str]:
    """The valid fixture plus a second work, HLD, that has a manifest and no
    emitted data — what `npm run build:public` leaves for a held work."""
    import shutil

    case = tmp_path / "case"
    shutil.copytree(FIXTURES / "valid", case)
    text = (case / "manifests" / "VAL.yaml").read_text(encoding="utf-8")
    text = text.replace("id: VAL", "id: HLD", 1)
    assert "id: HLD" in text
    if hold:
        text = 'deploy_hold: "held for the test"\n' + text
    (case / "manifests" / "HLD.yaml").write_text(text, encoding="utf-8")
    return subprocess.run(
        [sys.executable, "-m", "aristotle_pipeline.preflight",
         str(case / "data"), str(case / "manifests")],
        cwd=ROOT / "pipeline", text=True, capture_output=True, check=False,
    )


def test_preflight_passes_a_held_work_that_was_not_built(tmp_path):
    result = _held_case(tmp_path, hold=True)

    assert result.returncode == 0, result.stdout + result.stderr


def test_preflight_still_wants_an_unheld_work_built(tmp_path):
    result = _held_case(tmp_path, hold=False)

    assert result.returncode != 0
    assert "HLD" in result.stdout and "emitted work directory does not exist" in result.stdout


# --- every piece of a second translation has a row to stand in ----------------

def _seg(starts, pieces, lines=(1, 2, 3), slot="third"):
    return {"id": "1:1a", "column": "1a", "greek": [{"n": n} for n in lines],
            "chapterStarts": [{"chapter": c, "beforeLine": n, "wordIndex": w, "engOffset": o} for c, n, w, o in starts],
            "english": {"text": "x"}, slot: [{"chapter": c, "cont": cont, "text": text} for c, cont, text in pieces]}


END_AND_START = [("1", True, "the last words of one"), ("2", False, "the first of two")]


@pytest.mark.parametrize("slot", ["secondary", "ross", "third"])
def test_a_piece_with_no_row_is_found(slot):
    """Chapter 2 opens the column in the Greek and the primary, and the second
    translation still has words of chapter 1 there: the page has no row for them."""
    seg = _seg([("2", 1, 0, 0)], END_AND_START, slot=slot)
    assert preflight.hidden_pieces(seg) == (2, [("secondary" if slot != "third" else "third", "1", "the last words of one")])


@pytest.mark.parametrize("starts, pieces", [
    ([("2", 2, 0, 0)], END_AND_START),               # the Greek runs on
    ([("2", 1, 3, 0)], END_AND_START),               # part of its first line does
    ([("2", 1, 0, 9)], END_AND_START),               # the primary's English does
    ([], END_AND_START[:1]),                         # no chapter opens here
    ([("2", 1, 0, 0)], [("1", True, "  "), ("2", False, "two")]),
    ([("2", 2, 0, 0)], [("1", False, "a chapter cut at the column"), ("2", False, "two")]),
])
def test_a_piece_with_a_row_passes(starts, pieces):
    examined, hidden = preflight.hidden_pieces(_seg(starts, pieces))
    assert examined and not hidden


def test_a_second_piece_of_one_kind_has_no_row():
    seg = {**_seg([], []), "overlays": {"tst": [{"chapter": "1", "cont": True, "text": "one"}, {"chapter": "1", "cont": True, "text": "two"}]}}
    assert preflight.hidden_pieces(seg) == (2, [("tst", "1", "two")])


def test_the_check_of_pieces_reports_and_does_not_pass_on_nothing(tmp_path):
    manifest = preflight.WorkManifest("TST", tmp_path / "TST.yaml", {"english": {"third": {"id": "x"}}})
    run = lambda seg: (problems := [], preflight._validate_pieces_shown(
        manifest, {(1, "1a"): {"segment": seg, "file": "book-01.json"}}, problems))[0]
    assert "no row to show them (the last words of one" in run(_seg([("2", 1, 0, 0)], END_AND_START))[0][2]
    assert "no piece of one was read" in run(_seg([], []))[0][2]
    assert not run(_seg([("2", 2, 0, 0)], END_AND_START))


def test_two_lines_of_one_number_must_be_told_apart(tmp_path):
    line = lambda n, **more: {"n": n, "text": "λόγος", "tokens": [], **more}
    def run(*lines):
        problems = []
        preflight._validate_books(
            preflight.WorkManifest("TST", tmp_path / "TST.yaml", {"books": [{"n": 1}]}),
            {"book-01.json": {"book": 1, "segments": [{"id": "1:1a", "column": "1a", "greek": list(lines), "english": None}]}},
            problems, True, {("1a", 2, 2)})
        return [p[2] for p in problems if "stands here" in p[2]]
    assert run(line(1), line(2), line(2)) == ["1a2 stands here for time 2, and its line says 1"]
    assert not run(line(1), line(2), line(2, again=2))
    assert run(line(1, again=2))
