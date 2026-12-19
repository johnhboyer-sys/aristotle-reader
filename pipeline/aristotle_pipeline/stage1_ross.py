"""Stage 1c: second English translation (W. D. Ross) from the MIT Internet
Classics Archive HTML, distributed across the Bekker columns.

Unlike the Rackham TEI (which carries Bekker page/line milestones), the Ross
text is plain prose divided only by book and chapter — every chapter begins
with a bare number on its own line. We parse it to {(book, chapter): prose},
then spread each chapter's prose across the Bekker columns its Greek spans,
proportionally to each column's share of the chapter's Greek lines and snapped
to sentence boundaries so a column break never splits a sentence. The result
mirrors the Rackham per-segment structure so the reader can show either
translation; Ross is chapter-anchored (no per-line Bekker gutter).
"""

from __future__ import annotations

import html
import json
import re
from collections import defaultdict
from pathlib import Path

import yaml

from .config import BUILD_DIR, SOURCES_DIR
from .stage1_common import join_paragraph_parts, write_json

# Confidence levels the aligner produces that we trust as *real* Bekker ticks
# (vs. pure interpolation). Validated on NE Book 1 review: chapter/column/
# half_column at these levels read good; "uncertain" is downgraded to approximate.
_REAL_CONF = {"certain", "reliable", "confirmed"}  # confirmed = verifier-placed (gloss aligner)

_TAG = re.compile(r"<[^>]+>")
# Some Wikisource-fetched archive sources (the O. F. Owen Organon volumes) carry
# Parsoid transclusion spans whose `data-mw='[…]'` attribute holds JSON for the
# page-number templates — and that JSON contains literal `>` and apostrophes
# (e.g. "Owen's"), which break the inline-tag strip above and leak the attribute
# tail into the visible prose as a `{"template":…}` run ending at the malformed
# tag's `>`. Once the inner <span> strings have been stripped, the only `>` left
# in such a run is that closing one, so each run is `{"template":…>`; drop them
# (with any leading quote/comma/bracket JSON punctuation) and close the gap.
_MW_TRANSCLUSION = re.compile(r'[\s",\[\]]*\{"template":.*?>\s*', re.S)
# A line ends a sentence (so a following blank line is a real paragraph break,
# not a soft-wrap) if it ends with terminal punctuation, allowing a trailing
# closing quote/paren/bracket, and any footnote markers after it
# ("receptacle.[^2]", "passage.[^39]]").
_ENDS_SENT = re.compile(r"[.?!:](?:\[\^[\w.*†]+\])*[\"'’”)\]]?(?:\[\^[\w.*†]+\])*\s*$")
def _ends_sentence(line: str) -> bool:
    return bool(_ENDS_SENT.search(line))
_ROSS_DIR = SOURCES_DIR / "ross"
# Sentence boundary in English prose: end punctuation (+ optional closing
# quote/paren) followed by whitespace.
_SENT = re.compile(r"[.?!][\"')\]]?\s")

# A chapter marker on its own line. The MIT Internet Classics Archive uses a few
# styles: a bare number (Ross's NE), "Part N" (Smith's De Anima, Ross's
# Metaphysics), or "Part <Roman>" (Jowett's Politics). Each is matched to a
# capture group holding the chapter number (Arabic or Roman).
_CHAPTER_MARKERS = {
    "number": re.compile(r"\d{1,2}"),
    "part": re.compile(r"Part\s+(\d{1,3})"),
    "part_roman": re.compile(r"Part\s+([IVXLC]+)"),
}

_ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
# A quotation opener dangling at the end of a prose line (`he says:- "`,
# `he says, "`). Used when strip_quote_repeats is on: the next line's leading
# `"` is the real opener, not a verse/paragraph repeat.
_DANGLING_OPENER = re.compile(r'[,:;-]\s*"$')
# Chapter-convention furniture close: a line-final `"` after sentence
# punctuation (optional space). Genuine closes at odd parity keep this mark.
_LINE_FINAL_CLOSE = re.compile(r'[.?!]\s*"$')


def _join_para(buf: list) -> str:
    """Join a buffer of text lines and None-sentinels (paragraph breaks) into
    a prose string with `\n` at each paragraph boundary and no leading/trailing
    newlines."""
    return join_paragraph_parts(buf, split_words=True)


