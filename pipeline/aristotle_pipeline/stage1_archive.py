"""Stage 1b (archive variant): a chapter-anchored English translation as the
*primary* parallel text, for works with no Bekker-milestoned Perseus TEI.

EN's Rackham comes from a TEI carrying real Bekker line milestones. De Anima's
Smith is plain MIT-archive prose divided only by book/chapter, so we distribute
each chapter's prose across the Bekker columns its Greek spans (reusing the Ross
machinery) and produce the same per-column EnglishChunk shape stage7/the reader
already consume. The Bekker gutter is interpolated (every tick estimated) unless
a hand-keyed anchors file pins specific Bekker lines to phrases in the text — in
which case those ticks become real and interpolation only fills the gaps.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

from . import stage1_italics, stage1_perseus
from .config import BUILD_DIR, SOURCES_DIR, Manifest
from .refs import FOREIGN, printed_order, runs_back
from .stage1_english import add_bekker_gutter, build_alignment
from .stage1_common import write_json
from .stage1_ross import build_chunks, parse_translation


def _load_prose(cfg: dict) -> dict[tuple[int, int], str]:
    """Chapter-keyed prose {(book, chapter): text} for a translation config,
    from either a Perseus TEI (`model: perseus_tei`) or MIT-archive HTML."""
    if cfg.get("model") == "perseus_tei":
        return stage1_perseus.chapter_prose(
            SOURCES_DIR / cfg["source"],
            cfg.get("chapter_subtype", "chapter"),
            cfg.get("book_subtype", "book"),
        )
    return parse_translation(
        SOURCES_DIR / cfg["dir"], cfg["books"], cfg.get("chapter_marker", "number"),
        strip_quote_repeats=cfg.get("strip_quote_repeats", False),
    )


# The anchors whose phrase was cut by characters, inside its last word
# (tools/build_ee_rackham.py takes 80). They are read without that word.
CUT_PHRASES = {"ee-rackham/anchors.yaml": {"1221a1", "1221a5", "1221a10"}}


def _phrase_pattern(words: str | list[str]) -> str:
    """The pattern of an anchor's phrase: its words with any whitespace between
    them, neither end inside a word of the text: "justice is hard" is not in
    "injustice is hard". Letters do not run on into letters nor figures into
    figures; a line can begin between the two, as Ross's 1093a1 does, inside
    "2X5X3X6"."""
    words = words.split() if isinstance(words, str) else words
    if not words:
        raise ValueError("anchors: an entry has no words")
    same = lambda c: r"[^\W\d_]" if c.isalpha() else r"\d" if c.isdigit() else None
    before, after = same(words[0][0]), same(words[-1][-1])
    first, *rest = (re.escape(w) for w in words)
    # The edge before the first word is looked for after it: a pattern that opens
    # on a look-behind is tried at every letter, some fifty times slower.
    edge = f"(?<!{before}{first})" if before else ""
    return r"\s+".join([first + edge, *rest]) + (f"(?!{after})" if after else "")


def _anchor_entries(rel: str) -> list[dict]:
    """The entries of the anchors file a manifest names. One that is missing,
    or that has no entry to number a line by, raises: the translation would
    print no numbers and nobody would be told."""
    path = SOURCES_DIR / rel
    if not path.exists():
        raise ValueError(f"anchors: {rel}: the manifest names it and it is not there")
    entries = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    if not any(e.get("number") is not False for e in entries):
        raise ValueError(f"anchors: {rel}: no entry gives a number")
    cut = CUT_PHRASES.get(rel, set())
    return [{**e, "at": e["at"].rsplit(None, 1)[0]} if str(e["bekker"]).strip() in cut else e for e in entries]


def _some_number(rel: str, placed: int) -> None:
    if not placed:
        raise ValueError(f"anchors: {rel}: none of its numbers has a place in the text")


def _resolve_anchors(rel: str, chunks: list[dict],
                     orders: dict[str, list[int]] | None = None,
                     moved: dict[str, dict] | None = None) -> dict[str, list]:
    """Hand-keyed Bekker anchors → {chunk_id: [(line, offset), ...]}.

    anchors file is a YAML list of {bekker: "412a10", at: "verbatim phrase"}.
    Each phrase is located in the chunk(s) of its Bekker column; the resulting
    (line, offset) becomes a real gutter tick. Unresolved anchors are reported.
    `orders` holds the printed order of each column with moved lines, `moved` the
    moves: an anchor of a line printed in another column is looked for there. One
    with `number: false` only places a column break.
    """
    entries = _anchor_entries(rel)
    by_col: dict[str, list[int]] = {}
    for i, c in enumerate(chunks):
        by_col.setdefault(c["column"], []).append(i)
    line_ms: dict[str, list] = {}
    pinned: list[tuple[str, int, int, str]] = []
    missing = []
    for e in entries:
        ref = str(e["bekker"]).strip()
        col, _, line = ref.partition("a") if "a" in ref else ref.partition("b")
        column = ref[: len(ref) - len(line)] if line else ref
        n = int(line) if line.isdigit() else None
        phrase = e["at"].strip()
        if e.get("number") is False:
            continue
        for r in ((moved or {}).get(column) or {}).get("away", []):
            if n is not None and r["from"] <= n <= r["to"]:
                column, n = r["column"], n + FOREIGN
                break
        hit = short = None
        # A column that ends one book and opens the next has a chunk for each, and
        # a phrase cut short can stand in the wrong one: "Why is it that" (Problems).
        own = by_col.get(column, [])
        find = _find_phrase if len(own) == 1 else _find_whole
        for i in own:
            try:
                off = find(chunks[i]["text"], phrase)
            except ShortMatch as exc:      # unless the whole phrase stands across the cut
                short, off = exc, -1
            if off >= 0:
                hit = (chunks[i]["id"], off)
                break
        if not hit and n is not None:
            for i in by_col.get(column, []):
                off = _pin_across_cut(chunks, i, phrase, n)
                if off is not None:
                    pinned.append((chunks[i]["id"], n, off, ref))
                    break
            else:
                if short:
                    raise ShortMatch(f"anchors: {rel}: {ref}: {short}") from None
                missing.append(ref)
        elif hit and n is not None:
            line_ms.setdefault(hit[0], []).append((n, hit[1]))
        else:
            missing.append(ref)
    # A pinned tick is a guess at a column edge; a tick found in place is not.
    # Drop a pin whose line is already placed, that shares a placed tick's
    # offset (the gutter would keep one), or that puts the lines out of order.
    for cid, n, off, ref in pinned:
        found = line_ms.get(cid, [])
        order = (orders or {}).get(cid.split(":")[-1])
        at = (lambda x: order.index(x) if x in order else x) if order else (lambda x: x)
        if any(m == n or o == off or (at(m) < at(n)) != (o < off) for m, o in found):
            missing.append(ref)
        else:
            line_ms.setdefault(cid, []).append((n, off))
    if missing:
        print(f"  anchors: {len(missing)} unresolved: {missing[:8]}")
    return line_ms


def _pin_across_cut(chunks: list[dict], i: int, phrase: str, n: int) -> int | None:
    """Tick offset in chunks[i] for line `n`'s anchor when the proportional
    column cut moved its phrase out of the chunk, or None if it cannot be
    placed. The chunk is searched joined with its neighbours in the same book,
    so a phrase that straddles a cut is found whole. A phrase that starts in
    this chunk keeps its place. One in the column after is an end-of-column line
    (e.g. 11b38) and pins to this column's last sentence boundary. One that
    starts in the column before places only line 1, at offset 0: any later line
    pinned there would land on line 1's tick and vanish, so it keeps its
    interpolated tick instead. The tick never goes into the neighbour's chunk:
    the reader would label it with that column."""
    own = chunks[i]
    near = lambda j: chunks[j]["text"] if 0 <= j < len(chunks) and chunks[j]["book"] == own["book"] else ""
    before = near(i - 1)
    start = len(before) + 1
    # The whole phrase, not _find_phrase's short prefixes: a four-word prefix
    # can recur in a neighbour and stand in for words the text no longer has.
    m = re.search(_phrase_pattern(phrase),
                  f"{before} {own['text']} {near(i + 1)}")
    if not m:
        return None
    off = m.start()
    if off < start:
        return 0 if n == 1 else None
    if off < start + len(own["text"]):
        return off - start
    bounds = [m.end() for m in re.finditer(r'[.?!][")\']?\s', own["text"])]
    return bounds[-1] if bounds else len(own["text"])


_BEKKER = re.compile(r"^(\d{1,4}[ab])(\d{1,3})$")


def _find_whole(text: str, phrase: str) -> int:
    """Offset of the whole of `phrase` in `text`, across line ends, or -1."""
    m = re.search(_phrase_pattern(phrase), text)
    return m.start() if m else -1


class ShortMatch(ValueError):
    """An anchor's first words stand in its column, and the rest does not follow."""


