"""Stage 1a: the Greek spine, from the work's committed line file.

Reads corpus/greek/<Work>.tsv (pages or columns holding numbered lines; see
greek_lines), rejoins words hyphenated across lines onto the first line,
assigns each line to a book from the manifest table, and emits spine segments
keyed (book, column) so book-straddling columns split into per-book segments.

The build never runs Diogenes and never reads the TLG: making the line files
is `python -m aristotle_pipeline.extract`, a separate, local step.
"""

from __future__ import annotations

import json
import re
from itertools import groupby
from pathlib import Path

from . import greek_lines
from .config import BUILD_DIR, SOURCES_DIR, Manifest
from .sigma import sigma_forms


def _strip_bars(text: str) -> str:
    """A line's text without the literal "|" edition line-break marks some
    texts (De Mundo's) print inside a plain line, mid-word (καλοῦν|ται) or
    between words (μέσον | μὲν); the bar is never part of a Greek word. It must
    NOT be applied to compound-numbered lines (n="8,9"), where "|" is the
    delimiter _expand_compound splits on to map the physical line onto its two
    Bekker numbers: stripping it there would destroy the split."""
    return re.sub(r"\s+", " ", text.replace("|", "")).strip()


# Comma-separated (APo 99b "8,9") or hyphen-range (PA 689a "13-14", also in
# Cael and DM) — both mean one physical line straddling two Bekker numbers.
_COMPOUND_N = re.compile(r"^\d+(?:\s*[,-]\s*\d+)+$")
# Bekker numbers a few lines 5a, 5b … where an edition inserts text after a
# numbered line — Physics VII 244b runs 1-5, 5a-5d, 6-15. These are ordinary
# lines of text, not headings.
#
# Only a-e. The suffix letter is not always a Bekker sub-line: TLG also numbers
# a heading 23t (title) and 17n (note), and both carry a <label type="head">
# and no text of the work, so admitting them files an EMPTY line into the
# spine and repeats the line number it hangs off. Across the corpus's exports
# the text sub-lines run a-d (52 of them), against 98 t and 37 n headings.
_LETTERED_N = re.compile(r"^(\d+)([a-e])$")


def _line_no(n: str | None) -> tuple[int, str | None] | None:
    """(Bekker line, letter suffix) for an <l n="…">, or None for a heading.

    Returns a suffix of None for a plain numeral. A lettered line keeps the
    number of the line it follows, so a citation to 244b5 still resolves and
    document order still sorts, while `sub` preserves which line it is.
    """
    if not n:
        return None
    if n.isdigit():
        return int(n), None
    m = _LETTERED_N.match(n)
    if m:
        return int(m.group(1)), m.group(2)
    return None


def _expand_compound(items: list[tuple[str, str]]) -> list[tuple[int, str]]:
    """Reconstruct true Bekker lines from a run of compound-numbered physical
    lines. In a few places an edition prints one physical line that straddles
    two Bekker lines, tagging it with both numbers — comma-separated (n="8,9",
    APo 99b8-14) or as a hyphen range (n="13-14", PA/Cael/DM) — usually with an
    in-line `|` at the internal break. For each physical line we rejoin a word
    the break splits (καθόλου πρῶ|τον → πρῶτον, kept whole on the earlier line,
    as with hyphenation), then split the remainder at word-boundary `|`s and
    map the pieces onto the line's Bekker numbers. Pieces that share a Bekker
    number across adjacent physical lines are concatenated, so every Bekker
    line is recovered exactly once and in order. A line with no `|` at all (the
    PA prose ranges) is one piece and lands whole on its first number — the
    second number then has no line of its own, a real gap the manifest
    declares. Where a range overlaps a flanking plain-numbered line (Cael 294a,
    DM 401a), parse_spine merges the two entries after the hyphen rejoin."""
    by_line: dict[int, list[str]] = {}
    order: list[int] = []
    for n_str, raw in items:
        nums = [int(x) for x in re.split(r"\s*[,-]\s*", n_str)]
        text = re.sub(r"(?<=\S)\|(?=\S)", "", raw)      # rejoin mid-word break
        pieces = re.split(r"\s*\|\s*", text)            # split word-boundary breaks
        for i, piece in enumerate(pieces):
            piece = piece.strip()
            if not piece:
                continue
            num = nums[i] if i < len(nums) else nums[-1]
            if num not in by_line:
                by_line[num] = []
                order.append(num)
            by_line[num].append(piece)
    return [(num, re.sub(r"\s+", " ", " ".join(by_line[num])).strip())
            for num in order]