def _marker_int(s: str) -> int:
    """A chapter marker's value: an Arabic number as-is, else Roman numerals."""
    if s.isdigit():
        return int(s)
    total = prev = 0
    for ch in reversed(s):
        v = _ROMAN[ch]
        total += -v if v < prev else v
        prev = max(prev, v)
    return total


def _book_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="replace")
    raw = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", raw, flags=re.S | re.I)
    m = re.search(r"<body.*?</body>", raw, flags=re.S | re.I)
    body = m.group(0) if m else raw
    # Inline tags are NOT line/paragraph breaks — drop them (don't convert to a
    # newline). The MIT archive HTML prefixes EVERY soft-wrapped line with a
    # `<a name="N"></a>` Bekker anchor; turning those into newlines made the
    # parser read every wrapped line as its own paragraph (one `\n` per line),
    # so the real paragraph structure (a `<br><br>` only at true paragraph
    # starts) was drowned out. Stripping inline tags first leaves `<br><br>` as
    # the sole paragraph delimiter, matching MIT's displayed divisions.
    body = re.sub(r"</?(a|span|i|b|em|strong|sup|sub|font)\b[^>]*>", "", body, flags=re.I)
    text = html.unescape(_TAG.sub("\n", body))
    # Excise any leaked Parsoid data-mw template runs (see _MW_TRANSCLUSION).
    # Guarded so it's a strict no-op for every source that doesn't carry them.
    if '{"template":' in text:
        text = _MW_TRANSCLUSION.sub(" ", text)
        text = re.sub(r"[ \t]{2,}", " ", text)
    return text


# The archive wraps every page in navigation, and a long work is served across
# several pages — so the furniture repeats MID-DOCUMENT, each time followed by a
# fresh "Translated by" line. It is noise to excise, not an end marker: cutting
# the document at the first block would have thrown away the second half of De
# Sensu.
#
# The old strip looked for the phrases as contiguous strings, but the page wraps
# them ("Browse and\nComment"), so it missed and cut instead at "Buy Books" —
# below the links — leaving "THE END Table of Contents Home Browse and Comment
# Search" inside the translation of 14 works, visible in the reader.
#
# Two or more nav items in a row are required, so a lone legitimate "Search" or
# "Home" in the prose is safe. Case-sensitive: "THE END" is the archive's
# marker, "the end" is Aristotle's telos, 326 times over.
# Unambiguous on their own — none of these is ever Aristotle.
_NAV_STRONG = re.compile(
    r"(?:-?\bTHE\s+END\b-?"
    r"|Table\s+of\s+Contents"
    r"|Browse\s+and\s+Comment"
    r"|Buy\s+Books(?:\s+and\s+CD-ROMs)?"
    # A copyright YEAR, not a bare ©: the Mechanica translation uses © as a
    # label for a geometric point, and "©[^\n]*" ate 2,845 words of Aristotle.
    r"|©\s*\d{4}(?:\s*-\s*\d{4})?)"
)
# Ordinary words, so only dropped where two or more stand together — which is
# what is left once the strong items around them are gone. "Together" must
# allow whitespace-only lines between the words: the archive's footer puts a
# \xa0 line under each nav word and blank-line runs between them, so a strict
# consecutive-lines match never fired and the last chapter of every book ended
# "Home Search Help".
_NAV_WEAK = re.compile(
    r"(?:(?:^|\n)[ \t\xa0]*(?:Home|Search|Help)[ \t\xa0]*(?=\n|$)"
    r"(?:\n[ \t\xa0]*(?=\n|$))*){2,}"
)
# The page header repeats at every page break inside a long work. The FIRST one
# is the landmark parse_book uses to skip the title page, so only later ones go.
_PAGE_HEADER = re.compile(r"\n[ \t]*Translated\s+by[^\n]*")
# These do end the document — they only ever appear once, at the bottom.
_DOC_ENDS = (re.compile(r"Commentary:"), re.compile(r"How\s+to\s+cite"))


def _strip_furniture(txt: str) -> str:
    """Drop the web page's own chrome, wherever in the file it falls."""
    for pattern in _DOC_ENDS:
        m = pattern.search(txt, 200)
        if m:
            txt = txt[:m.start()]
    txt = _NAV_STRONG.sub("", txt)
    txt = _NAV_WEAK.sub("\n", txt)
    return _PAGE_HEADER.sub("", txt)