def _find_phrase(text: str, phrase: str) -> int:
    """Offset of `phrase` in `text`, or of the most of its first words (four at
    least) that end `text`, where the proportional column cut split the phrase
    across two chunks. Returns -1 if even a 4-word prefix is absent. First words
    that stand anywhere else, or twice, raise ShortMatch: the phrase and the
    text have parted, and four words found elsewhere are not its line.

    Anchor phrases are stored whitespace-COLLAPSED (see
    tools/gloss_map_to_anchors.py `_phrase`), so a phrase spanning a paragraph
    break carries a space where the prose has a newline and no amount of
    prefix-shortening finds it — every prefix straddles the break too. Matching
    on `\\s+` between words fixes 66 of the 68 anchors that genuinely failed to
    resolve corpus-wide (HA 24, Phys 24, DA 8, Mete 3, ...), which were being
    written off as column straddles. The remaining 2 are real straddles.
    """
    off = _find_whole(text, phrase)
    if off >= 0:
        return off
    words = phrase.split()
    for k in range(len(words) - 1, 3, -1):
        hits = list(re.finditer(_phrase_pattern(words[:k]), text))
        if len(hits) == 1 and not text[hits[0].end():].strip():
            return hits[0].start()
        if hits:
            raise ShortMatch(f"only the first {k} words of {phrase!r} are in the column's text, "
                             f"{'more than once' if len(hits) > 1 else 'and not at its end'}")
    return -1


