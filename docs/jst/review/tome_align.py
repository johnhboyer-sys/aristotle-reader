"""Our text (VN with every ledger edit made) set on the printed lines by one alignment over
the whole tome, not column by column.

column_page.align_column takes a column's words from the line build's placement of VN's
tokens (map_lines); where that placement is off by a line or a column, the column's words
are not ours to align, and the line check reports text differences that are placement
(12-10: 450 of tome 1's lines held none of our words).  Here the print's lines, in reading
order, and our words, section by section, are aligned once (compare_vn_ocr.opcodes: unique
4-gram anchors, difflib between them), so a word goes to the line the print has it on.

place() rules:
  - a line-end hyphen joins the next line's first word only (that may be the next column's
    or page's first line); a line no reader read breaks the join ("com-" / "" / "An vero").
    Where the reader missed the hyphen, the halves join if they make one of our words and
    are not both words of ours ("re" / "gulis" for "regulis"); a hyphen does not join two
    words of ours that make none ("Caietani-" / "Omnes": a stop read as a hyphen).
  - equal words: the print word's line; our word split where the print splits it.
  - a replaced run (kraken's misreading, or VN's error): each of our words takes the line of
    the print word at the same place in the run, so a misread first word stays on its line.
  - our extra words: the line of the word before them (after a split word, its rest's line).
  - a run of RUN or more of our words beyond what the print has there (a line the line list
    lacks, an excluded page, a heading kraken did not read) goes on no line: it is returned
    apart, after the line before it, and the print words of that block go without ours.
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "corrections"), str(HERE.parent / "compare")]
import build_ledger as B  # noqa: E402
import compare_vn_ocr as C  # noqa: E402

RUN = 6      # about a printed line's words


def key(w):
    return B.key(re.sub(r"[^\w]", "", B.vnconv(w)))


def letters(w):
    """Letters and digits (æ counts two, as vnconv spells it; a superscript note mark none)."""
    return sum(c.isalpha() or c in "0123456789" for c in B.vnconv(w))


WORDMARKS = "§—–"    # marks that stand as words of the text ("q. 6. § 2.", "speciem, — Sed")


def akey(w):
    """The alignment key: key(w); for § or a dash standing alone, the mark; None for a word of
    other marks alone."""
    return key(w) or "".join(c for c in w if c in WORDMARKS) or None


def split_at(w, cut):
    """Where our word w breaks after `cut` letters (letters() counting), or None when no letter
    follows.  A cut inside a ligature (the reader's "pra-" / "eter" for "præ-" / "ter") falls
    after it."""
    n = 0
    for j, c in enumerate(w):
        n += letters(c)
        if n >= cut:
            return j + 1 if letters(w[j + 1:]) else None
    return None


def place(ours, plines, breaks=()):
    """ours: [(word, edit state)]; plines: each printed line's words, in reading order;
    breaks: indexes of lines no hyphen joins onto (a page left out comes before them).
    Returns ({line index: [(word, edit state, matched)]}, [(line before, [(word, edit state)])])."""
    vocab = {key(w) for w, _ in ours}
    pw = []      # (word, line of its first part, letters in the first part or None, line of the rest)
    for li, ws in enumerate(plines):
        for n, w in enumerate(ws):
            h = pw[-1][0] if pw else ""
            if n == 0 and pw:
                h = unfuse([h])[0]                 # a margin number fused after the hyphen
            joins = (n == 0 and pw and pw[-1][2] is None and pw[-1][1] == li - 1 and li not in breaks
                     and letters(w))                 # a line of marks alone is a speck, not the rest
            if (joins and h.endswith("-") and letters(h)
                    and not (key(h) in vocab and key(w) in vocab and key(h) + key(w) not in vocab)):
                pw[-1] = (h[:-1] + w, li - 1, letters(h[:-1]), li)
            elif (joins and letters(h) and key(h) + key(w) in vocab
                  and not (key(h) in vocab and key(w) in vocab)):
                pw[-1] = (h + w, li - 1, letters(h), li)     # the reader missed the hyphen ("re" for "re-")
            elif akey(w) is not None:
                pw.append((w, li, None, None))
            # a word of other marks alone ("«", a speck read as ".") is no partner for our words
    # a word of other marks alone has no key: it would match any other such word, so it matches none
    ops = C.opcodes([akey(w) or f"\0o{i}" for i, (w, _) in enumerate(ours)], [akey(x[0]) for x in pw])
    line_of, matched, cut, rest = ([None] * len(ours) for _ in range(4))
    apart = [False] * len(ours)
    for tag, i1, i2, j1, j2 in ops:
        if tag in ("delete", "replace") and (i2 - i1) - (j2 - j1) >= RUN:
            for i in range(i1, i2):
                apart[i] = True
        elif tag == "equal":
            for d in range(i2 - i1):
                x = pw[j1 + d]
                line_of[i1 + d], matched[i1 + d], cut[i1 + d], rest[i1 + d] = x[1], True, x[2], x[3]
        elif tag == "replace":
            for t in range(i2 - i1):
                x = pw[j1 + (t * (j2 - j1)) // (i2 - i1)]
                line_of[i1 + t], matched[i1 + t] = x[1], False
                if i2 - i1 == j2 - j1:          # one for one: a misread split word still splits
                    cut[i1 + t], rest[i1 + t] = x[2], x[3]
    at = [split_at(w, cut[i]) if cut[i] else None for i, (w, _) in enumerate(ours)]
    last = 0
    for i in range(len(ours)):
        if line_of[i] is None:
            line_of[i] = last
        last = rest[i] if at[i] else line_of[i]
    by_line, runs = {}, []
    for i, (w, st) in enumerate(ours):
        if apart[i]:
            if i == 0 or not apart[i - 1]:
                runs.append(((rest[i - 1] if at[i - 1] else line_of[i - 1]) if i else -1, []))
            runs[-1][1].append((w, st))
            continue
        if at[i]:
            k = at[i]           # our own hyphen at the cut ("ex-professo") is the print's
            by_line.setdefault(line_of[i], []).append((w[:k].rstrip("-") + "-", st, bool(matched[i])))
            by_line.setdefault(rest[i], []).append((w[k:].lstrip("-"), st, bool(matched[i])))
        else:
            by_line.setdefault(line_of[i], []).append((w, st, bool(matched[i])))
    return by_line, runs


def load_moves(tome):
    """build_ledger's moves for a tome (scan/work/ledger-moves.json)."""
    import column_page as CP
    return [m for m in json.load(open(CP.W / "ledger-moves.json")) if m["tome"] == tome]


def held_runs(span, d, n=8):
    """The share of the span's runs of n words (case and punctuation set aside) that d holds."""
    norm = lambda s: re.findall(r"\w+", s.casefold())
    sw, dw = norm(span), norm(d)
    runs = [tuple(sw[i:i + n]) for i in range(len(sw) - n + 1)]
    have = {tuple(dw[i:i + n]) for i in range(len(dw) - n + 1)}
    return sum(r in have for r in runs) / len(runs) if runs else 0


def pieces_of(vn, edits, moves):
    """VN's text in our order, [(sid, a, b)]: section by section, with each move's span [o0, o1)
    taken out of section src and set after offset `at` of section dst.  Stops if two moves
    share a section; if the span no longer reads as it did (its head and its tail) or no
    longer ends a paragraph or its section; if dst no longer reads the anchor right before
    `at`, or `at` is no longer a paragraph's end or its section's; if dst already holds the
    span's head or tail, or half its runs of eight words (moved already, perhaps as
    corrected); or if an edit crosses the cut, is an insertion at one of its edges, or
    starts or crosses at the paste point (one that ends there, before it, is made, and the
    span follows it)."""
    pieces = {sid: [(sid, 0, len(sec["text"]))] for sid, sec in vn.sections.items()}
    used = set()
    for m in moves:
        src, dst, o0, o1, at = m["src"], m["dst"], m["o0"], m["o1"], m["at"]

        def stop(why):
            raise SystemExit(f"move {m['id']}: {why}")
        if src == dst or {src, dst} & used:
            stop(f"sections {src} and {dst}: another move uses one of them (not supported)")
        used |= {src, dst}
        t, d = vn.sections[src]["text"], vn.sections[dst]["text"]
        span = t[o0:o1]
        if not span.startswith(m["head"]):
            stop(f"section {src} at {o0} no longer reads {m['head']!r}")
        if not span.endswith(m["tail"]):
            stop(f"section {src} before {o1} no longer reads {m['tail']!r}")
        if o1 != len(t) and t[o1:o1 + 2] != "\n\n":
            stop(f"section {src} at {o1} is no longer a paragraph's end")
        if at > len(d) or not d[:at].endswith(m["anchor"]) or at < len(d) and d[at:at + 2] != "\n\n":
            stop(f"section {dst} at {at} no longer reads {m['anchor'][-30:]!r} before it, at a paragraph's end")
        if m["head"].strip() in d or m["tail"].strip() in d or held_runs(span, d) >= 0.5:
            stop(f"section {dst} already holds the moved text")
        for e in edits:
            if (e["sid"] == src and (e["o0"] < o0 < e["o1"] or e["o0"] < o1 < e["o1"] or e["o0"] == e["o1"] in (o0, o1))
                    or e["sid"] == dst and (e["o0"] == at or e["o0"] < at < e["o1"])):
                stop(f"an edit at the move's edge: {e}")
        pieces[src] = [(src, 0, o0), (src, o1, len(t))]
        pieces[dst] = [(dst, 0, at), (src, o0, o1), (dst, at, len(d))]
    return [p for sid in vn.sections for p in pieces[sid]]


def ours_of(vn, edits, moves=None):
    """Our words for the whole tome, in our order (pieces_of), as column_page shows them.
    moves: build_ledger's ledger-moves.json by default; [] for none."""
    import column_page as CP
    if moves is None:
        moves = load_moves(vn.tome)
    out = []
    for sid, a, b in pieces_of(vn, edits, moves):
        if a == b:
            continue
        s, tag = CP.corrected(vn, sid, a, b, edits)
        out += [(w, st) for w, st in CP.words(s, tag) if w.strip("#")]
    return out


def stretches(vn, toks, pieces):
    """The pieces (pieces_of) that VN tokens (indices into vn.toks: a column's) fall in, in
    our order, each narrowed to the tokens' stretch: [(sid, a, b, piece's start, piece's end)]."""
    where = {}
    for i, (sid, pa, pb) in enumerate(pieces):
        where.setdefault(sid, []).append((pa, pb, i))
    got = {}
    for t in toks:
        _, sid, o0, o1 = vn.toks[t]
        i = next(i for pa, pb, i in where[sid] if pa <= o0 < pb)
        a, b = got.get(i, (o0, o1))
        got[i] = (min(a, o0), max(b, o1))
    return [(pieces[i][0], a, b, pieces[i][1], pieces[i][2]) for i, (a, b) in sorted(got.items())]


def reading_order(lines):
    """The page's lines in the order the print reads them.  Columns are read in turn (L, then
    R), except where a heading runs across both: its halves stand at one height, each after a
    gap of more than 1.8 line spacings in its column.  There the page is cut into bands, read
    upper L, upper R, then lower L, lower R (t1 pdf p. 793: "SUMMA TEXTUS | UTRIUSQUE LIBRI").
    A line with no box keeps its place after the line before it.  Pages keep their order."""
    import statistics
    pages, order = {}, []
    for ln in lines:
        if ln["page"] not in pages:
            pages[ln["page"]] = []; order.append(ln["page"])
        pages[ln["page"]].append(ln)
    out = []
    for p in order:
        pl = pages[p]
        cuts = []
        boxed = {c: sorted((l for l in pl if l["col"] == c and l.get("_y") is not None), key=lambda l: l["_y"])
                 for c in ("L", "R")}
        firsts = {}
        for c, col in boxed.items():
            sp = [b["_y"] - a["_y"] for a, b in zip(col, col[1:])]
            if len(sp) >= 4:
                med = statistics.median(sp)
                firsts[c] = ([(a["_y"], b["_y"]) for a, b in zip(col, col[1:]) if b["_y"] - a["_y"] > 1.8 * med], med)
        if len(firsts) == 2:
            (gl, ml), (gr, mr) = firsts["L"], firsts["R"]
            for la, lb in gl:
                for ra, rb in gr:
                    if abs(lb - rb) < 0.5 * min(ml, mr) and max(la, ra) < min(lb, rb):
                        cuts.append(min(lb, rb) - 0.5 * min(ml, mr))
        band, last = {}, {}
        for ln in pl:                      # the line build's order: column by column
            y = ln.get("_y")
            b = sum(y >= c for c in cuts) if y is not None else last.get(ln["col"], 0)
            band[id(ln)] = last[ln["col"]] = b
        colrank = {"F": 0, "L": 1, "R": 2}
        out += sorted(pl, key=lambda l: (band[id(l)], colrank.get(l["col"], 3)))   # stable: line order kept
    return out


def edge_numbers(col, words, raw):
    """The line build's words for a printed line, with a citation number put back where its
    gutter-number stripper (compare_vn_ocr.strip_gutter_numbers) took it: the reader's raw
    line has one more word at the gutter edge (an L line's end, an R line's start), a number
    with a period or comma ("q. 95.", t1 pdf p. 186 L 8).  Reiser's margin numbers are bare
    ("10"); those stay out.  Any other difference: the line build's words stand."""
    if col == "L" and len(raw) == len(words) + 1 and raw[:-1] == words and re.match(r"^\d{1,4}[.,]{1,2}$", raw[-1]):
        prev = raw[-2] if len(raw) > 1 else "x"      # a number alone on the line: no citation
        # a citation follows a stop ("q. 95.") or a citation word ("in 6."); after a plain word
        # it is a note mark kraken read as a number ("dicetur 1." for "dicetur.¹")
        if prev[-1:] in ".,)" or prev.lower().strip(".,") in CITE:
            return words + [raw[-1]]
    if col == "R" and len(raw) == len(words) + 1 and raw[1:] == words and re.match(r"^\d{1,2}[.,]$", raw[0]):
        return [raw[0]] + words      # three digits: a margin number fused to one ("401." for "40", "1.")
    return words


CITE = {"in", "ad", "et", "q", "art", "lect", "cap", "c", "n", "dist", "p", "disp", "sect", "tract", "lib", "l",
        "num", "pag", "col", "v", "s", "d", "opusc", "quodl", "textu", "text"}


def margin_only(words):
    """A printed "line" that is only one of Reiser's margin numbers (bare, 1-2 digits; a stray
    ; or : or superscript from the reader): no text."""
    return len(words) == 1 and re.fullmatch(r"[;:]?\d{1,2}[:¹²³]?", words[0]) is not None


def unfuse(words):
    """A line's words with a margin number fused after its last word's hyphen dropped
    ("defi-3o", "ter-o" for "defi-", "ter-": the line build strips such a number only when
    the reader read it as digits)."""
    if words and re.search(r"[^\W\d_][-¬][\doO]{1,2}$", words[-1]):
        return words[:-1] + [re.sub(r"(?<=[-¬])[\doO]{1,2}$", "", words[-1])]
    return list(words)


def glue_marks(words):
    """A token with no letters or digits joined to its word: an opening mark («, „, () to the
    word after, any other to the word before.  The print sets « Homo est » with spaces and
    VN «Homo est»; which is right is house style, not the reading."""
    out, pending = [], ""
    for w in words:
        if any(c.isalpha() or c in "0123456789" for c in w):     # not "²": a note mark
            out.append(pending + w); pending = ""
        elif all(c in "«„“‚‘([" for c in w):
            pending += w
        elif out:
            out[-1] += w
        else:
            pending += w
    if pending:
        if out:
            out[-1] += pending
        else:
            out.append(pending)
    return out