def _is_line_initial_quote(lines: list[str], j: int) -> bool:
    """Non-blank line starting with `"`, len>1, immediately preceded by a blank."""
    ln = lines[j]
    if not ln or not ln.startswith('"') or len(ln) <= 1:
        return False
    return j == 0 or not lines[j - 1]


def _closer_shaped(ln: str) -> bool:
    """A lone `"` line, or the line's first `"` is line-final after [.?!]."""
    if ln == '"':
        return True
    first = ln.find('"')
    return first == len(ln) - 1 and bool(_LINE_FINAL_CLOSE.search(ln))


def _lookahead_keep_opener(lines: list[str], i: int, pat: re.Pattern) -> bool:
    """Even-parity line-initial `"`: True if a genuine verse opener.

    Scan forward, skipping later line-initial-`"` candidates. A paragraph
    boundary, chapter marker, or EOF means a convention repeat (strip). The
    first other line that contains `"` decides: closer-shaped after skipping
    at least one candidate → keep; anything else → strip.
    """
    skipped = 0
    last_nonblank = lines[i]
    for j in range(i + 1, len(lines)):
        ln = lines[j]
        if pat.fullmatch(ln):
            return False
        if not ln:
            if last_nonblank and _ends_sentence(last_nonblank):
                return False
            continue
        last_nonblank = ln
        if _is_line_initial_quote(lines, j):
            skipped += 1
            continue
        if '"' not in ln:
            continue
        return _closer_shaped(ln) and skipped >= 1
    return False


def _drop_final_furniture(ln: str, parity: int) -> str:
    """Drop a line-final sentence-quote when it would close nothing (even parity)."""
    if not _LINE_FINAL_CLOSE.search(ln):
        return ln
    body = ln[: ln.rfind('"')]
    if (parity + body.count('"')) % 2 == 0:
        return body.rstrip()
    return ln


def _apply_quote_repeats(ln: str, i: int, lines: list[str], buf: list,
                         prev_blank: bool, parity: int,
                         pat: re.Pattern) -> tuple[str | None, int]:
    """Strip MIT-archive repeat quotes from one line. None = drop the line.

    Returns (line or None, extra parity delta from mutating `buf`).
    """
    extra = 0
    if ln == '"':
        if not buf:
            return None, 0  # chapter-opening furniture
        if parity % 2 == 1:
            return ln, 0  # genuine close
        last = next((x for x in reversed(buf) if x is not None), None)
        if last is not None and last.endswith((",", ":", ";", "-")):
            return ln, 0  # detached dangling opener (`Parmenides:` + lone `"`)
        return None, 0  # furniture close
    if ln.startswith('"') and len(ln) > 1 and (prev_blank or not buf):
        if parity % 2 == 1:
            last = next((x for x in reversed(buf) if x is not None), None)
            if last is not None and _DANGLING_OPENER.search(last):
                for k in range(len(buf) - 1, -1, -1):
                    if buf[k] is not None:
                        buf[k] = buf[k][: buf[k].rfind('"')].rstrip()
                        extra = -1
                        break
            else:
                ln = ln[1:].lstrip()
        elif '"' in ln[1:] or not _lookahead_keep_opener(lines, i, pat):
            # A second `"` on the same line means the leading mark cannot be a
            # verse opener whose close lies downstream — it is a convention
            # repeat (`"And elsewhere he says that:- "`: the trailing dangler
            # is the real opener). Strip the leading mark.
            ln = ln[1:].lstrip()
    ln = _drop_final_furniture(ln, parity + extra)
    return ln, extra