def _inject_real_ticks(chunks: dict[str, list[dict]], anchors_rel: str,
                       label: str) -> None:
    """Replace each overlay piece's interpolated gutter with REAL Bekker ticks
    located by hand-keyed anchors. `anchors` is a YAML list of
    {bekker: "2a4", at: "verbatim phrase"}; the phrase is found in the piece of
    its Bekker column and becomes a real tick at that offset. Dense anchors give
    a secondary/third translation the same precise gutter the primary gets from
    _resolve_anchors. Pieces with no anchor render as a single un-numbered row."""
    entries = _anchor_entries(anchors_rel)
    _no_number_twice(anchors_rel, entries)
    for pieces in chunks.values():           # drop the proportional interpolation
        for p in pieces:
            p["bekker"] = []
    missing = []
    for e in entries:
        ref = str(e["bekker"]).strip()
        m = _BEKKER.match(ref)
        if not m:
            missing.append(ref)
            continue
        column, line = m.group(1), int(m.group(2))
        phrase = e["at"].strip()
        # Segment ids are "{book}:{column}", so the old `chunks[f"1:{column}"]`
        # only ever matched book 1 — every anchor in books 2+ fell through to the
        # any-piece scan below. Match on the column suffix instead, which also
        # picks up both pieces of a mid-column book start (DA's 424b).
        own = [p for sid, ps in chunks.items() if sid.endswith(f":{column}") for p in ps]
        # The whole phrase in any piece, before its first words at the end of one.
        hit = next(((p, off) for p in own if (off := _find_whole(p["text"], phrase)) >= 0), None)
        try:
            hit = hit or next(((p, off) for p in own if (off := _find_phrase(p["text"], phrase)) >= 0), None)
        except ShortMatch as exc:
            raise ShortMatch(f"anchors: {anchors_rel}: {ref}: {exc}") from None
        if not hit:
            # The phrase spilled past the proportional column cut. Do NOT drop the
            # tick into another column's piece: pieces carry no column of their
            # own, so the reader would label it with the host column and cite the
            # wrong Bekker line — and two such ticks sharing a line number would
            # silently overwrite each other. Pin it to the end of its own column,
            # as _resolve_anchors does for the same case.
            if not own:
                missing.append(ref)
                continue
            p = own[-1]
            bounds = [m.end() for m in re.finditer(r'[.?!][")\']?\s', p["text"])]
            hit = p, bounds[-1] if bounds else len(p["text"])
        p, off = hit
        p["bekker"] = [t for t in p["bekker"] if t["n"] != line]
        p["bekker"].append({"n": line, "offset": off, "real": True})
        p["bekker"].sort(key=lambda t: t["offset"])
    if missing:
        print(f"  {label} anchors: {len(missing)}/{len(entries)} unresolved: {missing[:10]}")
    else:
        print(f"  {label} anchors: all {len(entries)} resolved")
    _some_number(anchors_rel, sum(len(p["bekker"]) for ps in chunks.values() for p in ps))