def parse_spine(path: Path, manifest: Manifest) -> dict:
    """`path` is a committed line file, or XML of the export's shape (a work
    vendored under sources/, or a test's fixture); greek_lines.load reads both
    into the same rows."""
    # Most works have a real Bekker spine: pages labelled "16a". A non-Bekker
    # treatise (citation.scheme: busse, e.g. Porphyry's Isagoge) is cited by
    # Busse CAG page.line, its pages labelled "1". We map Busse page N onto a
    # SYNTHETIC Bekker column "Na" (a-side
    # only) so refs.py/config/stage7 and the reader's column:line machinery work
    # unchanged; the reader relabels the gutter from the registry citation flag.
    scheme = (manifest.data.get("citation") or {}).get("scheme", "bekker")
    rows = greek_lines.load(path, greek_lines.levels_for(manifest))
    if scheme == "chapter-section":
        return _parse_sections(rows, manifest)
    # Flat list of (column, line_no, text) in document order.
    flat: list[dict] = []
    headings: list[dict] = []
    for (page,), lines in groupby(rows, key=lambda row: row.labels):
        column = f"{page}a" if scheme == "busse" else page
        compound: list[tuple[str, str]] = []  # run of compound-numbered lines

        def flush():
            for line_no, text in _expand_compound(compound):
                flat.append({"column": column, "n": line_no, "text": text,
                             "compound": True})
            compound.clear()

        for row in lines:
            n = row.n
            if n and not n.isdigit() and _COMPOUND_N.match(n):
                compound.append((n, row.text))
                continue
            if compound:
                flush()
            parsed = _line_no(n)
            if parsed is None:
                headings.append({"column": column, "text": _strip_bars(row.text)})
                continue
            line_no, sub = parsed
            line = {"column": column, "n": line_no,
                    "text": _strip_bars(row.text)}
            if sub:
                line["sub"] = sub
            flat.append(line)
        if compound:
            flush()

    _rejoin_hyphens(flat)

    # A compound range can overlap a flanking plain-numbered line (Cael 294a:
    # plain 25 then n="25-26"; DM 401a: n="2-3" ending παρ- then plain 3).
    # Both entries are halves of the same Bekker line, so merge them. Only
    # compound-derived entries qualify — two plain lines sharing a number is a
    # data defect the validators must still see.
    merged: list[dict] = []
    for line in flat:
        prev = merged[-1] if merged else None
        if (prev is not None
                and (prev.get("compound") or line.get("compound"))
                and prev["column"] == line["column"]
                and prev["n"] == line["n"]
                and not prev.get("sub") and not line.get("sub")):
            prev["text"] = (prev["text"] + " " + line["text"]).strip()
            if line.get("joined"):
                prev["joined"] = True
            continue
        merged.append(line)
    flat = merged
    return _segments(flat, headings, manifest)


def _rejoin_hyphens(flat: list[dict]) -> None:
    """Rejoin hyphenated words: a line ending in "-" takes the first
    whitespace-delimited token of the next line (which may sit in the next
    column). A first half that ends in ς (ὥς-) keeps it here; _segments gives
    the joined word its σ."""
    for i, line in enumerate(flat):
        if not line["text"].endswith("-"):
            continue
        if i + 1 >= len(flat) or not flat[i + 1]["text"]:
            raise ValueError(
                f"hyphenated line with no continuation: {line['column']}{line['n']}"
            )
        nxt = flat[i + 1]
        head, _, rest = nxt["text"].partition(" ")
        line["text"] = line["text"][:-1] + head
        line["joined"] = True
        nxt["text"] = rest


def _papyrus_text(text: str) -> str:
    """Oppermann's Ath. Pol. marks the papyrus column break with "‖", inside a
    word (πέμ‖πουσιν) or between words; like "|" it is no part of the Greek.
    A hyphen that a closing supplement bracket follows at the line end
    (48.1 "τ[ῷ δη-]") is moved after the bracket, so the hyphen rejoin finds it
    and the word reads δη]μοσίῳ."""
    text = re.sub(r"\s+", " ", text.replace("‖", "")).strip()
    if text.endswith("-]"):
        text = text[:-2] + "]-"
    return text