def parse_book(path: Path, marker: str = "number", *,
               strip_quote_repeats: bool = False) -> dict[int, str]:
    """{chapter_number: prose} for one archive book file. Chapters start with a
    standalone marker line (bare number, or "Part N") in ascending sequence;
    stray numbers in the prose (years, counts) aren't alone on a line in
    sequence and are ignored.

    `strip_quote_repeats` drops the MIT Internet Classics Archive's
    verse/paragraph repeat quotation marks (a convention unique to Ross's
    Metaphysics). Off, the parse is unchanged.
    """
    pat = _CHAPTER_MARKERS[marker]
    txt = _book_text(path)
    i = txt.find("Translated by")
    if i >= 0:
        txt = txt[i:]
    txt = _strip_furniture(txt)
    chapters: dict[int, str] = {}
    cur: int | None = None
    buf: list = []
    started = False
    prev_blank = True
    parity = 0
    lines = [l.strip() for l in txt.split("\n")]
    for i, ln in enumerate(lines):
        m = pat.fullmatch(ln)
        if m:
            num = _marker_int(m.group(m.lastindex or 0))
            if (cur is None and num == 1) or (cur is not None and num == cur + 1):
                if cur is not None:
                    chapters[cur] = _join_para(buf)
                cur, buf, started = num, [], True
                prev_blank = True
                parity = 0
                continue
        orig_empty = not ln
        if started:
            if ln:
                if strip_quote_repeats:
                    stripped, extra = _apply_quote_repeats(
                        ln, i, lines, buf, prev_blank, parity, pat
                    )
                    if stripped is None:
                        prev_blank = False
                        continue
                    parity += extra
                    ln = stripped
                    parity += ln.count('"')
                buf.append(ln)
            elif buf and buf[-1] is not None and _ends_sentence(buf[-1]):
                # A blank line is a paragraph break only when the preceding line
                # actually ends a sentence. Some archive sources (e.g. the Beare
                # Parva Naturalia) put a blank line after EVERY soft-wrapped line,
                # which would otherwise make each ~70-char line its own paragraph;
                # a mid-clause wrap (ends on a comma/word) is joined, not broken.
                buf.append(None)  # paragraph break sentinel
        prev_blank = orig_empty
    if cur is not None:
        chapters[cur] = _join_para(buf)
    return chapters


def parse_translation(src_dir: Path, books: int, marker: str = "number", *,
                      strip_quote_repeats: bool = False) -> dict[tuple[int, int], str]:
    """{(book, chapter): prose} across an archive translation's book files."""
    out: dict[tuple[int, int], str] = {}
    for n in range(1, books + 1):
        path = src_dir / f"book-{n:02d}.html"
        if not path.exists():
            continue
        for ch, text in parse_book(
            path, marker, strip_quote_repeats=strip_quote_repeats
        ).items():
            out[(n, ch)] = text
    return out


def parse_ross() -> dict[tuple[int, int], str]:
    """{(book, chapter): prose} across all ten Ross book files."""
    return parse_translation(_ROSS_DIR, 10, "number")


def _snap_word(text: str, off: int) -> int:
    """Snap a char offset to the nearest word start (so a gutter tick never
    splits a word)."""
    off = max(0, min(off, len(text)))
    if off <= 0 or off >= len(text):
        return off
    if text[off] == " ":
        return off + 1
    # Already a word start: nothing to snap. The search below looks for spaces
    # only, so a paragraph boundary ("\n", how the prose marks one) reads as
    # mid-word and drags the tick onto the paragraph's *second* word — which is
    # what happened to Ostwald's 1095b10 once the quoted verse lost the
    # blockquote marker that had been standing in for the break.
    if text[off - 1].isspace():
        return off
    left = text.rfind(" ", 0, off)
    right = text.find(" ", off)
    cands = [c + 1 for c in (left, right) if c != -1]
    return min(cands, key=lambda c: abs(c - off)) if cands else off