def _attach_tables(chunks: dict[str, list[dict]], cfg: dict) -> None:
    """Attach structured diagram tables (sources/<dir>/tables.json, a list of
    {bekker, rows}) to the overlay piece that owns each table's Bekker line, so
    the reader can render them as grids (e.g. Ackrill's squares of opposition).
    The piece is the one carrying a real tick at that line."""
    if not cfg.get("dir"):
        return
    path = SOURCES_DIR / cfg["dir"] / "tables.json"
    if not path.exists():
        return
    for tbl in json.loads(path.read_text(encoding="utf-8")):
        m = _BEKKER.match(str(tbl["bekker"]).strip())
        if not m:
            continue
        column, line = m.group(1), int(m.group(2))
        # Same "{book}:{column}" id shape as _inject_real_ticks — a hardcoded
        # book 1 would silently drop every table in books 2+.
        for p in [p for sid, ps in chunks.items() if sid.endswith(f":{column}") for p in ps]:
            if any(t["n"] == line for t in p.get("bekker", [])):
                p.setdefault("tables", []).append({"n": line, "rows": tbl["rows"]})
                break


def build_overlay(spine: dict, chapters: list[dict], cfg: dict,
                  work_id: str | None = None) -> dict[str, list[dict]]:
    """A secondary/third translation as chapter-anchored overlay pieces
    ({seg_id: [{chapter, text, cont, bekker, tables?}]}), with a dense real-anchor
    gutter. Prefers a gloss-aligner map (every-5-line ticks) when one exists for
    this work/version; falls back to the hand-keyed anchors.yaml. With
    `anchor_cuts: true` the anchors file places both the column breaks and the
    numbers, whatever map exists (cut_at_anchors)."""
    from .stage1_ross import _load_align_map
    if cfg.get("anchor_cuts"):
        chunks = cut_at_anchors(spine, chapters, _load_prose(cfg), cfg["anchors"])
        _attach_tables(chunks, cfg)
        return chunks
    align_map = _load_align_map(work_id, cfg["id"]) if work_id else {}
    chunks = build_chunks(spine, chapters, _load_prose(cfg), align_map or None)
    if cfg.get("anchors") and not align_map:
        _inject_real_ticks(chunks, cfg["anchors"], cfg.get("id", "overlay"))
    _attach_tables(chunks, cfg)
    return chunks


def _moved_lines(entries: list[dict]) -> dict[str, dict]:
    """The manifest's `moved_lines` by column, {column: {runs, away}}: the runs
    printed in it out of order, and its own lines printed in another column.
      {column, from, to, before}        the run stands before that line
      {column, from, to, into, before}  the same, in the column `into`, or at its
                                        end without a `before`
      {column, by_number: true}         only the Greek is out of order"""
    moved: dict[str, dict] = {}

    def at(col: str) -> dict:
        return moved.setdefault(col, {"runs": [], "away": []})

    for r in entries:
        home = at(r["column"])
        if r.get("by_number") is True:
            continue
        run = {k: r[k] for k in ("from", "to", "before") if k in r or not r.get("into")}
        if into := r.get("into"):
            at(into)["runs"].append({**run, "column": r["column"]})
            home["away"].append({"from": r["from"], "to": r["to"], "column": into})
        else:
            home["runs"].append(run)
    return moved


def _moved_orders(moved: dict[str, dict], spine: dict) -> dict[str, list[int]]:
    """{column: its lines in the order the translation prints them} for the
    manifest's `moved_lines`; a column the work lacks raises."""
    lines = {s["column"]: [l["n"] for l in s["lines"]] for s in spine["segments"]}
    if unknown := sorted(set(moved) - set(lines)):
        raise ValueError(f"moved lines: no such column: {unknown}")
    if idle := [col for col, m in moved.items() if not m["runs"] and not m["away"]
                and lines[col] == sorted(lines[col])]:
        raise ValueError(f"moved lines: by_number, but the Greek keeps the numbers too: {idle}")
    for col, m in moved.items():
        foreign = [r for r in m["runs"] if r.get("column")]
        if len(home := {r["column"] for r in foreign}) > 1:
            raise ValueError(f"moved lines: {col} takes lines from {sorted(home)}; one column is the most")
        for r in foreign:
            if gap := set(range(r["from"], r["to"] + 1)) - set(lines[r["column"]]):
                raise ValueError(f"moved lines: {r['column']} has no line {sorted(gap)}")
    return {col: printed_order(lines[col], **m) for col, m in moved.items()}