def _parse_sections(rows: list, manifest: Manifest) -> dict:
    """citation.scheme: chapter-section (the Athenian Constitution). Each
    printed line sits in a chapter ("Section") and a section ("subsection").
    Chapter C becomes synthetic column "Ca" and
    section S becomes line S, so the column:line machinery runs unchanged; each
    section's printed lines are joined into ONE spine line, after the same
    hyphen rejoin as the Bekker path. A word hyphenated across a section break
    therefore stays whole in the earlier section, which carries `joined`."""
    flat: list[dict] = []
    headings: list[dict] = []
    for row in rows:
        chapter, section = row.labels
        column = f"{int(chapter)}a"
        text = _papyrus_text(_strip_bars(row.text))
        if not (row.n or "").isdigit():
            headings.append({"column": column, "text": text})
            continue
        flat.append({"column": column, "n": int(section), "text": text})
    _rejoin_hyphens(flat)
    sections: list[dict] = []
    for line in flat:
        prev = sections[-1] if sections else None
        if prev is not None and (prev["column"], prev["n"]) == (line["column"], line["n"]):
            prev["text"] = (prev["text"] + " " + line["text"]).strip()
            # Only the section's LAST printed line can hand a word on to the
            # next section; a join inside the section is now inside one line.
            prev.pop("joined", None)
            if line.get("joined"):
                prev["joined"] = True
            continue
        sections.append(dict(line))
    for s in sections:
        s["text"] = re.sub(r"\s+", " ", s["text"]).strip()
    return _segments(sections, headings, manifest)


def _segments(flat: list[dict], headings: list[dict], manifest: Manifest) -> dict:
    """Group flat Bekker lines into per-(book, column) segments, preserving
    document order. Every loader ends here, with its words joined, so this is
    where each sigma takes its form (see sigma.py)."""
    segments: list[dict] = []
    seg_by_key: dict[tuple, dict] = {}
    unassigned: list[dict] = []
    for line in flat:
        book = manifest.book_for_line(line["column"], line["n"])
        if book is None:
            unassigned.append(line)
            continue
        key = (book, line["column"])
        seg = seg_by_key.get(key)
        if seg is None:
            seg = {
                "id": f"{book}:{line['column']}",
                "book": book,
                "column": line["column"],
                "lines": [],
            }
            seg_by_key[key] = seg
            segments.append(seg)
        entry = {"n": line["n"], "text": sigma_forms(line["text"])}
        if line.get("sub"):
            entry["sub"] = line["sub"]
        if line.get("joined"):
            entry["joined"] = True
        seg["lines"].append(entry)

    return {
        "work": manifest.work_id,
        "edition": manifest.data["work"]["greek_edition"],
        "segments": segments,
        "headings": headings,
        "unassigned_lines": unassigned,
    }


def spine_source(manifest: Manifest) -> Path:
    """The file the spine is parsed from. A work whose Greek is vendored under
    sources/ names it: `work.greek_lines` (De Plantis, which no edition in the
    corpus carries) or `work.spine_tei` (Rhetorica ad Alexandrum, relined to
    Bekker's printed lines), both XML in the <div type="Bekker-page"><l n=...>
    shape. Every other work reads its committed line file. A missing file
    raises: the build has no way to make one, and must not try."""
    w = manifest.data["work"]
    for key in ("greek_lines", "spine_tei"):
        if w.get(key):
            path = SOURCES_DIR / w[key]
            if not path.exists():
                raise FileNotFoundError(f"work.{key}: {path} is missing")
            return path
    path = greek_lines.corpus_path(manifest)
    if not path.exists():
        raise FileNotFoundError(
            f"{path} is missing. The build does not run Diogenes; make the file on a machine "
            f"with the TLG: python -m aristotle_pipeline.extract --work {manifest.work_id}"
        )
    return path


def run(manifest: Manifest) -> Path:
    path = spine_source(manifest)
    # A text that carries no Bekker numbers (Magna Moralia) is lineated by a
    # map read from Bekker's printed pages; see stage1_relineate.
    lineation = (manifest.data.get("greek") or {}).get("lineation")
    if lineation:
        from .stage1_relineate import relineate
        spine = _segments(relineate(path, SOURCES_DIR / lineation), [], manifest)
    else:
        spine = parse_spine(path, manifest)
    out = BUILD_DIR / "stage1" / "greek_spine.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(spine, ensure_ascii=False, indent=1), encoding="utf-8")
    return out