def _ross_ticks(text: str, line_ns: list[int]) -> list[dict]:
    """Bekker line ticks down a Ross slice. Ross carries no Bekker milestones,
    so every tick is an estimate (real=False): the slice spans the Greek lines
    `line_ns` of its column, and ticks at the Greek cadence (line 1, then every
    5th) are placed proportionally by character offset, word-snapped."""
    L = len(text)
    if not line_ns or L == 0:
        return []
    first, last = line_ns[0], line_ns[-1]
    if last <= first:
        return [{"n": first, "offset": 0, "real": False}]
    start5 = ((first + 4) // 5) * 5
    targets = list(range(start5, last + 1, 5))
    if first <= 1 and 1 not in targets:
        targets.insert(0, 1)
    ticks, seen = [], set()
    for t in targets:
        off = _snap_word(text, round((t - first) / (last - first) * L))
        off = max(0, min(off, L))
        if off in seen:
            continue
        seen.add(off)
        ticks.append({"n": t, "offset": off, "real": False})
    ticks.sort(key=lambda x: x["offset"])
    return ticks


def _snap(text: str, target: int, low: int) -> int:
    """A cut position > `low`, near `target`, preferring a sentence boundary,
    then a word boundary, so a column break falls between sentences/words."""
    target = max(low + 1, min(target, len(text)))
    bounds = [m.end() for m in _SENT.finditer(text) if low < m.end() <= len(text)]
    cand = [b for b in bounds]
    if cand:
        best = min(cand, key=lambda b: abs(b - target))
        if best > low:
            return best
    sp = text.rfind(" ", low + 1, target)
    if sp > low:
        return sp + 1
    sp = text.find(" ", target)
    if sp > low:
        return sp + 1
    return target


def _chapter_segments(spine: dict, chapters: list[dict]):
    """Per book, walk segments in order and assign each Greek line to the
    running chapter, yielding {chapter_global_index: [(segment_id, column,
    [line_n, ...]), ...]} in document order, plus {global_index: (book, chapter)}.
    The line numbers let each Ross slice carry an interpolated Bekker gutter."""
    # Order chapters per book by their Greek start (column then line).
    by_book: dict[int, list[dict]] = defaultdict(list)
    for ch in chapters:
        by_book[ch["book"]].append(ch)

    segs_by_book: dict[int, list[dict]] = defaultdict(list)
    for seg in spine["segments"]:
        segs_by_book[seg["book"]].append(seg)

    result: dict[int, list[tuple[str, str, list[int]]]] = defaultdict(list)
    chapter_key: dict[int, tuple[int, int]] = {}  # global idx -> (book, chapter)
    gidx = 0
    for book, chs in by_book.items():
        segs = segs_by_book[book]
        col_order = {seg["column"]: i for i, seg in enumerate(segs)}
        chs_sorted = sorted(chs, key=lambda c: (col_order.get(c["column"], 0), int(c["line"])))
        # Each chapter gets a global index; record its (book, chapter).
        idx_of = {}
        for c in chs_sorted:
            idx_of[c["chapter"]] = gidx
            chapter_key[gidx] = (book, int(c["chapter"]))
            gidx += 1
        # Boundaries as (col_index, line) for advancing the running chapter.
        bounds = [(col_order.get(c["column"], 0), int(c["line"]), idx_of[c["chapter"]]) for c in chs_sorted]
        bi = 0
        cur = bounds[0][2] if bounds else None
        for ci, seg in enumerate(segs):
            run: list[int] = []
            for line in seg["lines"]:
                # Advance to the last chapter whose start is <= (ci, line.n).
                while bi + 1 < len(bounds) and (bounds[bi + 1][0], bounds[bi + 1][1]) <= (ci, line["n"]):
                    if run:
                        result[cur].append((seg["id"], seg["column"], run))
                        run = []
                    elif cur is not None and cur not in result:
                        # `cur` shares its exact (column, line) start with the next
                        # chapter, so it never collected a Greek line — a zero-span
                        # chapter (De Mirabilibus' one-sentence marvels align onto a
                        # single spine word). Register an empty placement here so its
                        # archive prose is still emitted; build_chunks would otherwise
                        # skip the chapter entirely and blank it in the reader.
                        result[cur].append((seg["id"], seg["column"], []))
                    bi += 1
                    cur = bounds[bi][2]
                run.append(line["n"])
            if run and cur is not None:
                result[cur].append((seg["id"], seg["column"], run))
    return result, chapter_key


def _load_align_map(work_id: str, version_id: str) -> dict:
    """The aligner's standoff map {("book:chapter"): {anchors:[...]}} if present.
    Prefers the durable gloss map under `alignment-results/<version>/` (every
    5-line tick anchored), then a build-dir gloss map, then the older milestoned
    map. Absent → empty, and we fall back to pure proportional interpolation."""
    repo = Path(__file__).resolve().parents[2]
    candidates = [
        repo / "alignment-results" / version_id / f"{work_id}_{version_id}_gloss_map.json",
        BUILD_DIR / "align" / f"{work_id}_{version_id}_gloss_map.json",
        BUILD_DIR / "align" / f"{work_id}_{version_id}_map.json",
    ]
    for path in candidates:
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except (ValueError, OSError):
                return {}
    return {}


def _apply_anchor_phrases(align_map: dict, anchors_rel: str,
                          prose: dict[tuple[int, int], str]) -> dict:
    """A copy of `align_map` with each line in sources/<anchors_rel> moved to its
    phrase, as a `certain` anchor (added where the map has none). The phrases are
    the rule placements (docs/level-columns/bekker-tick-rules.md); the map's
    other lines stay as the gloss aligner left them. A phrase that is not found
    exactly once in the prose raises: a stale file must not pass as applied."""
    out = {k: {**v, "anchors": [dict(a) for a in v.get("anchors", [])]}
           for k, v in align_map.items()}
    entries = yaml.safe_load((SOURCES_DIR / anchors_rel).read_text(encoding="utf-8")) or []
    bad = []
    for e in entries:
        cit, phrase = str(e["bekker"]).strip(), str(e["at"])
        pattern = r"\s+".join(re.escape(w) for w in phrase.split())
        hits = [(k, m.start()) for k, text in prose.items() for m in re.finditer(pattern, text)]
        if len(hits) != 1:
            bad.append(f"{cit} ({len(hits)} matches)")
            continue
        (book, chap), off = hits[0]
        rec = out.setdefault(f"{book}:{chap}", {"anchors": []})
        rec["anchors"] = [a for a in rec["anchors"] if a["citation"] != cit]
        rec["anchors"].append({"citation": cit, "offset": off, "confidence": "certain",
                               **({"cut": True} if e.get("cut") is True else {})})
        rec["anchors"].sort(key=lambda a: a["offset"])
    if bad:
        raise ValueError(f"{anchors_rel}: phrases not found exactly once: {', '.join(bad)}")
    return out


def _real_ticks(piece: str, lns: list[int], column: str,
                anchors: dict[str, dict], piece_start: int) -> list[dict]:
    """Bekker ticks for a translation piece, upgrading the column-start (line 1)
    and line-20 ticks to `real` where the alignment map has a confident anchor
    for them; the rest stay interpolated. `piece_start` is the piece's offset in
    the chapter's prose, so map offsets can be rebased into the piece."""
    by_n = {t["n"]: t for t in _ross_ticks(piece, lns)}
    # Upgrade every cadence tick (line 1 + each 5th) that has a confident anchor
    # in the gloss map; the rest stay interpolated estimates.
    for n, t in by_n.items():
        a = anchors.get(f"{column}{n}")
        if not a:
            continue
        rel = a["offset"] - piece_start
        if 0 <= rel <= len(piece):
            t["offset"] = _snap_word(piece, rel)
            t["real"] = True
    return sorted(by_n.values(), key=lambda t: t["offset"])


def build_chunks(spine: dict, chapters: list[dict],
                 prose: dict[tuple[int, int], str],
                 align_map: dict | None = None) -> dict[str, list[dict]]:
    """{segment_id: [{chapter, text, cont}]} for any chapter-keyed prose dict.
    `cont` marks the slice of a chapter that began in an earlier column (a
    continuation block); `para: true` marks a new paragraph at a column cut.
    When `align_map` is present, column boundaries and the
    line 1/20 ticks come from real anchors; otherwise everything is
    proportionally interpolated."""
    seg_chapters, chapter_key = _chapter_segments(spine, chapters)
    ross = prose
    amap = align_map or {}
    by_seg: dict[str, list[dict]] = defaultdict(list)
    for gidx, segs in seg_chapters.items():
        book, chap = chapter_key[gidx]
        text = ross.get((book, chap), "")
        anchors = {a["citation"]: a
                   for a in (amap.get(f"{book}:{chap}") or {}).get("anchors", [])
                   if a.get("confidence") in _REAL_CONF}
        total = sum(len(lns) for _, _, lns in segs) or 1
        # Piece-end offsets: a column's start anchor where confident, else the
        # proportional estimate (kept strictly increasing).
        cuts = [0]
        cum = 0
        for i, (_seg_id, column, lns) in enumerate(segs):
            cum += len(lns)
            if i == len(segs) - 1:
                cuts.append(len(text))
                continue
            nxt_col, nxt_lns = segs[i + 1][1], segs[i + 1][2]
            # a column's start anchor is its line 1, or, where the column opens
            # lower, an anchors-file entry marked `cut: true` (Rh. Al. 1420b5)
            a = anchors.get(f"{nxt_col}1")
            if not a and nxt_lns:
                low = anchors.get(f"{nxt_col}{nxt_lns[0]}")
                a = low if low and low.get("cut") is True else None
            cut = a["offset"] if a else None
            if cut is None or not (cuts[-1] < cut < len(text)):
                cut = _snap(text, round(len(text) * cum / total), cuts[-1])
            cuts.append(cut)
        for i, (seg_id, column, lns) in enumerate(segs):
            raw = text[cuts[i]:cuts[i + 1]]
            lead = len(raw) - len(raw.lstrip())
            piece = raw.strip()
            ticks = _real_ticks(piece, lns, column, anchors, cuts[i] + lead)
            # Preserve a paragraph break that landed on this column cut. parse_book
            # marks paragraph boundaries with '\n', but _snap prefers sentence
            # boundaries for cuts and a paragraph end IS a sentence boundary, so the
            # boundary '\n' would be stripped away here and the break lost. If the
            # whitespace immediately preceding this piece's first character holds a
            # newline, this piece starts a new paragraph — re-add the marker (and
            # shift the word-snapped ticks to match the prepended char).
            # Clamp to len(text): an empty/whitespace-only overlay chapter can make
            # _snap floor a cut at 1 (target = max(low+1, …)) while len(text) is 0,
            # giving non-monotonic cuts and cstart past the end — there is no
            # paragraph break to preserve there, so a clamp is safe.
            cstart = min(cuts[i] + lead, len(text))
            k = cstart
            while k > 0 and text[k - 1].isspace():
                k -= 1
            if i > 0 and "\n" in text[k:cstart]:
                piece = "\n" + piece
                for t in ticks:
                    t["offset"] += 1
            by_seg[seg_id].append({
                "chapter": str(chap),
                "text": piece,
                "cont": i > 0,
                **({"para": True} if i > 0 and piece.startswith("\n") else {}),
                "bekker": ticks,
                "_g": gidx,
            })
    # Keep each segment's pieces in document (chapter) order; drop the sort key.
    out: dict[str, list[dict]] = {}
    for seg_id, pieces in by_seg.items():
        pieces.sort(key=lambda p: p["_g"])
        for p in pieces:
            p.pop("_g", None)
        # The paragraph-break marker above is only meaningful between two
        # pieces rendered back-to-back in the same segment (end of one
        # chapter's text, start of the next). The segment's first piece has
        # nothing before it to break from, so a leading "\n" there is a pure
        # rendering artifact (a stray line break before the first word) —
        # strip it and undo the matching tick-offset shift.
        first = pieces[0]
        if first["text"].startswith("\n"):
            first["text"] = first["text"][1:]
            for t in first["bekker"]:
                t["offset"] -= 1
        out[seg_id] = pieces
    return out


def build_ross_chunks(spine: dict, chapters: list[dict],
                      work_id: str = "EN", version_id: str = "ross") -> dict[str, list[dict]]:
    """{segment_id: [{chapter, text, cont}]} for the NE Ross translation."""
    return build_chunks(spine, chapters, parse_ross(),
                        _load_align_map(work_id, version_id))


def run(manifest, spine: dict, english: dict) -> Path:
    # The secondary (unmarked) translation + its version id come from the
    # manifest's english.secondary block (NE Ross fallback); the aligner map for
    # this work/version, if built, upgrades column/line-20 ticks to real.
    from .align.reference import default_target

    version_id, prose = default_target(manifest.work_id)
    align_map = _load_align_map(manifest.work_id, version_id)
    cfg = (manifest.data.get("english") or {}).get("secondary") or {}
    if cfg.get("anchors"):
        align_map = _apply_anchor_phrases(align_map, cfg["anchors"], prose)
    chunks = build_chunks(spine, english.get("chapters", []), prose, align_map)
    out_dir = BUILD_DIR / "stage1"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "ross_chunks.json"
    write_json(path, chunks)
    return path