def _check_moved(english: dict, spine: dict, moved: dict[str, dict]) -> None:
    """Every declared run holds a placed number, and in a column with moved
    lines the numbers run in the declared order and no other."""
    lines = {s["id"]: [l["n"] for l in s["lines"]] for s in spine["segments"]}
    for c in english["chunks"]:
        if (m := moved.get(c["column"])) is None:
            continue
        for r in m["runs"]:
            if not any(t["real"] and r["from"] <= t["n"] <= r["to"] and t.get("column") == r.get("column")
                       for t in c["bekker"]):
                raise ValueError(f"moved lines: no anchor in {c['column']}{r['from']}-{r['to']}")
        if back := runs_back(c["bekker"], lines[c["id"]], **m):
            raise ValueError(f"moved lines: {c['column']} runs back at {back}")


def _column_starts(rel: str, prose: dict[tuple[int, int], str],
                   opens: dict[str, int] | None = None,
                   every: bool = True) -> tuple[dict, list]:
    """The `{column}1` (and `cut: true`) entries of an anchors file as the align-map build_chunks
    cuts on ({"book:chapter": {"anchors": [...]}}): each phrase is located in the
    chapter prose, so a column's English begins where its first Bekker line does
    instead of at a proportional estimate. Also returns (book, column, pattern,
    citation) per break, for build_english to confirm each one took. A phrase that is not
    in the prose exactly once raises: a break must not quietly fall back to the
    proportional cut.

    A column that opens below line 1 (Rh. Al. 1420b5, De Plantis 815b10) has no
    `{column}1` entry; its break is the entry marked `cut: true`, which keeps its
    own citation and the flag build_chunks looks for. An unmarked entry there
    only places a tick.

    `opens` ({column: line}) names the columns that open on a moved line (Ross's
    1029b opens at line 3): the break is that line's entry, and line 1, which
    stands further down, is none. With `every` false only those columns, and
    the entries marked `cut: true`, are cut."""
    opens = opens or {}
    entries = _anchor_entries(rel)
    listed = {str(e["bekker"]).strip() for e in entries}
    if lacking := [f"{col}{n}" for col, n in opens.items() if f"{col}{n}" not in listed]:
        raise ValueError(f"anchor cuts: {rel}: no entry for {lacking}, the first line moved lines "
                         "leave in its column")
    amap: dict[str, dict] = {}
    breaks, bad = [], []
    for e in entries:
        m = _BEKKER.match(str(e["bekker"]).strip())
        # line 1, or an entry marked `cut: true`: the first line of a column
        # that opens below line 1 (Rh. Al. 1420b5, under the end of the Rhetoric)
        if not m:
            continue
        cut = e.get("cut") is True
        if (first := opens.get(m.group(1))) is not None:
            cut = int(m.group(2)) == first
        elif not cut and not (every and m.group(2) == "1"):
            continue
        if first is not None and not cut:
            continue
        pattern = _phrase_pattern(e["at"])
        hits = [(key, h.start()) for key, text in prose.items()
                for h in re.finditer(pattern, text)]
        if len(hits) != 1:
            bad.append(f"{m.group(0)} ({len(hits)} matches)")
            continue
        (book, chap), off = hits[0]
        amap.setdefault(f"{book}:{chap}", {"anchors": []})["anchors"].append(
            {"citation": m.group(0), "offset": off, "confidence": "certain",
             "cut": cut})
        breaks.append((book, m.group(1), pattern, m.group(0)))
    if bad:
        raise ValueError(f"anchor cuts: {rel}: phrase not found exactly once: {bad}")
    return amap, breaks


def _numbers_inside(rel: str) -> set[str]:
    """The entries marked `inside: true`: a column's line 1 that stands some words into
    the chapter that opens the column, because the translator opens the chapter with a
    later line's words (MA 698a1: "Elsewhere we have investigated in detail | the
    movement of animals")."""
    entries = yaml.safe_load((SOURCES_DIR / rel).read_text(encoding="utf-8")) or []
    return {str(e["bekker"]).strip() for e in entries if e.get("inside") is True}


def _inside_opening_chapter(chunks: list[dict], book: int, col: str, pattern: str) -> bool:
    """Does the column open with a chapter, and hold the phrase in that chapter?"""
    c = next((c for c in chunks if (c["book"], c["column"]) == (book, col)), None)
    heads = [m["offset"] for m in c["markers"] if m["kind"] == "section"] if c else []
    if not heads or heads[0] != 0:
        return False
    end = heads[1] if len(heads) > 1 else len(c["text"])
    return re.search(pattern, c["text"][:end]) is not None


def _no_number_twice(rel: str, entries: list[dict]) -> None:
    """A citation given twice in an overlay's anchors file would print its number
    twice. (A primary prints a line once, whatever its file says: _resolve_anchors.)"""
    seen: set[str] = set()
    refs = [str(e["bekker"]).strip() for e in entries if e.get("number") is not False]
    if twice := sorted({r for r in refs if r in seen or seen.add(r)}):
        raise ValueError(f"anchors: {rel}: numbered twice: {twice}")


def anchor_places(rel: str, prose: dict) -> list[tuple]:
    """(key, offset, column, line) of every numbered entry of an anchors file, by
    the whole phrase in `prose` ({key: text}). A phrase that is not there exactly
    once raises; one with `number: false` only places a break."""
    places, bad = [], []
    entries = _anchor_entries(rel)
    _no_number_twice(rel, entries)
    for e in entries:
        m = _BEKKER.match(str(e["bekker"]).strip())
        pattern = _phrase_pattern(e["at"])
        hits = [(key, h.start()) for key, text in prose.items() for h in re.finditer(pattern, text)]
        if not m or len(hits) != 1:
            bad.append(f"{e['bekker']} ({len(hits)} matches)")
        elif e.get("number") is not False:
            places.append((*hits[0], m.group(1), int(m.group(2))))
    if bad:
        raise ValueError(f"anchor cuts: {rel}: phrase not found exactly once: {bad}")
    return places


def cut_at_anchors(spine: dict, chapters: list[dict], prose: dict[tuple[int, int], str],
                   rel: str) -> dict[str, list[dict]]:
    """Overlay pieces (build_chunks' shape) with `anchor_cuts: true`: each
    column's English begins at its line-1 entry in the anchors file, and every
    entry is a real tick where its phrase stands in the prose. A phrase that is
    not there exactly once, or a break that did not take, raises; a column that
    opens with the anchor's chapter needs no break. An entry whose
    words fall in another column's English is reported and gets no tick."""
    amap, breaks = _column_starts(rel, prose)
    chunks = build_chunks(spine, chapters, prose, amap)
    column = {s["id"]: (s["book"], s["column"]) for s in spine["segments"]}
    opens: dict[tuple[int, str], dict] = {}
    spans: dict[tuple[int, int], list[tuple]] = {}   # chapter -> (start, end, column, piece)
    for seg in spine["segments"]:                    # reading order
        for p in chunks.get(seg["id"], []):
            p["bekker"] = []
            body = p["text"].lstrip()
            if not body:
                continue
            opens.setdefault(column[seg["id"]], p)
            done = spans.setdefault((seg["book"], int(p["chapter"])), [])
            start = prose[seg["book"], int(p["chapter"])].index(body, done[-1][1] if done else 0)
            done.append((start, start + len(body), seg["column"], p))
    if missed := [ref for book, col, pattern, ref in breaks
                  if not (p := opens.get((book, col)))
                  or not (re.match(pattern, p["text"].lstrip()) if p["cont"] else re.search(pattern, p["text"]))]:
        raise ValueError(f"anchor cuts: {rel}: {missed} did not become column breaks")

    astray, placed = [], 0
    for key, off, column_, n in anchor_places(rel, prose):
        for start, end, col, p in spans.get(key, []):
            if start <= off < end and col == column_:
                lead = len(p["text"]) - len(p["text"].lstrip())
                p["bekker"].append({"n": n, "offset": lead + off - start, "real": True})
                placed += 1
                break
        else:
            astray.append(f"{column_}{n}")
    _some_number(rel, placed)
    for pieces in chunks.values():
        for p in pieces:
            p["bekker"].sort(key=lambda t: t["offset"])
    print(f"  {rel}: {len(breaks)} column breaks, {placed} numbers"
          + (f"; {len(astray)} outside their column: {astray}" if astray else ""))
    return chunks


def _load_paragraphs(cfg: dict, prose: dict[tuple[int, int], str]) -> dict[tuple[int, int], list[dict]]:
    """Paragraph openings {(book, chapter): [entry, ...]} from the optional
    sources/<dir>/paragraphs.yaml (see tools/place_paragraphs.py). Each entry's
    `at` must be whole words of our text at its `offset`: a source edit that
    moves the prose must stop the build, not scatter the breaks. An empty or
    non-string `at` would match anywhere, and a repeated entry would break twice."""
    path = SOURCES_DIR / cfg["dir"] / "paragraphs.yaml" if cfg.get("dir") else None
    if not path or not path.exists():
        return {}
    entries = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    if not entries:
        raise ValueError(f"{cfg['dir']}/paragraphs.yaml: no entries")
    out: dict[tuple[int, int], list[dict]] = {}
    bad, seen = [], set()
    for e in entries:
        key = (e["book"], e["chapter"])
        at, off = e["at"], e["offset"]
        words = at.split() if isinstance(at, str) else []
        pattern = r"(?<!\S)" + r"\s+".join(re.escape(w) for w in words) + r"(?!\S)"
        # re clamps a negative position to 0, and False is an int: check both first.
        if (not words or type(off) is not int or off < 0
                or not re.compile(pattern).match(prose.get(key, ""), off)):
            bad.append(f"{key}@{e['offset']}")
            continue
        if (key, e["offset"]) in seen:
            bad.append(f"{key}@{e['offset']} duplicate")
            continue
        seen.add((key, e["offset"]))
        out.setdefault(key, []).append(e)
    if bad:
        raise ValueError(f"{cfg['dir']}/paragraphs.yaml: words not at offset: {bad[:8]}")
    return out


def build_english(manifest: Manifest, spine: dict, chapters: list[dict],
                  cfg: dict) -> dict:
    """Primary English chunks (EnglishChunk shape) from an archive translation."""
    prose = _load_prose(cfg)
    # `anchor_cuts: true` (Lin): column breaks come from the anchors file's
    # line-1 entries rather than from the proportional estimate.
    # `moved_lines`: runs of lines this translation prints out of order, and,
    # as {column, by_number: true}, columns where the Greek does and it does not.
    moved = _moved_lines(cfg.get("moved_lines", []))
    orders = _moved_orders(moved, spine)
    lowest = {s["column"]: min(l["n"] for l in s["lines"]) for s in spine["segments"]}
    opens = {col: order[0] for col, order in orders.items() if order[0] != lowest[col]}
    cuts = bool(cfg.get("anchor_cuts"))
    amap, breaks = (_column_starts(cfg["anchors"], prose, opens, cuts)
                    if cuts or moved else (None, []))
    pieces = build_chunks(spine, chapters, prose, amap)
    paragraphs = _load_paragraphs(cfg, prose)
    placed = 0
    read_to: dict[tuple[int, int], int] = {}  # how far each chapter's pieces have got

    chunks: list[dict] = []
    for seg in spine["segments"]:
        text = ""
        markers: list[dict] = []
        para_start = False
        for p in pieces.get(seg["id"], []):
            if text and not text.endswith(" "):
                text += " "
            if not p["cont"]:  # a chapter that begins in this column → heading anchor
                markers.append({"kind": "section", "n": p["chapter"], "offset": len(text),
                                **({"later": True} if p.get("later") else {})})
            # Pieces are slices of the chapter's prose in order, so a chapter
            # offset rebases through where this piece starts in that prose. One
            # that falls on a column cut opens the column's row: count it, no marker.
            key = (seg["book"], int(p["chapter"]))
            body = p["text"].lstrip()
            start = prose[key].index(body, read_to.get(key, 0)) if key in prose else 0
            read_to[key] = start + len(body)
            base = len(text) + len(p["text"]) - len(body)
            if not text and p.get("para"):
                para_start = True
            for e in paragraphs.get(key, []):
                if start <= e["offset"] < start + len(body):
                    placed += 1
                    if base + e["offset"] - start == 0:
                        para_start = True
                    else:
                        markers.append({"kind": "paragraph", "n": "",
                                        "offset": base + e["offset"] - start})
            text += p["text"]
        chunks.append({
            "id": seg["id"], "book": seg["book"], "column": seg["column"],
            "text": text, "notes": [], "markers": markers,
            **({"paraStart": True} if para_start else {}),
        })

    wanted = sum(len(v) for v in paragraphs.values())
    if placed != wanted:
        raise ValueError(f"{cfg['dir']}/paragraphs.yaml: {wanted - placed} of {wanted} "
                         "entries landed in no chunk")
    if wanted:
        print(f"  {cfg['dir']}/paragraphs.yaml: {placed} paragraph breaks")

    # build_chunks keeps a proportional cut wherever an anchored one would not
    # advance (out of text order, or its column is not in that chapter), so
    # confirm each column really begins at its anchor.
    by_col = {(c["book"], c["column"]): c["text"] for c in chunks}
    inside = _numbers_inside(cfg["anchors"]) if breaks else set()
    missed = [ref for book, col, pattern, ref in breaks
              if not re.match(pattern, by_col.get((book, col), "").lstrip())
              and not (ref in inside and _inside_opening_chapter(chunks, book, col, pattern))]
    if missed:
        raise ValueError(f"anchor cuts: {cfg['anchors']}: {missed} did not become "
                         "column breaks")

    line_ms = {}
    if cfg.get("anchors"):
        line_ms = _resolve_anchors(cfg["anchors"], chunks, orders, moved)
        _some_number(cfg["anchors"], len(line_ms))
    english = {
        "work": manifest.work_id,
        "source": cfg.get("dir") or cfg.get("source", ""),
        "translation": cfg["name"],
        "chunks": [c for c in chunks if c["text"].strip()],
        "chapters": chapters,
        "_line_ms": line_ms,
    }
    # Dense gutter (tick at every resolved anchor line) when the translation is
    # hand-anchored per Bekker segment; otherwise the plain 5-line cadence.
    add_bekker_gutter(english, spine, dense=bool(cfg.get("anchors")), moved=moved)
    english.pop("_line_ms", None)
    _check_moved(english, spine, moved)
    return english


def run(manifest: Manifest, spine: dict, chapters: list[dict]) -> tuple[Path, Path]:
    eng_cfg = manifest.data["english"]
    english = build_english(manifest, spine, chapters, eng_cfg["primary"])
    stage1_italics.attach(english, eng_cfg["primary"], _load_prose(eng_cfg["primary"]))
    out_dir = BUILD_DIR / "stage1"
    out_dir.mkdir(parents=True, exist_ok=True)
    eng_path = out_dir / "english_chunks.json"
    write_json(eng_path, english)
    align_path = out_dir / "alignment.json"
    write_json(align_path, build_alignment(spine, english))
    # Secondary (compare) translation fills the same slot as Ross does for EN.
    # Always (re)write ross_chunks.json so a prior EN build can't leak through
    # this shared scratch file; empty when the work has only one translation.
    sec = eng_cfg.get("secondary")
    ross = build_overlay(spine, chapters, sec, manifest.work_id) if sec else {}
    write_json(out_dir / "ross_chunks.json", ross)
    # Optional third translation (e.g. Categories: Ackrill alongside Edghill +
    # Taylor). Same overlay shape; emitted to third_chunks.json. Always rewritten
    # (empty when absent) so a prior work's third overlay can't leak through.
    third = eng_cfg.get("third")
    third_chunks = build_overlay(spine, chapters, third, manifest.work_id) if third else {}
    write_json(out_dir / "third_chunks.json", third_chunks)
    run_overlays(manifest, spine, chapters)
    return eng_path, align_path


def run_overlays(manifest: Manifest, spine: dict, chapters: list[dict]) -> dict:
    """Build any *additional* overlay translations (the 4th onward, beyond the
    english/ross/third slots) declared as `english.overlays: [cfg, ...]`, and
    write them keyed by translation id to build/stage1/overlays.json
    ({id: {seg_id: [pieces]}}). Each is an archive chapter-marker overlay (same
    build_overlay path as ross/third), so a work can carry an unbounded number of
    chapter-anchored secondary translations. Always (re)written — empty {} when a
    work declares none — so a prior work's overlays can't leak through the shared
    scratch file. Requires the grc chapter spine; with no chapters (no override)
    overlays are skipped.
    """
    out_dir = BUILD_DIR / "stage1"
    out_dir.mkdir(parents=True, exist_ok=True)
    overlays: dict[str, dict] = {}
    cfgs = (manifest.data.get("english") or {}).get("overlays") or []
    if cfgs and chapters:
        for cfg in cfgs:
            overlays[cfg["id"]] = build_overlay(spine, chapters, cfg, manifest.work_id)
    write_json(out_dir / "overlays.json", overlays)
    return overlays
