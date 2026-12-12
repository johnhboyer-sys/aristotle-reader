#!/usr/bin/env python3
"""Build the ledger of corrections to Vetera Novis's Latin of the Cursus Philosophicus.

Usage: python3 docs/jst/corrections/build_ledger.py

Reads John's rulings (docs/jst/rulings: vn-adj-p*, spot-vn-wrong-*, probe-p*,
vn-dropped-lines*; never gt-*, machine-agreed-*, sample-30*), the machine
verdicts (machine-vn-wrong-1.jsonl), VN's text, and the printed lines
(scan/work/cmp-kraken/lines.jsonl; on the full-width preface pages the joined
lines in scan/work/fullwidth/lines-read.jsonl).  Writes, next to this script:

  vn-corrections.tsv        one row per correction, in print order
  vn-corrections.json       the same edits as find/replace pairs for VN's JSON
  vn-emended-misprints.tsv  places where Reiser's print has a misprint and VN
                            already has the right word (not corrections)

How a ruled line is compared: the ruled line and two printed lines on each
side (John's reading where he ruled, kraken's elsewhere) are joined at line-end
hyphens and aligned word by word with VN's words for those lines.  Only
differences that rest on a ruled line count.  Words are compared with case
dropped, æ/œ as ae/oe, and VN's stars, headings marks, and note marks and the
print's superscript note numbers removed; accents count.  Punctuation is
compared between words.

The self-test runs every time and fails the build (exit 1) if a known
correction is missing, a known misprint is in the ledger, a placement ruling
on t2 pp. 25-26 made a row, a row differs only by VN's conventions, or an
edit does not apply cleanly.
"""
import os
import collections, csv, difflib, glob, html, json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "docs/jst/compare"))
import compare_vn_ocr as C  # noqa: E402

VN_DIR = ROOT / "sources/john-of-st-thomas-vetera-novis"
LINES = Path(os.environ.get("JST_LINES", VN_DIR / "scan/work/cmp-kraken/lines.jsonl"))   # JST_LINES: try another line build
FULLWIDTH = VN_DIR / "scan/work/fullwidth/lines-read.jsonl"
WW_DIR = VN_DIR / "scan/work/ww"
sys.path.insert(0, str(WW_DIR))
import wwlex  # noqa: E402

RULINGS = ROOT / "docs/jst/rulings"
RULING_GLOBS = ["vn-adj-p*.json", "spot-vn-wrong-*.json", "probe-p*.json", "vn-dropped-lines*.json"]
MACHINE = RULINGS / "machine-vn-wrong-1.jsonl"
HAND = Path(__file__).with_name("hand-fixes.tsv")
# later machine files carry their own "basis" per record (e.g. -2: the ink check, kraken and Opus)
MACHINE_MORE = sorted(RULINGS.glob("machine-vn-wrong-[2-9].jsonl"))
# footnote verdicts: VN's note word by its place, [section, note in section, word in note]
# (docs/jst/sweeps/notes_lines.py), not by a body line
NOTE_FILES = sorted(RULINGS.glob("notes-vn-wrong-*.jsonl"))
OUT = Path(__file__).resolve().parent

# t1 p. 496 R 8 has no card: VN dropped the whole line (eye-skip) and John's
# re-rule of R 7 ("quando", vn-adj-p02-flags.json) rests on it.  HANDOFF-JST.md,
# "Page 2 ruled": "the dropped line R 8 ... must be inserted".
EXTRA = {"t1-p0496-R-08": ("comitatur ipsam naturam ubicum-", "HANDOFF-JST.md (page 2 flags; no card)")}
DROPPED_FILES = ("vn-dropped-lines", "HANDOFF-JST.md")
# unruled lines next to ruled ones whose kraken reading breaks a split word, as read on the
# ink (Claude, 12-08): kraken dropped the hyphen of "indivisibi-" and read "quiddita-" with a colon
SEEN = {"t2-p0664-L-29": "sed per hoc, quod aliqua indivisibi-",
        "t3-p0342-R-34": "semper penetret usque ad quiddita-"}
# pdf pages whose print is not the text VN gives there
EXCLUDE_PAGES = {("t1", "p0093"): "diagram page (the rotuli): VN sets the figure out as a list",
                 ("t1", "p0265"): "misbound leaf: the scan shows Reiser p. 233 where p. 223 belongs; "
                                  "VN supplies p. 223 from Vivès and says so in a note"}

BASIS_JOHN = "John, ruled against the print"
BASIS_MACHINE = "machine: three readers against VN, spot-checked"
STATUS_MISPRINT = "check: print reading may be a misprint VN emended"
COLS = ["n", "vn_part", "vn_section", "vn_context", "vn_reads", "should_read", "kind", "print_location",
        "basis", "source_file", "status", "find", "replace"]

SUPERS = "⁰¹²³⁴⁵⁶⁷⁸⁹"
ALL_LINES = {}   # each tome's lines, footnotes included (the round trip reads them)
UNIT = re.compile(r"(?:[^\W_]|[̀-ͯ])+")
NOT_PUNCT = set("*†#_" + SUPERS)


def key(u):
    u = unicodedata.normalize("NFC", u.lower()).replace("æ", "ae").replace("œ", "oe")
    return u


def punct(g):
    return "".join(c for c in g if not c.isspace() and c not in NOT_PUNCT and not c.isalnum())


def vnconv(s):
    """Print text in VN's conventions: æ as ae, œ as oe, no note numbers, single spaces."""
    s = re.sub(r"Æ(?=[a-zæœ])", "Ae", s).replace("Æ", "AE").replace("æ", "ae")
    s = re.sub(r"Œ(?=[a-zæœ])", "Oe", s).replace("Œ", "OE").replace("œ", "oe")
    s = s.translate({ord(c): None for c in SUPERS})
    return re.sub(r"\s+", " ", s).strip()


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def typo_shaped(pw, vw):
    """The print's form looks like a slip of type for VN's: at most two letters apart,
    and not just another ending of the same word (dubiola/dubia, impermixtae/impermixta:
    a rare form the word lists lack, not a misprint)."""
    p, v = C.fold("".join(pw)), C.fold("".join(vw))
    if lev(p, v) > 2:
        return False
    k = 0
    while k < min(len(p), len(v)) and p[k] == v[k]:
        k += 1
    return not (len(p) - k <= 3 and len(v) - k <= 3)


# ---------------- VN side ----------------

def strip_pos(t):
    """C.strip_notes(t, C.NOTE) with, for each output char, its span in t."""
    out, spans, i = [], [], 0
    while True:
        j = t.find("^[", i)
        if j < 0:
            for c in range(i, len(t)):
                out.append(t[c]); spans.append((c, c + 1))
            break
        for c in range(i, j):
            out.append(t[c]); spans.append((c, c + 1))
        depth, k = 0, j + 1
        while k < len(t):
            if t[k] == "[": depth += 1
            elif t[k] == "]":
                depth -= 1
                if depth == 0: break
            k += 1
        out.append(C.NOTE); spans.append((j, min(k + 1, len(t))))
        i = k + 1
    return out, spans


class VN:
    """VN's text for one tome: tokens as vn_tokens makes them, units (words), and
    where each lies in its section's texts.la."""

    def __init__(self, tome):
        self.tome = tome
        self.vt = C.vn_tokens(VN_DIR, tome)
        self.sections = {}            # sid -> {"part", "file", "text"}
        self.toks = []                # (stripped raw, sid, ostart, oend)
        self.units = []               # dicts
        for part in C.PARTS[tome]:
            fname = f"cursus-philosophicus-thomisticus-{part}.la-en.json"
            d = json.loads((VN_DIR / fname).read_text())

            def walk(xs):
                for x in xs:
                    t = (x.get("texts") or {}).get("la")
                    if t:
                        self._section(t, x["id"], part, fname)
                    walk(x.get("children") or [])
            walk(d["sections"])
        flat = []
        self.vt2tok = []
        for f, raw, part, sid, tail in self.vt:
            self.vt2tok.append(len(flat)); flat.append(raw); flat.extend(tail)
        mine = [t[0] for t in self.toks]
        if flat != mine:
            k = next(i for i, (a, b) in enumerate(zip(flat, mine)) if a != b)
            raise SystemExit(f"{tome}: my VN tokens differ from vn_tokens at {k}: {flat[k]!r} vs {mine[k]!r}")
        self.tok_units = collections.defaultdict(list)
        for ui, u in enumerate(self.units):
            self.tok_units[u["tok"]].append(ui)

    def _section(self, t, sid, part, fname):
        self.sections[sid] = {"part": part, "file": fname, "text": t}
        out, spans = strip_pos(t)
        s = "".join(out)
        if s != C.strip_notes(t, C.NOTE):
            raise SystemExit(f"section {sid}: strip_pos disagrees with strip_notes")
        drop = set()
        for m in re.finditer(r"^#+ ", s, flags=re.M):
            drop.update(range(m.start(), m.end()))
        out = [c for i, c in enumerate(out) if i not in drop]
        spans = [sp for i, sp in enumerate(spans) if i not in drop]
        s = "".join(out)
        prev_unit = None
        for m in re.finditer(r"\S+", s):
            ti = len(self.toks)
            self.toks.append((m.group(), sid, spans[m.start()][0], spans[m.end() - 1][1]))
            for um in UNIT.finditer(m.group()):
                a, b = m.start() + um.start(), m.start() + um.end()
                u = {"text": um.group(), "key": key(um.group()), "sid": sid, "tok": ti,
                     "s0": a, "s1": b, "o0": spans[a][0], "o1": spans[b - 1][1], "gap": None, "gapraw": None}
                if prev_unit is not None:
                    g = s[prev_unit["s1"]:a]
                    prev_unit["gap"], prev_unit["gapraw"] = punct(g), g
                    prev_unit["gap_o"] = (prev_unit["o1"], u["o0"])
                self.units.append(u)
                prev_unit = u
        self._stripped = getattr(self, "_stripped", {})
        self._stripped[sid] = s

    def stripped(self, sid, a, b):
        return self._stripped[sid][a:b].replace(C.NOTE, "")

    def tok_text(self, ti):
        return self.toks[ti][0].replace(C.NOTE, "")


# ---------------- printed lines -> VN tokens ----------------

def load_lines():
    # the full-width preface pages: the joined lines (fullwidth_lines.py, with kraken's
    # reading of the whole line from fullwidth_adjudicate.py) stand in for Tesseract's half-lines
    fw = collections.defaultdict(list)
    if FULLWIDTH.exists():
        for r in map(json.loads, open(FULLWIDTH, encoding="utf-8")):
            fw[(r["tome"], r["page"])].append(r)
    by_tome = collections.defaultdict(list)
    raw_vn = {}   # each line's VN words as the line build wrote them, before full-width pages are joined
    with open(LINES, encoding="utf-8") as f:
        for l in f:
            r = json.loads(l)
            raw_vn[r["id"]] = [w for w, _ in r["vn"]]
            pg = (r["tome"], r["page"])
            if pg in fw:
                rows, fw[pg] = fw[pg], []    # all of the page's joined lines, where its first half-line stood
            else:
                rows = [r]
            for r in rows:
                by_tome[r["tome"]].append({"id": r["id"], "page": r["page"], "col": r["col"], "line": r["line"],
                                           "vn": [w for w, _ in r["vn"]], "ocr": [w for w, _ in r["ocr"]],
                                           "_vnb": r["vn"], "_kind": {"unread": "body"}.get(r.get("kind"), r.get("kind", "body")), "_fw": pg in fw,
                                           "_y": (r.get("lbox") or [0, None])[1], "_h": h(r)})
    if OLD_LINES.exists() and OLD_LINES.resolve() != Path(LINES).resolve():
        for l in open(OLD_LINES, encoding="utf-8"):
            r = json.loads(l)
            if r["id"] in raw_vn and [w for w, _ in r["vn"]] != raw_vn[r["id"]]:
                MOVED[r["id"]] = ([w for w, _ in r["vn"]], raw_vn[r["id"]])
    for tome in by_tome:
        ALL_LINES[tome] = list(by_tome[tome])
        notes = footnote_lines(by_tome[tome])
        FOOTNOTE_IDS.update(notes)
        by_tome[tome] = [ln for ln in by_tome[tome] if ln["id"] not in notes]
    return by_tome


def h(r):
    b = r.get("lbox")
    return b[3] - b[1] if b else None


def footnote_lines(lines):
    """Ids of a column's footnote lines that VN places no words on: every line below
    the footnote rule (a line with no words and under half the body's height), and
    the run at the column's foot in small type (under 0.68 of the page's median body
    line).  Tesseract read them as body lines; kraken's reading of them must never
    stand in for body text (t2 pdf p. 260 R 42 "c. 25. (op. cit. XLI. 374)")."""
    page_h = collections.defaultdict(list)
    cols = collections.defaultdict(list)
    for ln in lines:
        if ln["_h"] and ln["_y"] is not None and not ln["_fw"]:
            cols[(ln["page"], ln["col"])].append(ln)
            if ln["vn"]:
                page_h[ln["page"]].append((ln["_h"], blla(ln)))
    out = set()
    for (page, _), col in cols.items():
        # an unread line's height is blla's box, not the print's type: Tesseract's lines
        # set the body height, unread ones only where the page has no other
        hs = sorted(h for h, u in page_h[page] if not u) or sorted(h for h, _ in page_h[page])
        if not hs:
            continue
        med = hs[len(hs) // 2]
        col.sort(key=lambda ln: ln["_y"])
        rule = next((n for n, ln in enumerate(col) if not ln["ocr"] and not ln["vn"] and ln["_h"] < 0.5 * med
                     and n > len(col) // 2), None)
        below = set(range(rule, len(col))) if rule is not None else set()
        small = lambda ln: ln["_h"] < 0.68 * med
        n, run = len(col) - 1, set()
        while n >= 0 and small(col[n]):
            run.add(n); n -= 1
        # a tall unread line need not end the run (its box, not the type: t1 pdf p. 699 R
        # +u4): read on past it, and take the longer run, tall boxes in it included, only
        # where it holds two or more lines with no VN words (notes, not one short line)
        n, run2, tall = len(col) - 1, set(), set()
        while n >= 0 and (small(col[n]) or blla(col[n])):
            (run2 if small(col[n]) else tall).add(n); n -= 1
        if tall and sum(1 for k in run2 if not col[k]["vn"]) >= 2:
            run = run2 | tall
        below |= run
        out |= {col[n]["id"] for n in below if not col[n]["vn"]}
    return out


def blla(ln):
    """A line found by the unread-line finder (`+uN`, `+tN`): its box is blla's."""
    return bool(re.search(r"\+[ut]\d", ln["id"]))


def apply_hang(by_tome, ruled_text):
    """Where Tesseract boxed no line for a column's last printed line, VN's words for it
    sit at the end of the line above with no box: move them (hang_split) onto a line of
    their own after it (`+hang`), never read, so no ruling or verdict can delete them.
    Elsewhere nothing moves (words at a line's edge often belong to the next printed
    line, which was read); each line records which of its VN words had no box at its
    edges (`edge`), and the row writers protect those (protected_loss).  The printed
    line's words are John's reading where ruled, else kraken's.  Returns the ids whose
    line-end word is split with a hyphen that does not begin VN's word: its other half
    is on the unread line, so neither half can be compared; the caller sets them aside."""
    unsure = set()
    for tome in by_tome:
        lines = by_tome[tome]
        last = {}
        for i, ln in enumerate(lines):
            k = (ln["page"], ln["col"])
            if ln["_kind"] == "body" and not ln["_fw"] and (k not in last or ln["line"] > lines[last[k]]["line"]):
                last[k] = i
        lasts = set(last.values())
        open_above, open_below = unread_sides(lines)
        out = []
        for i, ln in enumerate(lines):
            out.append(ln)
            if ln["_kind"] != "body" or ln["_fw"]:
                continue
            bx = [b is not None for _, b in ln["_vnb"]]
            if i in lasts:
                pw = (ruled_text[ln["id"]].split() if ln["id"] in ruled_text else
                      SEEN[ln["id"]].split() if ln["id"] in SEEN else list(ln["ocr"]))
                keep, hang, sure = hang_split(ln["_vnb"], pw)
                if hang:
                    ln["vn"], bx = keep, bx[:len(keep)]
                    out.append({"id": ln["id"] + "+hang", "page": ln["page"], "col": ln["col"], "line": ln["line"] + 0.5,
                                "vn": hang[1:], "ocr": [w for w in hang if w], "edge": set(range(len(hang) - 1))})
                if not sure:
                    unsure.add(ln["id"])
            ln["edge"] = edge_unboxed(bx, i in open_above, i in open_below)
            ln["nobox"] = {n for n, b in enumerate(bx) if not b}
        for ln in out:
            for k in ("_vnb", "_kind", "_fw", "_y", "_h"):
                ln.pop(k, None)
        by_tome[tome] = out
    return unsure


def unread_sides(lines):
    """Indices of body lines with room for an unread line above them (a column's top,
    or a gap over 1.6 line spacings to the line above) and below them (a column's
    foot, or such a gap below)."""
    cols = collections.defaultdict(list)
    for i, ln in enumerate(lines):
        if ln["_kind"] == "body" and not ln["_fw"] and ln["_y"] is not None:
            cols[(ln["page"], ln["col"])].append(i)
    above, below = set(), set()
    for ix in cols.values():
        ix.sort(key=lambda i: lines[i]["_y"])
    gaps = sorted(lines[b]["_y"] - lines[a]["_y"] for ix in cols.values() for a, b in zip(ix, ix[1:]))
    tome_step = gaps[len(gaps) // 2] if gaps else 0
    for ix in cols.values():
        ys = [lines[i]["_y"] for i in ix]
        d = sorted(b - a for a, b in zip(ys, ys[1:]))
        # a column of a few lines: its own median can be the gap left by the unread line
        step = d[len(d) // 2] if len(d) >= 4 else tome_step
        for n, i in enumerate(ix):
            if n == 0 or ys[n] - ys[n - 1] > 1.6 * step:
                above.add(i)
            if n == len(ix) - 1 or ys[n + 1] - ys[n] > 1.6 * step:
                below.add(i)
    return above, below


def edge_unboxed(boxed, top=True, foot=True):
    """Indices of the words with no box in the runs at a line's start (when `top`)
    and end (when `foot`)."""
    out, i = set(), 0
    while top and i < len(boxed) and not boxed[i]:
        out.add(i); i += 1
    i = len(boxed) - 1
    while foot and i >= 0 and not boxed[i]:
        out.add(i); i -= 1
    return out


def protected_loss(vk, pk, prot):
    """A change that leaves VN fewer words than it had (vk: VN's word keys, pk: the
    print's), where the words lost can be ones with no printed line under them: no
    line read (`prot`: per VN word, True when it maps to no line or sat past the ink
    at a line's edge).  A join of VN's split word (quod si / quodsi) is no loss."""
    lost = len(vk) - len(pk)
    if lost <= 0 or "".join(vk) == "".join(pk):
        return False
    return sum(prot) >= max(1, (lost + 1) // 2)   # half the loss: the unread line's edge word can map to a read line


def stem_norm(w):
    """Lower case, æ/œ written out, VN's * and the hyphen dropped: no j/i or v/u
    folding, which would join the print's conjunc- to VN's coniuncta."""
    return w.lower().replace("æ", "ae").replace("œ", "oe").replace("*", "").rstrip("-")


def rest_after(word, stem):
    """What is left of `word` once the letters of `stem` (stem_norm) are taken from
    its start; None when `word` does not begin with `stem`, or the stem is one letter."""
    fs = stem_norm(stem)
    if len(fs) < 2:
        return None
    for i in range(1, len(word) + 1):
        f = stem_norm(word[:i])
        if f == fs:
            rest = word[i:]
            return rest if C.fold(rest) else None
        if not fs.startswith(f):
            return None
    return None


def hang_split(vnb, pw):
    """A column's last line whose VN words run on past the ink: VN's unboxed words up
    to the printed line's word count stay (the box can miss the line's own last word); the rest move, if the unboxed
    run was at least two.  Returns (VN words for this line, [stem rest, *hanging
    words], sure).  The stem rest ends a word VN gives whole where the print breaks
    it at the line's end; when the print's half does not begin VN's word (letters
    folded: case, æ, VN's *), sure is False and the rest is left empty."""
    words = [w for w, _ in vnb]
    kb = len(vnb)
    while kb and vnb[kb - 1][1] is None:
        kb -= 1
    if len(words) - kb < 2:
        return words, [], True
    k = max(kb, min(len(pw), len(words)))
    if len(words) - k < 1:
        return words, [], True
    rest, sure = "", True
    if pw and pw[-1].endswith(("-", "¬")) and k:
        r = rest_after(words[k - 1], pw[-1][:-1])
        if r is not None:
            rest = r
        elif C.fold(words[k - 1]) != C.fold(pw[-1]):
            sure = False
    return words[:k], [rest] + words[k:], sure


def map_lines(lines, vn, stats):
    """Each printed line's VN pieces, walked in order against vn_tokens: the set of
    VN token indices (vt) on the line.  Pieces that cannot be found are counted."""
    vt = vn.vt
    ptr, pending = 0, None
    for ln in lines:
        ln["toks"] = []
        bad = 0
        pieces = [(raw, C.fold(raw)) for raw in ln["vn"]]
        for pi, (raw, f) in enumerate(pieces):
            if not f:
                continue
            first_half = raw.rstrip("*").endswith("-")
            if pending is not None and vt[pending][0].endswith(f) and vt[pending][0] != f:
                ln["toks"].append(pending); ptr = pending + 1; pending = None
                continue
            pending = None
            nxt = next((g for _, g in pieces[pi + 1:] if g), None)

            def ok(k):
                if k < 0 or k >= len(vt):
                    return False
                t = vt[k][0]
                hit = t == f or (first_half and t.startswith(f) and t != f)
                if not hit:
                    return False
                if k - ptr > 3 and nxt is not None and k + 1 < len(vt):   # far jump: next piece must agree
                    t2 = vt[k + 1][0]
                    return t2 == nxt or t2.startswith(nxt)
                return True
            k = next((k for k in range(ptr, min(ptr + 400, len(vt))) if ok(k)), None)
            if k is None:
                k = next((k for k in range(ptr - 1, max(ptr - 30, -1), -1) if ok(k)), None)
            if k is None:
                bad += 1
                continue
            ln["toks"].append(k)
            if pi in ln.get("edge", ()):
                ln.setdefault("edge_toks", []).append(k)
            if pi in ln.get("nobox", ()):
                ln.setdefault("nobox_toks", []).append(k)
            if first_half and vt[k][0] != f:
                pending = k; ptr = k
            else:
                ptr = k + 1
        ln["unmapped"] = bad
        stats["pieces unmapped"] += bad
        stats["lines with an unmapped VN piece"] += bool(bad)
    place_moves(lines, vn, stats)
    return lines


# ---------------- moves: VN text the print has in another place ----------------

MOVES_TSV = Path(__file__).with_name("moves.tsv")
MOVES_OUT = VN_DIR / "scan/work/ledger-moves.json"
MOVES = {}   # tome -> [resolved move], set by place_moves


def resolve_move(vn, m):
    """A move's VN offsets, from its phrases: the cut (src, o0, o1) runs from the paragraph
    break before cut_from to cut_to's end; the paste point (dst, at) is paste_after's end.
    Stops unless each phrase is once in the tome, the cut runs from a paragraph's start to a
    paragraph's end or its section's, the paste point is a paragraph's end or its section's,
    and the target section does not already hold cut_from (the moved text starts with it)."""
    def find(p):
        return [(sid, x.start()) for sid, sec in vn.sections.items() for x in re.finditer(re.escape(p), sec["text"])]

    def stop(why):
        raise SystemExit(f"move {m['id']}: {why}")
    ph = find(m["paste_after"])
    if len(ph) != 1:
        stop(f"paste_after {m['paste_after']!r} is in VN {len(ph)} times")
    dst, at = ph[0][0], ph[0][1] + len(m["paste_after"])
    cf = find(m["cut_from"])
    if any(sid == dst for sid, _ in cf):
        stop(f"the target section {dst} already holds {m['cut_from']!r}")
    if len(cf) != 1:
        stop(f"cut_from {m['cut_from']!r} is in VN {len(cf)} times")
    src, p0 = cf[0]
    t, d = vn.sections[src]["text"], vn.sections[dst]["text"]
    if p0 < 2 or t[p0 - 2:p0] != "\n\n":
        stop("the cut does not start a paragraph")
    ct = find(m["cut_to"])
    if len(ct) != 1 or ct[0][0] != src or ct[0][1] < p0:
        stop(f"cut_to {m['cut_to']!r} is not once in VN, after cut_from")
    o0, o1 = p0 - 2, ct[0][1] + len(m["cut_to"])
    if o1 != len(t) and t[o1:o1 + 2] != "\n\n":
        stop("the cut does not end a paragraph")
    if at != len(d) and d[at:at + 2] != "\n\n":
        stop("the paste point is not a paragraph's end")
    return {"id": m["id"], "tome": vn.tome, "src": src, "o0": o0, "o1": o1, "dst": dst, "at": at,
            "head": t[o0:o0 + 60], "tail": t[max(o1 - 60, o0):o1], "anchor": d[max(at - 60, 0):at]}


def check_move_edges(moves, edits):
    """Stop on an edit (sid, o0, o1, new) that crosses a move's cut, starts at its start or
    ends at its end, or is an insertion at either end; or that starts or crosses at the
    paste point, or is an insertion there: corrected text would widen it into both pieces,
    or set its words on the wrong side of a seam, and find_replace would make no paste.  An
    edit that ends at the paste point, before it, is made, and the span follows it."""
    for mv in moves:
        a, b = mv["o0"], mv["o1"]
        for e in edits:
            sid, e0, e1 = e[:3]
            if sid == mv["src"] and (e0 < a < e1 or e0 < b < e1 or e0 == a or e1 == b) \
                    or sid == mv["dst"] and (e0 == mv["at"] or e0 < mv["at"] < e1):
                raise SystemExit(f"move {mv['id']}: an edit crosses or touches its edge: {e[:3]}")


def check_ruled_targets(lines, ruled):
    """Stop on a ruled line among a move's target lines that holds none of the move's VN
    words (other VN words there are the line build's, not the print's text): compare_tome
    would make no row of John's ruling, or one against the wrong words, and say so only in a
    count.  Returns {move id: [ruled target lines, those with none of its words]}."""
    got, bad = collections.defaultdict(lambda: [0, 0]), []
    for ln in lines:
        if ln.get("move") and ln["id"] in ruled:
            got[ln["move"]][0] += 1
            if not ln["move_toks"]:
                got[ln["move"]][1] += 1
                bad.append(ln["id"])
    if bad:
        raise SystemExit(f"ruled lines a move's text should be on hold none of its VN words: {bad}")
    return got


def target_ids(spec, lines):
    """The lines of target_lines ("t1-p0564-L-10..L-45 ..."), in the line build's order."""
    rng = []
    for part in spec.split():
        x = re.fullmatch(r"(t\d)-p(\d{4})-([LRF])-(\d+)\.\.([LRF])-(\d+)", part)
        if not x or x.group(3) != x.group(5):
            raise SystemExit(f"moves.tsv: bad target range {part!r}")
        rng.append((int(x.group(2)), x.group(3), int(x.group(4)), int(x.group(6))))
    return [ln for ln in lines if any(ln["page"] == p and ln["col"] == c and a <= ln["line"] <= b for p, c, a, b in rng)]


def place_moves(lines, vn, stats):
    """moves.tsv: VN text the print has in another place (John, 12-11: our text follows the
    print's order).  The span's VN tokens go onto the move's target lines (put_span).  No
    text changes here: this
    lets rulings on the target lines make rows (compare_tome finds VN's words only through
    ln["toks"]).  The anchor is checked first, on the line build's own placement: after_line
    holds the target section's last word before the paste point."""
    MOVES[vn.tome] = []
    if not MOVES_TSV.exists():
        return
    specs = list(csv.DictReader([l for l in open(MOVES_TSV, encoding="utf-8") if not l.startswith("#")], delimiter="\t"))
    for m in specs:
        if m["tome"] != vn.tome:
            continue
        mv = resolve_move(vn, m)
        off = lambda k: vn.toks[vn.vt2tok[k]]          # (raw, sid, o0, o1) of vt token k
        span = [k for k in range(len(vn.vt)) if vn.vt[k][3] == mv["src"] and mv["o0"] <= off(k)[2] < mv["o1"]]
        last = max((k for k in range(len(vn.vt)) if vn.vt[k][3] == mv["dst"] and off(k)[2] < mv["at"]), default=None)
        anchor = next((ln for ln in lines if ln["id"] == m["after_line"]), None)
        if anchor is None or last is None or last not in anchor["toks"]:
            raise SystemExit(f"move {m['id']}: the line build does not put section {mv['dst']}'s last word "
                             f"before the paste point on {m['after_line']}")
        targets = target_ids(m["target_lines"], lines)
        taken = put_span(lines, targets, span, [vn.vt[k][0] for k in span])
        for ln in targets:
            ln["move"] = m["id"]
        mv.update(words=len(span), taken=taken, targets=len(targets), held=sum(bool(ln["toks"]) for ln in targets),
                  after_line=m["after_line"], why=m["why"])
        MOVES[vn.tome].append(mv)
        stats["move: span tokens taken off lines outside the target"] += len(taken)


def put_span(lines, targets, span, words):
    """A move's VN tokens (span, their words in words) onto its target lines, each on one
    line only: off every line that holds one, then aligned with the print's words on the
    target lines (C.opcodes): a VN word goes to its print partner's line, a run in a
    replaced block by its place in the run, and a VN word with no partner to the line of
    the word before it.  Each target line records the span's tokens on it (move_toks).  A
    span token's edge and unboxed marks (edge_toks, nobox_toks) go with the lines outside
    the targets; on a target line the line build's own stay if the token stays there.
    Returns the ids of the lines outside the targets they came off."""
    tset = {id(ln) for ln in targets}
    sset, taken = set(span), []
    for ln in lines:
        if not sset & set(ln["toks"]):
            continue
        if id(ln) not in tset:
            taken.append(ln["id"])
        for f in ("toks", "edge_toks", "nobox_toks"):
            if f in ln and (f == "toks" or id(ln) not in tset):
                ln[f] = [k for k in ln[f] if k not in sset]
    pw = []                                       # the print's words: (fold, target index), halves joined
    for ti, ln in enumerate(targets):
        for w in ln["ocr"]:
            f = C.fold(w)
            if not f:
                continue
            if pw and pw[-1][2] and ti > pw[-1][1]:
                pw[-1] = (pw[-1][0] + f, pw[-1][1], False)
            else:
                pw.append((f, ti, w.endswith("-")))
    line_of, prev = [], 0
    for tag, i1, i2, j1, j2 in C.opcodes(words, [x[0] for x in pw]):
        for i in range(i1, i2):
            if tag == "equal":
                prev = pw[j1 + i - i1][1]
            elif tag == "replace":
                prev = pw[j1 + ((i - i1) * (j2 - j1)) // (i2 - i1)][1]
            line_of.append(prev)
    for k, ti in zip(span, line_of):
        targets[ti]["toks"].append(k)
    for ln in targets:
        ln["toks"].sort()
        ln["move_toks"] = [k for k in ln["toks"] if k in sset]
        for f in ("edge_toks", "nobox_toks"):
            if f in ln:
                ln[f] = [k for k in ln[f] if k not in sset or k in ln["move_toks"]]
    return taken


def move_rows(mv, vn, line_by_id):
    """The move's two rows, numbered after every other: the cut, (src, o0, o1, ""), and the
    paste, (dst, at, at, the span as corrected; find_replace sets it).  vn_reads and
    should_read show the span's first and last six words; the find/replace pair carries it all."""
    words = re.findall(r"\S+", re.sub(r"\^\[[^\]]*\]", "", vn.sections[mv["src"]]["text"][mv["o0"]:mv["o1"]]).replace("#", ""))
    short = " ".join(words[:6]) + " … " + " ".join(words[-6:])
    out = []
    for part, sid, e0, e1, lid in (("cut", mv["src"], mv["o0"], mv["o1"], (mv["taken"] or [mv["after_line"]])[0]),
                                   ("paste", mv["dst"], mv["at"], mv["at"], mv["after_line"])):
        ln, sec = line_by_id[lid], vn.sections[sid]
        out.append({"tome": mv["tome"], "vn_part": Path(sec["file"]).stem.replace(".la-en", ""), "vn_file": sec["file"],
                    "vn_section": sid, "print_location": loc_str(mv["tome"], [ln]),
                    "sort": (mv["tome"], ln["page"], ln["col"], ln["line"], 0), "source_file": MOVES_TSV.name, "lines": [],
                    "vn_context": f"[[{short}]]" if part == "cut" else "… " + " ".join(sec["text"][:e0].split()[-6:]) + " [[]]",
                    "vn_reads": short if part == "cut" else "", "should_read": "" if part == "cut" else short,
                    "kind": "moved text", "basis": BASIS_JOHN, "status": f"move {mv['id']} ({part}): {mv['why']}",
                    "edit": (sid, e0, e1, ""), "move": (part, mv["id"])})
    return out


# ---------------- comparison ----------------

def print_units(lines, ruled_text):
    """Units of the printed text of `lines` (John's reading where ruled, kraken's
    elsewhere), line-end hyphens joined; each unit knows its lines."""
    chars, src = [], []
    for li, ln in enumerate(lines):
        words = (ruled_text[ln["id"]].split() if ln["id"] in ruled_text else
                 SEEN[ln["id"]].split() if ln["id"] in SEEN else list(ln["ocr"]))
        text = " ".join(words)
        if not text.strip():               # kraken read nothing in the box: no line to join
            continue
        if ln["id"] not in ruled_text:     # kraken: a gutter number read after the line-end hyphen
            text = re.sub(r"(?<=[^\W\d_][-¬])\s*[\dIlo]{1,2}$", "", text)
        if chars:
            prev = "".join(chars[-3:])
            if re.search(r"[^\W\d_][-¬]$", prev):
                chars.pop(); src.pop()
            else:
                chars.append(" "); src.append(None)
        for c in text:
            chars.append(c); src.append(li)
    keep = [(c, s) for c, s in zip(chars, src) if c not in SUPERS]
    s = "".join(c for c, _ in keep)
    src = [x for _, x in keep]
    units = []
    for m in UNIT.finditer(s):
        ls = sorted({src[i] for i in range(m.start(), m.end()) if src[i] is not None})
        parts = {l: "".join(s[i] for i in range(m.start(), m.end()) if src[i] == l) for l in ls}
        units.append({"text": m.group(), "key": key(m.group()), "a": m.start(), "b": m.end(), "lines": ls,
                      "parts": parts})
    for u, v in zip(units, units[1:]):
        u["gapraw"] = s[u["b"]:v["a"]]
        u["gap"] = punct(u["gapraw"])
    return s, units


def repair_splits(P, V, ruled_li, stats):
    """Words split at a line's end, where the line list or kraken lost track of the split.

    1. Two printed units at a line break whose join is VN's word (kraken dropped the
       hyphen, or a gutter number stood after it): one unit.
    2. A joined word whose first half begins a VN word and whose second half is a word VN
       has next: the continuation line is missing from the line list (an empty or bad
       box, or a line taken for a heading or note); the first half stands for VN's word.
    3. A half word on a ruled line (first half at its end, second half at its start)
       whose other half is on an unruled line, the ruled half agreeing with a VN word and
       the join not: kraken misread or lost the other half; VN's word stands.
    Repaired units take VN's key, so they compare equal and no row comes of them."""
    vkeys = [u["key"] for u in V]
    vset = set(vkeys)

    def pick(cands, j, before=None, after=None):
        """The candidate VN word with the right neighbour, else the one nearest in place."""
        good = [i for i in cands if (before is None or (i > 0 and vkeys[i - 1] == before))
                and (after is None or (i + 1 < len(vkeys) and vkeys[i + 1] == after))]
        pool = good or cands
        return min(pool, key=lambda i: abs(i / max(len(V), 1) - j / max(len(P), 1)))

    def starts(h):
        return [i for i, x in enumerate(vkeys) if x != h and x.startswith(h)]

    def ends(h):
        return [i for i, x in enumerate(vkeys) if x != h and x.endswith(h)]

    out, j = [], 0
    while j < len(P):
        u = dict(P[j])
        v = P[j + 1] if j + 1 < len(P) else None
        w = P[j - 1] if j > 0 else None
        if v is not None and len(u["lines"]) == 1 and len(v["lines"]) == 1 and v["lines"][0] > u["lines"][0] \
                and not punct(u.get("gapraw", "")) and u["key"] + v["key"] in vset \
                and not (u["key"] in vset and v["key"] in vset):
            u.update({"key": u["key"] + v["key"], "text": u["text"] + v["text"], "lines": [u["lines"][0], v["lines"][0]],
                      "parts": {u["lines"][0]: u["text"], v["lines"][0]: v["text"]}, "b": v["b"], "repaired": True})
            u.pop("gapraw", None); u.pop("gap", None)
            if "gapraw" in v:
                u["gapraw"], u["gap"] = v["gapraw"], v["gap"]
            stats["skip: split word rejoined across a line break (kraken lost the hyphen)"] += 1
            out.append(u); j += 2
            continue
        if len(u["lines"]) == 2 and u["key"] not in vset:
            l1, l2 = u["lines"]
            h1, h2 = key(u["parts"][l1]), key(u["parts"][l2])
            # only where VN's next word is that second half: else "com-|pars" against VN's
            # "comparis" splits into "com" and an inserted "pars" (t2 p. 632 R 36)
            c = [i for i in starts(h1) if i + 1 < len(vkeys) and vkeys[i + 1] == h2]
            if h2 in vset and c and (l1 in ruled_li or l2 in ruled_li):
                a = dict(u, key=vkeys[pick(c, j, after=h2)], text=u["parts"][l1], lines=[l1], repaired=True)
                a.pop("gapraw", None); a.pop("gap", None)
                b = dict(u, key=h2, text=u["parts"][l2], lines=[l2])
                b["a"] = u["b"] - len(u["parts"][l2])
                out += [a, b]; j += 1
                stats["skip: split word whose continuation line is missing from the line list"] += 1
                continue
            r = [l for l in u["lines"] if l in ruled_li]
            if len(r) == 1:
                first = r[0] == l1
                half = h1 if first else h2
                c = starts(half) if first else ends(half)
                if c:
                    u["key"] = vkeys[pick(c, j, before=w["key"] if (w and first) else None,
                                          after=v["key"] if (v and not first) else None)]
                    u["repaired"] = True
                    stats["skip: split word, ruled half agrees with VN, other half not ruled"] += 1
        elif len(u["lines"]) == 1 and u["key"] not in vset and u["lines"][0] in ruled_li:
            # a ruled line's first unit with an unruled line before it, or its last unit
            # with an unruled line after it: a half word whose other half kraken lost
            l = u["lines"][0]
            if w is not None and w["lines"][-1] < l and w["lines"][-1] not in ruled_li and ends(u["key"]):
                u["key"] = vkeys[pick(ends(u["key"]), j, before=w["key"])]
                u["repaired"] = True
                stats["skip: split word, ruled half agrees with VN, other half not ruled"] += 1
            elif v is not None and v["lines"][0] > l and v["lines"][0] not in ruled_li and starts(u["key"]):
                u["key"] = vkeys[pick(starts(u["key"]), j, after=v["key"])]
                u["repaired"] = True
                stats["skip: split word, ruled half agrees with VN, other half not ruled"] += 1
        out.append(u)
        j += 1
    return out


class Ledger:
    def __init__(self):
        self.rows, self.misprints = [], []
        self.held = []    # changes held back: VN words with no printed line read under them
        self.skips = collections.Counter()
        self.taken = {}   # (tome, unit index) -> row, for overlap checks

    def overlaps(self, tome, span):
        a, b = span
        keys = [i for i in range(a, b)] + [("ins", x) for x in range(a, b + 1)] if b > a else [("ins", a), a - 1, a]
        return next((self.taken[(tome, k)] for k in keys if (tome, k) in self.taken), None)

    def take(self, tome, span, row):
        a, b = span
        for k in (range(a, b) if b > a else [("ins", a)]):
            self.taken[(tome, k)] = row


def loc_str(tome, lines):
    pages = sorted({(l["page"], l["col"]) for l in lines})
    nums = sorted({l["line"] + 1 for l in lines})
    p, c = lines[0]["page"], lines[0]["col"]
    col = {"L": "left column", "R": "right column", "F": "full width"}[c]
    if len(pages) > 1:
        return "; ".join(loc_str(tome, [l for l in lines if (l["page"], l["col"]) == pc]) for pc in pages)
    ln = f"line {nums[0]}" if len(nums) == 1 else f"lines {nums[0]}–{nums[-1]}"
    rp = REISER.get(tome, {}).get(p)
    page = f"p. {rp} (pdf p. {p})" if rp else f"pdf p. {p}"
    return f"{tome} {page}, {col}, {ln}"


REISER = {}   # tome -> {pdf page: Reiser's printed page}
FOOTNOTE_IDS = set()   # lines load_lines took for footnotes (footnote_lines)
# The line build before the unread lines went in (find_unread.py): the machine verdicts were
# made on it.  A line whose VN words differ in the current build has stale verdicts.
OLD_LINES = VN_DIR / "scan/work/cmp-kraken/lines-tesseract.jsonl"
MOVED = {}    # line id -> (its VN words then, its VN words now)
STALE = []    # machine verdicts on moved lines
KEPT = []     # machine verdicts on moved lines that still hold (still_holds)


def still_holds(vn, old, new):
    """A machine verdict on a line whose VN words moved still holds when the move only took
    words off, or put words on, at the line's edges (one word list is a run inside the
    other: an unread line above took "ab" off "ab oculis adscendunt ...") and the verdict's
    VN words lie in the part both share, once in each (Grok, 12-10: with "et non et" becoming
    "non et", a verdict on "et" may be on the copy that left).  Words folded as
    compare_vn_ocr.fold folds them."""
    f = lambda ws: [x for x in (C.fold(w) for w in ws) if x]
    o, n, v = f(old), f(new), f(vn.split())
    a, b = (o, n) if len(o) <= len(n) else (n, o)
    count = lambda big, small: sum(big[i:i + len(small)] == small for i in range(len(big) - len(small) + 1)) if small else 0
    # the verdict's words once in each list: a repeated word ("et") may have left with the move
    return count(b, a) > 0 and count(o, v) == 1 and count(n, v) == 1


def reiser_pages():
    """Reiser's printed page for each pdf page, from the page numbers in the running
    heads (Tesseract's hOCR): the offset (pdf page - printed page) that most heads
    within 12 pages agree on.  Pages with no heads near them get none."""
    out = VN_DIR / "scan/work/out"
    first = re.compile(r"<span class='ocr_(?:line|header|caption|textfloat)'(.*?)(?=<span class='ocr_(?:line|header|caption|textfloat)'|</p>)", re.S)
    for tome in ("t1", "t2", "t3"):
        obs = collections.defaultdict(list)
        files = sorted((out / tome).glob("p*-[LR].hocr"))
        if not files:
            raise SystemExit(f"no hOCR in {out / tome}: needed for Reiser's page numbers")
        for f in files:
            pdf, side = int(f.name[1:5]), f.name[6]
            m = first.search(f.read_text(encoding="utf-8"))
            if not m:
                continue
            ws = [html.unescape(re.sub(r"<[^>]+>", "", w)) for w in re.findall(r"<span class='ocrx_word'[^>]*>(.*?)</span>", m.group(1), re.S)]
            if ws and re.fullmatch(r"\d{1,3}", ws[0] if side == "L" else ws[-1]):
                obs[pdf].append(pdf - int(ws[0] if side == "L" else ws[-1]))
        # OCR misreads a digit now and then; the true offsets are the few that recur
        # (front matter and plates make them small and rising)
        tally = collections.Counter(o for v in obs.values() for o in v)
        good = {o for o, n in tally.items() if n >= 40 and 0 <= o < 100}
        pages = {}
        last = max(int(f.name[1:5]) for f in files)
        for p in range(1, last + 1):
            near = collections.Counter(o for q in range(p - 12, p + 13) for o in obs.get(q, []) if o in good)
            if near:
                off, n = near.most_common(1)[0]
                if n >= 3 and p - off > 0:
                    pages[p] = p - off
        REISER[tome] = pages
        print(f"Reiser's page numbers, {tome}: offsets {sorted(good)}; {len(pages)} of {last} pdf pages numbered")


class Words:
    """Is a form Latin: Diogenes' form list, Whitaker's Words, or used at least
    twice in VN's own text (scholastic coinages and comparatives the lists lack)."""
    def __init__(self, vn_by_tome):
        self.lex = C.load_lexicon(C.LEXICON)
        self.ww = wwlex.Lex()
        self.vn = collections.Counter(C.fold(u["text"]) for vn in vn_by_tome.values() for u in vn.units)

    def ok(self, w, corpus=True):
        """corpus=False for VN's own reading: VN repeats its own slips (NIHILMINUS)."""
        if any(ch.isdigit() for ch in w):
            return True
        f = C.fold(w)
        return (corpus and self.vn[f] >= 2) or C.in_lex(f, self.lex) or self.ww.ok(w)


def make_edit(vn, span, new_text, gaps=None):
    """Edit in VN's original text: VN units [i1, i2) replaced by new_text, or, when
    i1 == i2, new_text inserted before unit i1 with the print's gaps before and
    after it.  Returns ((sid, o0, o1, new), note)."""
    U = vn.units
    i1, i2 = span
    if i2 > i1:
        a, b = U[i1], U[i2 - 1]
        if a["sid"] != b["sid"]:
            return None, "check: spans two VN sections; no edit made"
        if new_text == "":                                   # deletion: unit(s) and the gap after
            if i2 < len(U) and U[i2]["sid"] == a["sid"]:
                o0, o1 = a["o0"], U[i2]["o0"]
            elif i1 > 0 and U[i1 - 1]["sid"] == a["sid"]:
                o0, o1 = U[i1 - 1]["o1"], b["o1"]
            else:
                o0, o1 = a["o0"], b["o1"]
        else:
            o0, o1 = a["o0"], b["o1"]
        old = vn.sections[a["sid"]]["text"][o0:o1]
        note = "check: VN's note or italics inside the span" if ("^[" in old or "*" in old) and i2 - i1 > 1 else ""
        return (a["sid"], o0, o1, new_text), note
    # insertion before unit i1
    gb, ga = gaps or (" ", " ")
    gb = vnconv(gb.replace("\n", " ")) if gb.strip() else ""
    ga = vnconv(ga.replace("\n", " ")) if ga.strip() else ""
    prev = U[i1 - 1] if i1 > 0 else None
    nxt = U[i1] if i1 < len(U) else None
    if prev is not None and nxt is not None and prev["sid"] == nxt["sid"]:
        g = vn.sections[prev["sid"]]["text"][prev["o1"]:nxt["o0"]]
        if "^[" not in g and "*" not in g and "\n" not in g:
            # VN's gap is plain: it takes the print's punctuation on both sides of the new words
            return (prev["sid"], prev["o1"], nxt["o0"], gb + " " + new_text + ga + " "), ""
        head = re.match(r"\S*", g).group()
        if "^[" not in head and len(head) < len(g):
            # a paragraph break, or italics or bold opening the next word: the print's words end
            # the text before it, after VN's own punctuation there ("Thomas. Ex cuius ... ordinem.\n\n**DICO")
            at = prev["o1"] + len(head)
            note = "" if punct(head) == punct(gb) else "check: VN's punctuation before the insertion differs from the print's"
            return (prev["sid"], at, at, " " + new_text + ga.rstrip()), note
        note = "" if punct(g) == punct(ga) else "check: VN's note, italics, or paragraph break beside the insertion"
        return (nxt["sid"], nxt["o0"], nxt["o0"], new_text + (ga or "") + " "), note
    return None, "check: insertion at a VN section boundary; no edit made"


def rebuild_gap(vgap, pgap):
    """VN's gap text with its punctuation replaced by the print's, VN's notes and stars kept."""
    prot = []
    for m in re.finditer(r"\^\[", vgap):
        depth, k = 0, m.start() + 1
        while k < len(vgap):
            if vgap[k] == "[": depth += 1
            elif vgap[k] == "]":
                depth -= 1
                if depth == 0: break
            k += 1
        prot.append((m.start(), k + 1))

    def protected(i):
        return any(a <= i < b for a, b in prot)
    ws = [i for i, c in enumerate(vgap) if c.isspace() and not protected(i)]
    cut1, cut2 = (ws[0], ws[-1] + 1) if ws else (len(vgap), len(vgap))
    pws = [i for i, c in enumerate(pgap) if c.isspace()]
    ptrail = punct(pgap[:pws[0]]) if pws else punct(pgap)
    plead = punct(pgap[pws[0]:]) if pws else ""

    def redo(seg, base, ins, at_end):
        out, first = [], None
        for i, c in enumerate(seg):
            if not protected(base + i) and not c.isspace() and c not in NOT_PUNCT and not c.isalnum():
                if first is None: first = len(out)
                continue
            out.append(c)
        pos = first if first is not None else (len(out) if at_end else 0)
        return "".join(out[:pos]) + ins + "".join(out[pos:])
    head = redo(vgap[:cut1], 0, ptrail, True)
    mid = vgap[cut1:cut2]
    tail = redo(vgap[cut2:], cut2, plead, False) if ws else ""
    if not ws:
        return head + plead
    return head + mid + tail


def compare_tome(tome, vn, lines, ruled, words, L, stats):
    """Rows from John's rulings in one tome."""
    idx = {ln["id"]: i for i, ln in enumerate(lines)}
    ruled_text = {lid: r["detail"] for lid, r in ruled.items() if lid in idx}
    rids = sorted((idx[lid] for lid in ruled_text), key=int)
    clusters = []
    for i in rids:
        if clusters and i - clusters[-1][-1] <= 3:
            clusters[-1].append(i)
        else:
            clusters.append([i])
    vt2tok = vn.vt2tok
    mapped = {vt2tok[k] for ln in lines for k in ln["toks"]}
    vn._unm = {t for t in set(vn.tok_units) - mapped
               if not all(not C.fold(vn.units[u]["text"]) or vn.units[u]["text"].isdigit() for u in vn.tok_units[t])}
    vn._prot = {vt2tok[k] for ln in lines for k in ln.get("edge_toks", [])} | vn._unm
    vn._nobox = {vt2tok[k] for ln in lines for k in ln.get("nobox_toks", [])}
    for cl in clusters:
        win = lines[max(cl[0] - 2, 0): cl[-1] + 3]
        toks = []
        for ln in win:
            toks += [vt2tok[k] for k in ln["toks"]]
        own = [vt2tok[k] for i in cl for k in lines[i]["toks"]]
        centre = sorted(own)[len(own) // 2] if own else (sorted(toks)[len(toks) // 2] if toks else None)
        if centre is None:
            stats["ruled lines with no VN words near them"] += len(cl)
            for i in cl:
                stats.setdefault("_unplaced", []).append(lines[i]["id"])
            continue
        toks = [t for t in toks if abs(t - centre) <= 120]
        t0, t1 = min(toks), max(toks)
        # VN token range -> unit range; a token at the range edge split by a hyphen is kept whole
        uis = [ui for t in range(t0, t1 + 1) for ui in vn.tok_units.get(t, [])]
        if not uis:
            continue
        u0, u1 = uis[0], uis[-1] + 1
        V = vn.units[u0:u1]
        ptext, P = print_units(win, ruled_text)
        ruled_li = {li for li, ln in enumerate(win) if ln["id"] in ruled_text}
        tok_line = {}
        for li, ln in enumerate(win):
            for k in ln["toks"]:
                tok_line.setdefault(vt2tok[k], li)

        P = repair_splits(P, V, ruled_li, stats)
        def pruled(j):
            return any(l in ruled_li for l in P[j]["lines"])

        def vruled(i):
            return tok_line.get(V[i]["tok"]) in ruled_li
        sm = difflib.SequenceMatcher(None, [u["key"] for u in V], [u["key"] for u in P], autojunk=False)
        ops = sm.get_opcodes()
        pairs = []    # (i, j) matched or 1:1 replaced, in order, for gaps
        for tag, i1, i2, j1, j2 in ops:
            if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
                for n in range(i2 - i1):
                    pairs.append((i1 + n, j1 + n))
                if tag == "equal":
                    for n in range(i2 - i1):
                        i, j = i1 + n, j1 + n
                        if pruled(j) and not P[j].get("repaired"):
                            if vnconv(P[j]["text"]) != V[i]["text"] and vnconv(P[j]["text"]).lower() == V[i]["text"].lower():
                                stats["skip: case only"] += 1
                            elif P[j]["text"] != V[i]["text"]:
                                stats["skip: VN convention only (ae, stars, hyphen, note mark)"] += 1
                    continue
                for n in range(i2 - i1):
                    i, j = i1 + n, j1 + n
                    if V[i]["key"] == P[j]["key"]:
                        continue
                    if not pruled(j):
                        stats["skip: difference not on a ruled line"] += 1
                        continue
                    emit(tome, vn, win, P, ptext, V, u0, (i, i + 1), (j, j + 1), pruled, vruled,
                         words, L, stats, ruled, ruled_text)
                continue
            if tag == "delete":
                # VN words the print lacks count only inside John's text: both print
                # neighbours on ruled lines that follow one another
                if 0 < j1 < len(P) and P[j1 - 1]["lines"][-1] in ruled_li and P[j1]["lines"][0] in ruled_li \
                        and P[j1]["lines"][0] - P[j1 - 1]["lines"][-1] <= 1:
                    emit(tome, vn, win, P, ptext, V, u0, (i1, i2), (j1, j1), pruled, vruled, words, L, stats, ruled, ruled_text)
                else:
                    stats["skip: VN words at a ruled line's edge (may belong to a line not ruled)"] += 1
                continue
            # insert, or replace of unequal length.  Print words from unruled lines at
            # the edges are kept (an eye-skip often ends on a repeated word, and a fused
            # word takes its halves from both sides) but the row says so.
            if not any(pruled(j) for j in range(j1, j2)):
                stats["skip: difference not on a ruled line"] += 1
                continue
            if tag == "insert" and (j1 == 0 or j2 == len(P)):
                stats["skip: difference at the window's edge"] += 1
                stats.setdefault("_edge", []).append((" ".join(win[l]["id"] for l in P[j1]["lines"]), " ".join(P[j]["text"] for j in range(j1, j2))))
                continue
            # kraken's junk at the edges (a gutter number read as "l", a cut-off "ind"): drop it
            while j2 - j1 > 1 and not pruled(j1) and not words.ok(P[j1]["text"]):
                j1 += 1; stats["skip: kraken non-word at a difference's edge dropped"] += 1
            while j2 - j1 > 1 and not pruled(j2 - 1) and not words.ok(P[j2 - 1]["text"]):
                j2 -= 1; stats["skip: kraken non-word at a difference's edge dropped"] += 1
            adj = {V[i1 - 1]["key"] if i1 > 0 else None, V[i1]["key"] if i1 < len(V) else None}
            kr = [P[j]["text"] for j in range(j1, j2) if not pruled(j) and not (tag == "insert" and P[j]["key"] in adj)]
            emit(tome, vn, win, P, ptext, V, u0, (i1, i2), (j1, j2), pruled, vruled, words, L, stats, ruled, ruled_text,
                 note=f"check: includes kraken's reading of a line John did not rule ({' '.join(kr)})" if kr else "")
        # punctuation between words
        for (i, j), (i2_, j2_) in zip(pairs, pairs[1:]):
            if i2_ != i + 1 or j2_ != j + 1:
                continue
            vu, pu = V[i], P[j]
            if vu["gap"] is None or "gap" not in pu or vu["gap"] == pu["gap"]:
                continue
            src_line = pu["lines"][-1] if pu["lines"] else None
            if src_line not in ruled_li:
                continue
            emit_punct(tome, vn, win, P, V, u0, i, j, src_line, L, stats, ruled)


def row_base(tome, vn, win, lines_used, gspan, ruled):
    U = vn.units
    a, b = gspan
    anchor = U[a] if b > a else U[max(a - 1, 0)]
    sec = vn.sections[anchor["sid"]]
    srcs = [ruled[win[l]["id"]]["file"] for l in lines_used if win[l]["id"] in ruled]
    return {
        "tome": tome, "vn_part": Path(sec["file"]).stem.replace(".la-en", ""), "vn_file": sec["file"],
        "vn_section": anchor["sid"], "print_location": loc_str(tome, [win[l] for l in lines_used]),
        "sort": (tome, win[lines_used[0]]["page"], win[lines_used[0]]["col"], win[lines_used[0]]["line"], a),
        "source_file": srcs[0] if srcs else "", "lines": [win[l]["id"] for l in lines_used],
    }


def context(vn, gspan, mark=None):
    U = vn.units
    a, b = gspan
    if b > a:
        ta, tb = U[a]["tok"], U[b - 1]["tok"]
        inner = " ".join(vn.tok_text(t) for t in range(ta, tb + 1))
    else:
        ta, tb = U[a]["tok"], U[a]["tok"] - 1   # insertion before token ta
        inner = ""
    before = " ".join(vn.tok_text(t) for t in range(max(ta - 6, 0), ta))
    after = " ".join(vn.tok_text(t) for t in range(tb + 1, min(tb + 7, len(vn.toks))))
    return f"{before} [[{mark if mark is not None else inner}]] {after}".strip()


def emit(tome, vn, win, P, ptext, V, u0, vspan, pspan, pruled, vruled, words, L, stats, ruled, ruled_text, note=""):
    i1, i2 = vspan
    j1, j2 = pspan
    # an uneven change that is one word in capitals for one, plus a number only one side
    # has at its edge: kraken lost the number on an unruled line ("art. 3." above
    # "NIHILMINUS", t2 pdf p. 197 L 7); the number is no difference John ruled, the word is
    if i2 - i1 != j2 - j1:
        a1, a2, b1, b2 = i1, i2, j1, j2
        while a2 - a1 > b2 - b1 and V[a1]["text"].isdigit():
            a1 += 1
        while a2 - a1 > b2 - b1 and V[a2 - 1]["text"].isdigit():
            a2 -= 1
        while b2 - b1 > a2 - a1 and P[b1]["text"].isdigit():
            b1 += 1
        while b2 - b1 > a2 - a1 and P[b2 - 1]["text"].isdigit():
            b2 -= 1
        if (a2 - a1 == b2 - b1 == 1 and V[a1]["text"].isupper() and P[b1]["text"].isupper()
                and (a1, a2, b1, b2) != (i1, i2, j1, j2)):
            stats["number dropped from a capitals change (kraken lost it)"] += 1
            i1, i2, j1, j2 = a1, a2, b1, b2
    gspan = (u0 + i1, u0 + i2)
    U = vn.units
    if (i2 - i1) - (j2 - j1) >= 2 and sum(V[i]["tok"] in vn._nobox for i in range(i1, i2)) >= 2:
        note = note or "check: deletes VN words that had no box; is a printed line unread here?"
    if i2 > i1:
        sid = U[gspan[0]]["sid"]
        vn_reads = vn.stripped(sid, U[gspan[0]]["s0"], U[gspan[1] - 1]["s1"])
    else:
        vn_reads = ""
    should = vnconv(ptext[P[j1]["a"]:P[j2 - 1]["b"]]) if j2 > j1 else ""
    gaps = None
    if i2 == i1:
        gaps = (P[j1 - 1].get("gapraw", " "), P[j2 - 1].get("gapraw", " "))
        should += punct(re.split(r"\s", gaps[1] + " ", maxsplit=1)[0])
    # print headings where VN's sections meet: VN keeps headings as section titles
    lo, hi = gspan[0] - (i2 == i1), max(gspan[1], gspan[0] + 1)
    if 0 < hi <= len(U) and U[lo]["sid"] != U[hi - 1]["sid"]:
        pw = [P[j]["text"] for j in range(j1, j2)]
        if pw and all(w.isupper() or w.isdigit() for w in pw):
            stats["skip: print heading where VN's sections meet"] += 1
            return
    # headings: VN keeps them as section titles and in its own order, so only a
    # one-for-one word change in capitals (NIHILMINUS) is VN's text
    pw = [P[j]["text"] for j in range(j1, j2)]
    vw = [V[i]["text"] for i in range(i1, i2)]
    if (i2 - i1) != (j2 - j1) and ((pw and all(w.isupper() or w.isdigit() for w in pw)) or
                                   (vw and all(w.isupper() or w.isdigit() for w in vw))):
        stats["skip: heading (VN keeps headings as section titles)"] += 1
        return
    # a line-end hyphen joined to the next line's first word into a non-word, where VN
    # has a word that begins with the first half ("commu-" + "QUAPROPTER", VN communem):
    # the half's other part is on a line no one read, or kraken misread it
    joined = [P[j] for j in range(j1, j2) if len(P[j]["lines"]) == 2 and not words.ok(P[j]["text"])] if i2 - i1 > j2 - j1 else []
    if any(C.fold(V[i]["text"]).startswith(C.fold(u["parts"][u["lines"][0]])) and C.fold(V[i]["text"]) != C.fold(u["text"])
           and len(C.fold(V[i]["text"])) > len(C.fold(u["parts"][u["lines"][0]])) >= 4
           for u in joined for i in range(max(i1 - 1, 0), min(i2 + 1, len(V)))):
        stats["skip: hyphen joined across lines into a non-word (an unread line?)"] += 1
        L.held.append((tome, " ".join(win[l]["id"] for l in joined[0]["lines"]), " ".join(V[i]["text"] for i in range(i1, i2)),
                       " ".join(P[j]["text"] for j in range(j1, j2)), "John"))
        return
    if protected_loss([V[i]["key"] for i in range(i1, i2)], [P[j]["key"] for j in range(j1, j2)],
                      [V[i]["tok"] in vn._prot for i in range(i1, i2)]) or \
            (i2 - i1 == j2 - j1 and any(V[i]["tok"] in vn._unm for i in range(i1, i2))):
        stats["skip: VN words with no printed line read under them (an unread line?)"] += 1
        L.held.append((tome, " ".join(win[l]["id"] for l in sorted({l for j in range(max(j1 - (j2 == j1), 0), min(max(j2, j1 + 1), len(P))) for l in P[j]["lines"]})),
                       " ".join(V[i]["text"] for i in range(i1, i2)), " ".join(P[j]["text"] for j in range(j1, j2)), "John"))
        return
    # an insertion VN already has nearby: the line builder put VN's words for these printed
    # lines elsewhere (t3 pdf p. 22 R: a full-width heading cut into the column), so the
    # lines looked dropped.  Five print keys in a row found in VN within 800 units
    if j2 - j1 >= 5 and j2 - j1 > 2 * (i2 - i1):
        pk = [P[j]["key"] for j in range(j1, j2)]
        g0 = u0 + i1
        U_ = vn.units
        lo, hi = max(g0 - 800, 0), min(g0 + 800, len(U_))
        keys = [U_[g]["key"] for g in range(lo, hi)]
        found = sum(any(keys[g:g + 5] == pk[a:a + 5] for g in range(len(keys) - 4)) for a in range(0, len(pk) - 4, 5))
        if found >= max(1, (len(pk) // 5) // 2):
            stats["skip: VN has the inserted words nearby (line builder misplaced them)"] += 1
            stats.setdefault("_vn_has", []).append((win[P[j1]["lines"][0]]["id"], " ".join(P[j]["text"] for j in range(j1, min(j2, j1 + 8)))))
            return
    lines_used = sorted({l for j in range(j1, j2) for l in P[j]["lines"] if win[l]["id"] in ruled_text})
    if not lines_used:   # deletion: the ruled line around it
        cand = [l for j in (j1 - 1, j1) if 0 <= j < len(P) for l in P[j]["lines"] if win[l]["id"] in ruled_text]
        cand += [l for l, ln in enumerate(win) if ln["id"] in ruled_text and any(vruled(i) for i in range(i1, i2))]
        lines_used = sorted(set(cand))[:1]
    if not lines_used:
        stats["skip: difference not on a ruled line"] += 1
        return
    dropped = any(ruled[win[l]["id"]]["file"].startswith(DROPPED_FILES) for l in lines_used)
    if dropped and j2 - j1 > 1:
        kind = "missing line"
    elif i2 == i1:
        kind = "missing word"
    elif j2 == j1:
        kind = "extra word"
    else:
        kind = "word"
    status = note
    misprint = False
    if kind == "word":
        pw = [P[j]["text"] for j in range(j1, j2)]
        vw = [V[i]["text"] for i in range(i1, i2)]
        p_ok = all(words.ok(w) for w in pw)
        v_ok = all(words.ok(w, corpus=False) for w in vw)
        if not p_ok:
            if v_ok and typo_shaped(pw, vw):
                misprint = True
            elif v_ok:
                status = status or STATUS_MISPRINT
            else:
                status = status or "check: neither reading is in the word lists"
    row = row_base(tome, vn, win, lines_used, gspan, ruled)
    prev_row = L.overlaps(tome, gspan)
    if prev_row is not None:
        if prev_row["should_read"] == should and prev_row["vn_reads"] == vn_reads:
            stats["skip: same difference seen from a neighbouring ruling"] += 1
        else:
            stats["skip: overlaps a difference already listed"] += 1
            stats.setdefault("_overlap", []).append((row["print_location"], vn_reads, should, prev_row["print_location"]))
        return
    if should and should.lower() == vn_reads.lower() and kind == "word":
        stats["skip: case only"] += 1
        return
    edit, enote = make_edit(vn, gspan, should if i2 > i1 else vnconv(ptext[P[j1]["a"]:P[j2 - 1]["b"]]), gaps)
    row.update({"vn_context": context(vn, gspan), "vn_reads": vn_reads, "should_read": should, "kind": kind,
                "basis": BASIS_JOHN, "status": status or enote, "edit": edit})
    if misprint:
        row["status"] = ""
        L.misprints.append(row)
        stats["skip: Reiser misprint, VN has the intended word (misprint list)"] += 1
        return
    L.take(tome, gspan, row)
    L.rows.append(row)


def emit_punct(tome, vn, win, P, V, u0, i, j, src_line, L, stats, ruled):
    gi = u0 + i
    U = vn.units
    vu = U[gi]
    if gi + 1 >= len(U) or U[gi + 1]["sid"] != vu["sid"]:
        return
    # a word row on either side edits only that word's letters, so the gap is free,
    # unless a word was inserted or removed there
    if (tome, ("gap", gi)) in L.taken or (tome, ("ins", gi + 1)) in L.taken:
        stats["skip: punctuation beside a listed difference"] += 1
        return
    text = vn.sections[vu["sid"]]["text"]
    o0, o1 = vu["gap_o"]
    vgap = text[o0:o1]
    new_gap = rebuild_gap(vgap, P[j]["gapraw"])
    nxt = U[gi + 1]
    vn_reads = vn.stripped(vu["sid"], vu["s0"], nxt["s1"])
    should = vnconv(vu["text"] + P[j]["gapraw"] + nxt["text"])
    row = row_base(tome, vn, win, [src_line], (gi, gi + 1), ruled)
    row.update({"vn_context": context(vn, (gi, gi + 2)), "vn_reads": vn_reads, "should_read": should,
                "kind": "punctuation", "basis": BASIS_JOHN, "status": "",
                "edit": (vu["sid"], o0, o1, new_gap)})
    L.taken[(tome, ("gap", gi))] = row
    L.rows.append(row)


# ---------------- machine verdicts ----------------

def machine(tome, vn, lines, ruled, words, L, stats, recs):
    idx = {ln["id"]: i for i, ln in enumerate(lines)}
    U = vn.units
    by_id = collections.defaultdict(list)
    for r in recs:
        by_id[r["id"]].append(r)
    taken = collections.defaultdict(set)
    for r in recs:
        lid = r["id"]
        ins_note, ins_gaps = "", None
        if lid not in idx:
            continue
        stats["machine verdicts read"] += 1
        if lid in ruled:
            stats["skip machine: line ruled by John"] += 1
            continue
        ln = lines[idx[lid]]
        if lid in MOVED and still_holds(r["vn"], *MOVED[lid]):
            KEPT.append(lid)
        elif lid in MOVED:
            # made when other VN words sat on the line (before the unread lines went in): back to a card
            stats["skip machine: VN's words on the line moved since the verdict (stale-verdicts.jsonl)"] += 1
            STALE.append(r)
            continue
        toks = sorted({vn.vt2tok[k] for k in ln["toks"]})
        if not toks:
            stats["skip machine: line has no VN words"] += 1
            stats.setdefault("_machine_unplaced", []).append(lid)
            continue
        line_units = [ui for t in range(toks[0], toks[-1] + 1) for ui in vn.tok_units.get(t, [])]
        r = dict(r, vn=r["vn"].replace(C.NOTE, "").translate({ord(c): None for c in SUPERS}),
                 print=r["print"].translate({ord(c): None for c in SUPERS}))
        vk = [key(m.group()) for m in UNIT.finditer(r["vn"])]
        pm = list(UNIT.finditer(r["print"]))
        pk = [key(m.group()) for m in pm]
        half = ""
        if vk:
            lo, hi = max(line_units[0] - 3, 0), min(line_units[-1] + 4, len(U))
            hits = [s for s in range(lo, hi - len(vk) + 1) if [U[s + n]["key"] for n in range(len(vk))] == vk]
            if not hits and len(vk) == 1 and len(pk) == 1:
                # the verdict names the second half of a word split across a column break
                # ("tivae" of constitutivae): VN's whole word opens the line or ends the one before
                v = r["vn"].strip()
                hits = [g for g in range(max(line_units[0] - 2, 0), line_units[0] + 1)
                        if U[g]["text"].endswith(v) and U[g]["text"] != v]
                if len(hits) == 1:
                    # where the print breaks the word can differ from the verdict's VN half (u-|nientur
                    # against VN's un|iuntur): a first half that makes a known word, nearest the verdict's split
                    w, ph = U[hits[0]]["text"], vnconv(pm[0].group())
                    half = max((w[:k] for k in range(1, len(w)) if abs(k - len(w) + len(v)) <= 1),
                               key=lambda h: (words.ok(h + ph), -abs(len(h) - len(w) + len(v))))
                    stats["machine: second half of a word split across a column break"] += 1
                else:
                    hits = []
            if not hits:
                stats["skip machine: VN word not found on its line"] += 1
                stats.setdefault("_machine_unfound", []).append((lid, r["vn"], r["print"]))
                continue
            inside = [s for s in hits if line_units[0] <= s <= line_units[-1]]
            # two verdicts on one word repeated on the line (two caeli) take its occurrences in turn
            free = [s for s in (inside or hits) if (s, s + len(vk)) not in taken[lid]]
            s = (free or inside or hits)[0]
            gspan = (s, s + len(vk))
            taken[lid].add(gspan)
        else:
            # where the print's words go: align VN's words on the line with Opus's line
            V = [U[ui] for ui in line_units]
            opus = r["opus_line"].translate({ord(c): None for c in SUPERS})
            om = list(UNIT.finditer(opus))
            ok_ = [key(m.group()) for m in om]
            if pk and ok_ and opus.rstrip().endswith("-") and pk[-1].startswith(ok_[-1]):
                ok_[-1] = pk[-1]                     # the line ends in the first half of a word
            if pk and ok_ and pk[0] != ok_[0] and pk[0].endswith(ok_[0]):
                ok_[0] = pk[0]                       # the line opens with the second half of a word
            vkeys = [u["key"] for u in V]
            ops = difflib.SequenceMatcher(None, vkeys, ok_, autojunk=False).get_opcodes()
            ins, at, m_op = None, None, None
            for s0 in [s0 for s0 in range(len(ok_) - len(pk) + 1) if ok_[s0:s0 + len(pk)] == pk]:
                for op in ops:
                    tag, i1, i2, j1, j2 = op
                    if tag in ("insert", "replace") and j1 <= s0 and s0 + len(pk) <= j2:
                        if tag == "insert" or s0 == j1:
                            ins = i1
                        elif s0 + len(pk) == j2:
                            ins = i2
                        else:
                            ins = i1; stats["machine: insertion inside a longer difference"] += 1
                        at, m_op = s0, op
                        break
                if ins is not None:
                    break
            if ins is None:
                stats["skip machine: insertion point not found"] += 1
                stats.setdefault("_machine_unfound", []).append((lid, r["vn"], r["print"]))
                continue
            # other differences on the line that no verdict explains make the insertion doubtful
            others = [o for o in ops if o[0] != "equal" and o != m_op and 0 < o[1] and o[2] < len(V)
                      and not any([key(m.group()) for m in UNIT.finditer(x["vn"])] == vkeys[o[1]:o[2]] or
                                  [key(m.group()) for m in UNIT.finditer(x["print"])] == ok_[o[3]:o[4]]
                                  for x in by_id[lid] if x is not r)]
            if others:
                o = others[0]
                ins_note = (f"check: Opus's line also differs from VN here, unruled: VN "
                            f"'{' '.join(u['text'] for u in V[o[1]:o[2]])}' / Opus '{' '.join(m.group() for m in om[o[3]:o[4]])}'")
            # Opus's punctuation around the new words, where its neighbours are VN's
            e = at + len(pk)
            gb = opus[om[at - 1].end():om[at].start()] if at > 0 and ins > 0 and ok_[at - 1] == vkeys[ins - 1] else " "
            if e < len(om) and ins < len(vkeys) and ok_[e] == vkeys[ins]:
                ga = opus[om[e - 1].end():om[e].start()]
            else:
                ga = r["print"][pm[-1].end():] + " "
            ins_gaps = (gb, ga)
            ins = line_units[0] + ins
            gspan = (ins, ins)
        if L.overlaps(tome, gspan) is not None:
            stats["skip machine: covered by a listed difference"] += 1
            continue
        if protected_loss(vk, pk, [U[g]["tok"] in vn._prot for g in range(*gspan)]) or \
                (vk and len(vk) == len(pk) and any(U[g]["tok"] in vn._unm for g in range(*gspan))):
            stats["skip machine: VN words with no printed line read under them (an unread line?)"] += 1
            L.held.append((tome, lid, r["vn"], r["print"], "machine"))
            continue
        should = half + vnconv(r["print"][pm[0].start():pm[-1].end()]) if pm else ""
        if gspan[1] > gspan[0]:
            sid = U[gspan[0]]["sid"]
            vn_reads = vn.stripped(sid, U[gspan[0]]["s0"], U[gspan[1] - 1]["s1"])
        else:
            vn_reads = ""
        if should.lower() == vn_reads.lower() and should:
            stats["skip machine: case only"] += 1
            continue
        kind = "missing word" if not vk else ("extra word" if not pk else "word")
        status = ""
        if punct(r["vn"]) != punct(r["print"]) and vk and pk:
            status = f"check: punctuation also differs ({r['vn']} / {r['print']})"
        misprint = False
        if kind == "word":
            pw = [half + m.group() if n == 0 else m.group() for n, m in enumerate(pm)]
            vw = [U[g]["text"] for g in range(*gspan)]
            if not all(words.ok(w) for w in pw):
                if all(words.ok(w, corpus=False) for w in vw) and typo_shaped(pw, vw):
                    misprint = True
                elif all(words.ok(w, corpus=False) for w in vw):
                    status = status or STATUS_MISPRINT
                else:
                    status = status or "check: neither reading is in the word lists"
        if ins_gaps:
            should += punct(re.split(r"\s", ins_gaps[1] + " ", maxsplit=1)[0])
        edit, enote = make_edit(vn, gspan, half + vnconv(r["print"][pm[0].start():pm[-1].end()]) if pm else "", ins_gaps)
        status = r.get("status") or status or ins_note
        anchor = U[gspan[0]] if gspan[1] > gspan[0] else U[max(gspan[0] - 1, 0)]
        sec = vn.sections[anchor["sid"]]
        row = {"tome": tome, "vn_part": Path(sec["file"]).stem.replace(".la-en", ""), "vn_file": sec["file"],
               "vn_section": anchor["sid"], "print_location": loc_str(tome, [ln]),
               "sort": (tome, ln["page"], ln["col"], ln["line"], gspan[0]), "source_file": r.get("source", MACHINE.name),
               "lines": [lid], "vn_context": context(vn, gspan), "vn_reads": vn_reads, "should_read": should,
               "kind": kind, "basis": r.get("basis", BASIS_MACHINE), "status": status or enote, "edit": edit,
               "_seen": {lid: r["opus_line"]} if r.get("opus_line") else {}}
        if misprint:
            L.misprints.append(row)
            stats["skip machine: Reiser misprint, VN has the intended word (misprint list)"] += 1
            continue
        L.take(tome, gspan, row)
        L.rows.append(row)


# ---------------- footnotes ----------------

def note_words(text, ni):
    """The ni-th of VN's notes (^[...]) in a section's text, as notes_compare.vn_notes
    reads them (VN's running number dropped): [(start, end)] of its words."""
    i = n = 0
    while (i := text.find("^[", i)) >= 0:
        depth, k = 0, i + 1
        while k < len(text):
            depth += {"[": 1, "]": -1}.get(text[k], 0)
            if depth == 0:
                break
            k += 1
        if n == ni:
            m = re.match(r"\s*\d+\.\s+", text[i + 2:k])
            c = i + 2 + (m.end() if m else 0)
            return [(c + w.start(), c + w.end()) for w in re.finditer(r"\S+", text[c:k])]
        n += 1; i = k + 1
    return None


def notes(vn_by_tome, L, stats):
    for f in NOTE_FILES:
        recs = [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
        print(f"note verdicts: {f.name}: {len(recs)} records")
        for r in recs:
            tome = r["id"].split("-")[0]
            vn = vn_by_tome[tome]
            sid, ni, wi = r["pos"]
            sec = vn.sections.get(sid)
            ws = note_words(sec["text"], ni) if sec else None
            n = len(r["vn"].split())
            if not ws or wi + max(n, 1) > len(ws) + (n == 0):
                stats["skip note: VN's note or word not found"] += 1; continue
            text = sec["text"]
            got = " ".join(text[a:b] for a, b in ws[wi:wi + n])
            bare = lambda u: re.sub(r"[^\w]", "", key(u))   # the record keeps the word bare ("13" for "13."); edits touch letters and digits only
            if n and bare(got) != bare(r["vn"]):
                stats["skip note: VN's words differ from the verdict's"] += 1
                stats.setdefault("_machine_unfound", []).append((r["id"], r["vn"], got)); continue
            pu = list(UNIT.finditer(r["print"]))
            new = vnconv(r["print"][pu[0].start():pu[-1].end()]) if pu else ""
            if n:   # the words' letters and digits, VN's marks around them kept
                fu = [m for m in UNIT.finditer(text, ws[wi][0], ws[wi + n - 1][1])]
                o0, o1 = fu[0].start(), fu[-1].end()
            else:   # VN lacks the print's word: before VN's word wi
                o0 = o1 = ws[wi][0]; new = vnconv(r["print"]) + " "
            t, pg, col, ln = r["id"].split("-")
            before = " ".join(text[a:b] for a, b in ws[max(wi - 6, 0):wi])
            after = " ".join(text[a:b] for a, b in ws[wi + n:wi + n + 6])
            row = {"tome": tome, "vn_part": Path(sec["file"]).stem.replace(".la-en", ""), "vn_file": sec["file"],
                   "vn_section": sid, "print_location": loc_str(tome, [{"page": int(pg[1:]), "col": col, "line": int(ln[1:])}])
                   .replace(", line", ", footnote line").replace(", lines", ", footnote lines"),
                   "sort": (tome, int(pg[1:]), col, 1000 + int(ln[1:]), 0), "source_file": f.name, "lines": [r["id"]],
                   "vn_context": f"{before} [[{got}]] {after}".strip(), "vn_reads": r["vn"], "should_read": r["print"],
                   "kind": "word" if n else "missing word", "basis": r["basis"], "status": r.get("status", ""),
                   "edit": (sid, o0, o1, new),
                   "_seen": {r["id"]: re.sub(r"^\W*\d{1,2}\)\s*", "", r["opus_line"])} if r.get("opus_line") else {}}
            stats["note verdicts made rows"] += 1
            L.rows.append(row)


# ---------------- find / replace ----------------

def count_occ(s, sub):
    n, i = 0, s.find(sub)
    while i >= 0:
        n += 1; i = s.find(sub, i + 1)
    return n


def find_replace(rows, vn_by_tome):
    """For each row, a find string unique in its section's current text and its
    replacement; edits in one section are applied in row order."""
    cur, applied, moved = {}, collections.defaultdict(list), {}
    for r in rows:
        r["find"], r["replace"] = "", ""
        if not r.get("edit"):
            r["status"] = r["status"] or "check: no edit could be made"
            continue
        sid, o0, o1, new = r["edit"]
        vn = vn_by_tome[r["tome"]]
        if sid not in cur:
            cur[sid] = vn.sections[sid]["text"]
        if r.get("move") and r["move"][0] == "cut":
            # the span as corrected by the edits before it (edits inside it are carried with it)
            if any(x[0] < o0 < x[1] or x[0] < o1 < x[1] for x in applied[sid]):
                raise SystemExit(f"move {r['move'][1]}: an edit crosses the cut")
            t = cur[sid]
            a = o0 + sum(x[2] for x in applied[sid] if x[1] <= o0)
            b = o1 + sum(x[2] for x in applied[sid] if x[1] <= o1)
            if count_occ(t, t[a:b]) != 1:
                raise SystemExit(f"move {r['move'][1]}: the cut is not once in section {sid}")
            moved[r["move"][1]] = r["find"] = t[a:b]
            cur[sid] = t[:a] + t[b:]
            applied[sid].append((o0, o1, a - b))
            continue
        if r.get("move"):            # the paste: the cut's text, after its anchor
            new = moved[r["move"][1]]
            r["edit"] = (sid, o0, o1, new)
        clash = [x for x in applied[sid] if x[0] < o1 and o0 < x[1] or (o0 == o1 and x[0] <= o0 < x[1])]
        if clash:
            r["status"] = (r["status"] + "; " if r["status"] else "") + "check: overlaps an earlier edit in this section"
            continue
        shift = sum(x[2] for x in applied[sid] if x[1] <= o0)
        t = cur[sid]
        a, b = o0 + shift, o1 + shift
        # whole words, then at least one word each side, then more until unique
        while a > 0 and not t[a - 1].isspace():
            a -= 1
        while b < len(t) and not t[b].isspace():
            b += 1

        def grow_left(a):
            while a > 0 and t[a - 1].isspace():
                a -= 1
            while a > 0 and not t[a - 1].isspace():
                a -= 1
            return a

        def grow_right(b):
            while b < len(t) and t[b].isspace():
                b += 1
            while b < len(t) and not t[b].isspace():
                b += 1
            return b
        a, b = grow_left(a), grow_right(b)
        side = 0
        while count_occ(t, t[a:b]) > 1 and (a > 0 or b < len(t)):
            if side % 2 == 0 and a > 0 or b >= len(t):
                a = grow_left(a)
            else:
                b = grow_right(b)
            side += 1
        find = t[a:b]
        rep = t[a:o0 + shift] + new + t[o1 + shift:b]
        r["find"], r["replace"] = find, rep
        cur[sid] = t[:o0 + shift] + new + t[o1 + shift:]
        applied[sid].append((o0, o1, len(new) - (o1 - o0)))



# ---------------- hand fixes ----------------

def hand_fixes(L, vn_by_tome, line_by_id, stats, accepted, lines=None):
    """Apply hand-fixes.tsv: rows no rule gets right.  An entry that matches no row, or
    more than one, stops the build, so a rebuild that changes the rows shows here.  An
    entry with `needs` (line ids) waits for John's accept on each of those lines (accepted:
    the ids accepted in any rulings file, as read, before the line build sets any aside):
    until then it makes no row and is counted; an add's phrase is checked all the same."""
    if lines is None:
        lines = [l for l in open(HAND, encoding="utf-8") if not l.startswith("#")]
    for e in csv.DictReader(lines, delimiter="\t"):
        e = {k: (v or "").replace("\\n", "\n") for k, v in e.items()}   # "\n" in a field: VN's paragraph break
        act, at, match = e["action"], e["line"], e["match"]
        needs = e.get("needs", "").split()
        waiting = [n for n in needs if n not in accepted]
        if waiting and not (act.startswith("add") or act == "insert"):
            stats["skip: hand fix waiting for John's ruling (needs)"] += 1
            stats.setdefault("_waiting", []).append((act, at, " ".join(waiting)))
            continue
        if act.startswith("add") or act == "insert":
            tome = at[:2]
            vn = vn_by_tome[tome]
            phrase = match.replace("^", "")
            hits = [(sid, m.start()) for sid, sec in vn.sections.items() for m in re.finditer(re.escape(phrase), sec["text"])]
            if len(hits) != 1:
                raise SystemExit(f"hand fix: {phrase!r} is in VN {len(hits)} times")
            sid, at0 = hits[0]
            if act == "insert":     # the print's words go in at ^, before VN's next word
                o0 = o1 = at0 + match.index("^")
                ui = [i for i, u in enumerate(vn.units) if u["sid"] == sid and u["o0"] == o0]
                if not ui:
                    raise SystemExit(f"hand fix: ^ is not before a word in {match!r}")
                gspan = (ui[0], ui[0])
                new = e["should_read"] + " "
            else:
                o0 = at0 + match.index(e["vn_reads"])
                o1 = o0 + len(e["vn_reads"])
                if match.count(e["vn_reads"]) != 1:
                    raise SystemExit(f"hand fix: {e['vn_reads']!r} is not once in {match!r}")
                ui = [i for i, u in enumerate(vn.units) if u["sid"] == sid and o0 <= u["o0"] and u["o1"] <= o1]
                if not ui or vn.units[ui[0]]["o0"] != o0:
                    raise SystemExit(f"hand fix: {e['vn_reads']!r} does not start on a word in {match!r}")
                gspan = (ui[0], ui[-1] + 1)
                new = e["should_read"]
            text = vn.sections[sid]["text"]
            if not e["should_read"] and text[o1:o1 + 1] == " ":
                o1 += 1
            elif not e["should_read"] and text[o0 - 1:o0] == " ":
                o0 -= 1          # no space after the words (a paragraph's end): the one before them
            if waiting:
                stats["skip: hand fix waiting for John's ruling (needs)"] += 1
                stats.setdefault("_waiting", []).append((act, at, " ".join(waiting)))
                continue
            ln = line_by_id[at]
            sec = vn.sections[sid]
            row = {"tome": tome, "vn_part": Path(sec["file"]).stem.replace(".la-en", ""), "vn_file": sec["file"],
                   "vn_section": sid, "print_location": loc_str(tome, [ln]),
                   "sort": (tome, ln["page"], ln["col"], ln["line"], gspan[0]), "source_file": HAND.name,
                   "lines": [at], "vn_context": context(vn, gspan), "vn_reads": e["vn_reads"],
                   "should_read": e["should_read"],
                   "kind": "missing words" if act == "insert" else "extra word" if not e["should_read"] else "word",
                   "basis": BASIS_JOHN if e["why"].startswith("John") else BASIS_MACHINE if e["why"].startswith("machine")
                   else "audit, checked on the page image",
                   "status": f"hand fix: {e['why']}", "edit": (sid, o0, o1, new)}
            (L.misprints if act == "add-misprint" else L.rows).append(row)
            stats[f"hand fix: {act}"] += 1
            continue
        m = [r for r in L.rows if r["should_read"] == match and any(l.startswith(at) for l in r["lines"])]
        if len(m) != 1:
            raise SystemExit(f"hand fix: {act} {at} {match!r} matches {len(m)} rows")
        r = m[0]
        if act in ("should", "respan") and not r.get("edit"):
            raise SystemExit(f"hand fix: {act} {at} {match!r}: the row has no edit")
        if act == "drop":
            L.rows.remove(r)
        elif act == "misprint":
            L.rows.remove(r); r["status"] = ""; L.misprints.append(r)
        elif act == "should":
            sid, o0, o1, _ = r["edit"]
            r["should_read"], r["edit"] = e["should_read"], (sid, o0, o1, e["should_read"])
        elif act == "respan":
            sid, o0, o1, _ = r["edit"]
            text = vn_by_tome[r["tome"]].sections[sid]["text"]
            near = [x.start() for x in re.finditer(re.escape(e["vn_reads"]), text) if abs(x.start() - o0) < 150]
            if len(near) != 1:
                raise SystemExit(f"hand fix: {e['vn_reads']!r} is near {at} {len(near)} times")
            a = near[0]
            vn = vn_by_tome[r["tome"]]
            ui = [i for i, u in enumerate(vn.units) if u["sid"] == sid and a <= u["o0"] and u["o1"] <= a + len(e["vn_reads"])]
            if not ui or vn.units[ui[0]]["o0"] != a:
                raise SystemExit(f"hand fix: {e['vn_reads']!r} does not start on a word near {at}")
            r["vn_context"] = context(vn, (ui[0], ui[-1] + 1))
            r.update({"vn_reads": e["vn_reads"], "should_read": e["should_read"], "kind": "word order",
                      "edit": (sid, a, a + len(e["vn_reads"]), e["should_read"])})
        else:
            raise SystemExit(f"hand fix: unknown action {act}")
        r["status"] = (r["status"] + "; " if r.get("status") else "") + f"hand fix: {e['why']}" if act != "misprint" else ""
        stats[f"hand fix: {act}"] += 1



# ---------------- round trip ----------------

QUOTES = str.maketrans({c: '"' for c in "«»„“”‚‘’"})


def tokens(s):
    """(key, punctuation after) for each word unit of s; quotation marks of every style are
    one mark (VN sets « » where the print has „ ”: its style, not an error)."""
    us = list(UNIT.finditer(s))
    return [(key(m.group()), punct(s[m.end():us[i + 1].start()] if i + 1 < len(us) else "").translate(QUOTES))
            for i, m in enumerate(us)]


def window_after_edit(text, o0, o1, new, others=()):
    """VN's text with the edit made (and the other edits in its section, `others`, so a
    neighbouring row's word reads as corrected): the word before the edit, the new text,
    and the word after it (VN's inline notes dropped), as tokens; the last word's own
    trailing punctuation is left out (the print's next line decides it).  Also returns the
    indices of the edit's own words: all but the word before and the word after, where
    those are whole words of their own (a word the edit runs into is the edit's)."""
    t, shift = text, 0
    for p0, p1, pn in sorted([(o0, o1, new)] + [x for x in others if x != (o0, o1, new)], reverse=True):
        t = t[:p0] + pn + t[p1:]
        if p1 <= o0 and (p0, p1, pn) != (o0, o1, new):
            shift += len(pn) - (p1 - p0)
    a, b = o0 + shift, o0 + shift + len(new)
    t = t[:a] + "\x00" + t[a:b] + "\x01" + t[b:]
    t = re.sub(r"\^\[[^\]\x00\x01]*\]", "", t).replace("[[", "").replace("]]", "")
    # an edit inside a note (a footnote row): the note's own text, its running number dropped
    m = re.search(r"\^\[\s*(?:\d+\.\s+)?([^\]]*\x00[^\]]*\x01[^\]]*)\]", t)
    if m:
        t = m.group(1)
    a, b = t.index("\x00"), t.index("\x01")
    t = t.replace("\x00", "").replace("\x01", ""); b -= 1
    before = list(UNIT.finditer(t[:a]))
    after = UNIT.search(t, b)
    # a unit glued to the edit ("homo" + "que") is one word with it, the edit's; the
    # neighbour is then the unit beyond it
    if before and before[-1].end() == a and UNIT.match(t, a):
        before = before[:-1] if len(before) > 1 else []
        glued_lo = True
    else:
        glued_lo = False
    if after and after.start() == b and b > 0 and UNIT.match(t, b - 1):
        glued_hi, after = after, UNIT.search(t, after.end())
    else:
        glued_hi = None
    lo = before[-1].start() if before else a
    if glued_lo and not before:
        lo = list(UNIT.finditer(t[:a]))[-1].start()
    hi = after.end() if after else (glued_hi.end() if glued_hi else b)
    w = tokens(vnconv(t[lo:hi]))
    w = w[:-1] + [(w[-1][0], "")] if w else w
    nb_before, nb_after = bool(before), bool(after)
    return w, set(range(1 if nb_before else 0, len(w) - (1 if nb_after else 0))), (nb_before, nb_after)


def near(a, b):
    """Two keys for the same printed word, one of them kraken's (a letter or two off)."""
    return a == b or (min(len(a), len(b)) >= 4 and lev(a, b) <= 2)


CLOSE = set(".,;:?!»)]")
OPEN = set("«„“‚‘([")


def regap(g, pp):
    """VN's gap g between two words, with the print's punctuation pp in place of VN's own;
    VN's markup is kept: italics or bold closing the word before (at g's head), its inline
    notes, and italics or bold opening the next word (at g's tail).  A gap with VN's paragraph
    break is not rewritten (None): the printed lines can't show where a paragraph ends.
    VN's notes and markup keep their places: the print's closing marks go where VN's
    first closing mark stood (with none, after any markup that opens the gap: VN writes
    "word*." more often than "word.*"), its opening marks where VN's first opening mark
    stood (with none, just after the space).  Nor is a gap rewritten whose place for a mark
    is a guess: no space in VN's gap, or a dash or hyphen in the print's."""
    if "\n" in g:
        return None    # a paragraph break: printed lines don't show one, so the print can't settle it
    items = re.findall(r"\^\[[^\]]*\]|.", g, re.S)       # a note is one item
    if any(c in "^[]" for c in items):
        return None    # part of a note: the gap runs into one
    vq = [c for c in items if c in "«»„“”‚‘’"]       # VN's own quotation marks, in VN's style
    if len(vq) != pp.count('"'):
        return None
    pp = "".join(vq.pop(0) if c == '"' else c for c in pp)
    shut = CLOSE | set("”’")
    if any(c not in shut and c not in OPEN for c in pp):
        return None
    sp = [i for i, c in enumerate(items) if c.isspace()]
    if not sp:
        return None
    left, mid, right = items[:sp[0]], items[sp[0]:sp[-1] + 1], items[sp[-1] + 1:]
    mark = lambda c: len(c) > 1 or not punct(c)       # a note, markup, space, or nothing VN counts as a mark
    if not all(mark(c) for c in mid):
        return None    # a mark between two spaces (" - "): where the print's goes is a guess

    def place(side, marks, at_default):
        slots = [i for i, c in enumerate(side) if not mark(c)]
        if slots and len(slots) == len(marks):    # VN's marks, one for one: each takes its place
            side = list(side)
            for i, m in zip(slots, marks):
                side[i] = m
            return "".join(side)
        if len(slots) > 1 and any(not c.isspace() for c in side[slots[0] + 1:slots[-1]] if mark(c)):
            return None                           # a note or markup between VN's marks: which side is a guess
        kept = [c for c in side if mark(c)]
        first = next((i for i, c in enumerate(side) if not mark(c)), None)
        at = sum(1 for c in side[:first] if mark(c)) if first is not None else at_default(kept)
        return "".join(kept[:at]) + marks + "".join(kept[at:])

    new_left = place(left, "".join(c for c in pp if c in shut),
                     lambda kept: next((i for i, c in enumerate(kept) if c not in "*_"), len(kept)))
    new_right = place(right, "".join(c for c in pp if c not in shut), lambda kept: 0)
    if new_left is None or new_right is None:
        return None
    return new_left + "".join(c for c in mid if mark(c)) + new_right


def round_trip(rows, vn_by_tome, all_lines, ruled_text, stats):
    """Each row's edit, made in VN, must read as the print does: the word before it, its
    words, and the word after it, with the punctuation between them, in the printed text
    of its lines and the line on each side (John's reading where he ruled, the reader's
    line a machine verdict rests on, kraken's elsewhere).  The words beside the edit may be
    a letter or two off (kraken on a line no one ruled); the edit's own words may not.
    Where only the punctuation between the words differs, the edit is widened to the
    words beside it and takes the print's punctuation, VN's markup kept (regap).  A row
    that still does not read as the print is held for review (r["review"]), and so is a row
    whose printed lines are not found: nothing passes unexamined."""
    pos = {t: {ln["id"]: i for i, ln in enumerate(all_lines[t])} for t in all_lines}
    by_sec = collections.defaultdict(list)
    for r in rows:
        if r.get("edit") and not r.get("move"):
            sid, o0, o1, new = r["edit"]
            by_sec[(r["tome"], sid)].append((o0, o1, new))
    looked = 0
    for r in rows:
        if r.get("move"):
            stats["round trip: move rows, checked by the move check and the line check"] += 1
            continue
        e = r.get("edit")
        if not e:
            r["review"] = r.get("review") or "round trip: the row has no edit to check"
            stats["round trip: held, no edit"] += 1
            continue
        T = all_lines[r["tome"]]
        seen = r.get("_seen") or {}
        idx = sorted(pos[r["tome"]][l] for l in r.get("lines", []) if l in pos[r["tome"]])
        if idx:
            lines = T[max(idx[0] - 2, 0): idx[-1] + 3]
        else:
            lines = [{"id": l, "ocr": []} for l in r.get("lines", []) if l in seen or l in ruled_text]
        if not lines:
            r["review"] = r.get("review") or "round trip: no printed line to check against"
            stats["round trip: held, no printed line found"] += 1
            continue
        looked += 1
        ptext, _ = print_units(lines, {**ruled_text, **seen})
        pt = tokens(vnconv(ptext))
        sid, o0, o1, new = e
        text = vn_by_tome[r["tome"]].sections[sid]["text"]
        others = list(by_sec[(r["tome"], sid)])
        others.remove((o0, o1, new))
        if any(x[0] < o1 and o0 < x[1] or o0 < x[0] == x[1] < o1 or x[0] < o0 == o1 < x[1] or x[:2] == (o0, o1)
               for x in others):
            # the window would be built from stale offsets; find_replace marks one of them anyway
            r["review"] = r.get("review") or "round trip: overlaps another edit in its section"
            stats["round trip: held, overlaps another edit"] += 1
            continue
        w, ew, sides = window_after_edit(text, o0, o1, new, by_sec[(r["tome"], sid)])
        # a deletion: where the print still reads as VN did (the deleted words between the same
        # neighbours), the deletion contradicts it.  Only for deletions: an insertion's two
        # neighbours often recur inside the inserted text ("componitur ex" + "simplicibus ... ex"),
        # and the Latin repeats its phrases within a few lines ("ut dicitur in" ... "ut dicetur in")
        w_old, ew_old, sides_old = window_after_edit(text, o0, o1, text[o0:o1], others)
        def find(pt):
            """Where the window's words stand in the print: {k: the print's punctuation after
            window word k}, for every k but the last.  The words beside the edit may be a
            letter or two off; the edit's own words (ew) may not, and must all be in the
            match, with at least one word beside them, so a deletion is checked on its two
            neighbours standing together, one on each side.  The print text may start just
            after the word before (that line not read here) or end just before the word
            after.  Where the window stands in more than one place and the places' punctuation
            differs, the place is not known: no match."""
            c = candidates(w, ew, sides, pt)
            if not c or any(x[k] != y[k] for x in c for y in c for k in x.keys() & y.keys()):
                return None
            # a mark only some places show (a place cut off at the excerpt's edge lacks it)
            # may confirm VN's own, never change it
            hit = {k: v for x in c for k, v in x.items()}
            if any(hit[k] != w[k][1] for k in hit if not all(k in x for x in c)):
                return None
            return hit
        def candidates(w, ew, sides, pt):
            found, n = [], len(w)
            if not ew and not all(sides):
                return []                           # a deletion is placed by both its neighbours
            for off in (0, 1):                      # off 1: the print text starts after the word before
                if off and (0 in ew or not ew):
                    continue
                for i in range(1 if off else len(pt)):
                    seg = pt[i:i + n - off]
                    if not seg or len(seg) < n - off - (0 if n - 1 in ew or not ew else 1):
                        continue
                    pairs = list(zip(range(off, off + len(seg)), seg))
                    if not ew <= {k for k, _ in pairs} or len(pairs) < min(2, n):
                        continue
                    if not all(w[k][0] == t[0] if k in ew else near(w[k][0], t[0]) for k, t in pairs):
                        continue
                    found.append({k: t[1] for k, t in pairs if k < n - 1 and (k, t) != pairs[-1] or k < n - 1 and i + len(seg) < len(pt)})
            return found
        hit = find(pt)
        if hit is not None and not ew and ew_old and candidates(w_old, ew_old, sides_old, pt):
            r["review"] = r.get("review") or "round trip: the print also reads as VN did here: " + \
                " ".join(k + p for k, p in w_old) + " | print: " + ptext[:300]
            stats["round trip: held, the print also reads as VN"] += 1
            continue
        if hit is not None and all(hit[k] == w[k][1] for k in hit):
            continue
        if hit is not None and seen:
            # a machine row: take the reader's punctuation only where kraken's line has it too
            # (Opus reads a speck as a stop: "propositionem non . tenetur", t1 pdf p. 271 L 16)
            k_hit = find(tokens(vnconv(print_units(lines, ruled_text)[0])))
            if k_hit is None or any(k_hit.get(k) != hit[k] for k in hit if hit[k] != w[k][1]):
                hit = None
        if hit is not None:
            # only the punctuation differs: widen the edit to the words beside it, in VN's own
            # text, when no other row's edit lies in that stretch
            # words inside a note that does not hold the edit are not neighbours
            masked = re.sub(r"\^\[[^\]]*\]", lambda m: m.group() if m.start() < o0 and o1 <= m.end() else " " * len(m.group()), text)
            us = list(UNIT.finditer(masked))
            prev = [m for m in us if m.end() <= o0]
            nxt = [m for m in us if m.start() >= o1]
            if prev and nxt:
                lo, hi = prev[-1].end(), nxt[0].start()
                if not any(x != (o0, o1, new) and x[0] < hi and x[1] > lo for x in by_sec[(r["tome"], sid)]):
                    mid = text[lo:o0] + new + text[o1:hi]
                    # its words found with the same mask: a note stays inside its gap
                    mu = list(UNIT.finditer(masked[lo:o0] + new + masked[o1:hi]))
                    gaps = [mid[:mu[0].start()] if mu else mid] + [mid[mu[k].end():mu[k + 1].start()] for k in range(len(mu) - 1)] \
                        + ([mid[mu[-1].end():]] if mu else [])
                    if len(gaps) == len(w) - 1:
                        out, ng = "", ""
                        for k, g in enumerate(gaps):
                            vp = punct(re.sub(r"\^\[[^\]]*\]", "", g)).translate(QUOTES)
                            ng = regap(g, hit[k]) if k in hit and hit[k] != vp else g
                            if ng is None:
                                break
                            out += ng
                            if k < len(mu):
                                out += mu[k].group()
                        if ng is not None:
                            by_sec[(r["tome"], sid)].remove((o0, o1, new))
                            r["edit"] = (sid, lo, hi, out)
                            by_sec[(r["tome"], sid)].append((lo, hi, out))
                            r["punct_fixed"] = True
                            stats["round trip: punctuation beside the edit taken from the print"] += 1
                            continue
        r["review"] = r.get("review") or "round trip: VN with this edit does not read as the print: " + \
            " ".join(k + p for k, p in w) + " | print: " + ptext[:300]
        stats["round trip: held, edit does not read as the print"] += 1
    stats["round trip: rows examined"] = looked
    if not looked:
        raise SystemExit("round trip: examined no rows")


# ---------------- row gate ----------------

def row_gate(rows, vn_by_tome, words):
    """Rows with the shapes the 12-09 audit found wrong, listed on every build so a new
    fault shows the day it appears (row-gate.tsv).  It lists; it removes nothing."""
    out = []
    for r in rows:
        if r.get("move"):
            out.append((r["n"], r["print_location"], r["basis"][:30], r["vn_reads"][:80], r["should_read"][:120],
                        f"move: {r['move'][0]} {r['move'][1]}"))
            continue
        why = []
        vw = UNIT.findall(vnconv(r["vn_reads"]).replace("*", ""))
        pw = UNIT.findall(vnconv(r["should_read"]))
        if len(vw) - len(pw) >= 2:
            why.append(f"drops {len(vw) - len(pw)} VN words")
        odd = [w for w in pw if re.search(r"[a-z][A-Z]", w) or (len(w) > 3 and not re.fullmatch(r"[IVXLCDM]+", w)
                                                                and not words.ok(w) and not words.ok(w, corpus=False))]
        if odd:   # a "may be a misprint" status is a doubt, not a pass (reperiru, t3 pdf p. 262)
            why.append("print word in no word list: " + " ".join(odd[:3]))
        if len(pw) >= 5 and len(pw) > 2 * len(vw):
            text = C.fold(vn_by_tome[r["tome"]].sections[r["vn_section"]]["text"])
            keys = [C.fold(w) for w in pw]
            hit = sum(" ".join(keys[a:a + 5]) in text for a in range(len(keys) - 4))
            if hit:
                why.append(f"VN's section already has {hit} five-word runs of the insertion")
        if why:
            out.append((r["n"], r["print_location"], r["basis"][:30], r["vn_reads"][:80], r["should_read"][:120], "; ".join(why)))
    with open(OUT / "row-gate.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["n", "print_location", "basis", "vn_reads", "should_read", "why"])
        for x in out:
            w.writerow([str(v).replace("\n", "\\n").replace("\t", " ") for v in x])
    c = collections.Counter(re.sub(r":.*|\d+ ", "", why) for x in out for why in x[5].split("; "))
    print(f"row gate: {len(out)} rows to look at -> {OUT / 'row-gate.tsv'}: " + ", ".join(f"{k} {v}" for k, v in c.most_common()))

# ---------------- self-test ----------------

KNOWN = [  # (location prefix, VN reads, should read, phrase in the right VN section, kind)
    ("(pdf p. 200), right column", "videlicet", "scilicet", "alios gradus, videlicet vegetativum", None),
    ("(pdf p. 200), right column", "NIHILMINUS", "NIHILOMINUS", "NIHILMINUS ASSERENDUM EST", None),
    ("(pdf p. 200), left column", "intrinsice", "intrinsece", "formae intrinsice et per se", None),
    ("(pdf p. 113), left column, line 10", "Febifecaxis", "Febiferaxis", "Febifecaxis obit terras", None),
    ("(pdf p. 113), left column, line 15", "Febifecaxis", "Febiferaxis", "Febifecaxis* habet quinque", None),
    ("(pdf p. 113), left column, line 10", "spherámque", "spheramque", "terras spherámque", None),
    ("(pdf p. 496), right column", None, "comitatur ipsam naturam ubicumque", "convertentiam, quandoque sit", "missing line"),
    ("(pdf p. 55), left column", "cuando", "quando", "cuando considerantur", None),
]
PLACEMENT_ONLY = {"t2-p0025-L-08", "t2-p0026-L-46", "t2-p0026-R-42"}


def section_with(vn_by_tome, phrase):
    hits = [(t, sid) for t, vn in vn_by_tome.items() for sid, s in vn.sections.items() if phrase in s["text"]]
    return hits


def stops(f):
    """Does f stop the build?"""
    try:
        f()
    except SystemExit:
        return True
    return False


class FakeVN:
    tome = "t0"

    def __init__(self, texts):
        self.sections = {sid: {"text": t} for sid, t in texts.items()}


def self_test(rows, misprints, vn_by_tome, line_by_id):
    # moves (moves.tsv): the build stops on a cut or a paste point off a paragraph's edge, on
    # text the target already holds, on an edit across the cut or at its edges or at the paste
    # point, and on a ruled target line holding none of the move's VN words
    spec = {"id": "x", "tome": "t0", "cut_from": "## HEAD", "cut_to": "Cc dd.", "paste_after": "Ee ff."}
    src = "Aa bb.\n\n## HEAD\n\nCc dd."
    mv = resolve_move(FakeVN({1: src, 2: "Ee ff."}), spec)
    assert (mv["src"], mv["o0"], mv["o1"], mv["dst"], mv["at"], mv["anchor"]) == (1, src.index("\n\n##"), len(src), 2, 6, "Ee ff.")
    assert stops(lambda: resolve_move(FakeVN({1: "Aa bb. ## HEAD\n\nCc dd.", 2: "Ee ff."}), spec))     # cut mid-paragraph
    assert stops(lambda: resolve_move(FakeVN({1: src + " Gg.", 2: "Ee ff."}), spec))                  # cut ends mid-paragraph
    assert stops(lambda: resolve_move(FakeVN({1: src, 2: "Ee ff. Hh."}), spec))                       # paste mid-paragraph
    assert stops(lambda: resolve_move(FakeVN({1: "Aa bb.", 2: "Ee ff." + src[6:]}), spec))           # already moved
    o0, o1 = mv["o0"], mv["o1"]
    assert stops(lambda: check_move_edges([mv], [(1, 3, o0 + 4, "x")]))       # an edit across the cut
    assert stops(lambda: check_move_edges([mv], [(1, o0 + 4, o1 + 0, "x")]))  # ... ending at its end
    assert stops(lambda: check_move_edges([mv], [(1, o1 - 1, o1 + 1, "x")]))  # an edit across the cut's end
    assert stops(lambda: check_move_edges([mv], [(1, o0, o0 + 4, "x")]))      # starting at its start
    assert stops(lambda: check_move_edges([mv], [(1, o0, o0, "x")]))          # an insertion at the cut's start
    assert stops(lambda: check_move_edges([mv], [(1, o1, o1, "x")]))          # ... at its end
    assert stops(lambda: check_move_edges([mv], [(2, 6, 6, "x")]))            # ... at the paste point
    assert stops(lambda: check_move_edges([mv], [(2, 6, 9, "x")]))            # an edit starting at the paste point
    assert not stops(lambda: check_move_edges([mv], [(2, 3, 6, "x")]))        # one ending at it, before it, is made:
    fr = [{"tome": "t0", "edit": (2, 3, 6, "FF."), "status": ""},             # the edit, then the span
          {"tome": "t0", "edit": (1, o0, o1, ""), "status": "", "move": ("cut", "x")},
          {"tome": "t0", "edit": (2, 6, 6, ""), "status": "", "move": ("paste", "x")}]
    tx = {1: src, 2: "Ee ff."}
    find_replace(fr, {"t0": FakeVN(tx)})
    for r in fr:
        assert not r["status"] and count_occ(tx[r["edit"][0]], r["find"]) == 1, r
        tx[r["edit"][0]] = tx[r["edit"][0]].replace(r["find"], r["replace"], 1)
    assert tx == {1: "Aa bb.", 2: "Ee FF." + src[o0:]}, tx
    assert stops(lambda: check_move_edges([mv], [(2, 4, 8, "x")]))            # ... across it
    assert not stops(lambda: check_move_edges([mv], [(1, o0 + 4, o0 + 6, "x"), (2, 0, 2, "x"), (1, 0, 2, "x")]))
    # a ruled target line holding VN words, none of them the move's, stops; one with a word of
    # the move's does not, and is counted
    assert stops(lambda: check_ruled_targets([{"id": "a", "move": "x", "toks": [5], "move_toks": []}], {"a": {}}))
    assert check_ruled_targets([{"id": "a", "move": "x", "toks": [5, 7], "move_toks": [7]}, {"id": "b", "toks": []}],
                               {"a": {}, "b": {}}) == {"x": [1, 0]}
    # put_span: a span token the line build already set on a target line ends on one line only
    # (span 1-3, "aa bb cc"; the line build put 1 and 2 outside the targets and 2 on the wrong
    # target line too)
    out_, t0_, t1_ = ({"id": "o", "toks": [1, 2], "ocr": []}, {"id": "t0", "toks": [9], "ocr": ["aa", "bb"]},
                      {"id": "t1", "toks": [2], "ocr": ["cc"]})
    assert put_span([out_, t0_, t1_], [t0_, t1_], [1, 2, 3], ["aa", "bb", "cc"]) == ["o"]
    assert (out_["toks"], t0_["toks"], t1_["toks"], t0_["move_toks"], t1_["move_toks"]) == ([], [1, 2, 9], [3], [1, 2], [3])
    # ... and edge and unboxed marks: one earned on a line outside the targets goes, and one a
    # target line had from the line build stays if the token stays on that line
    out_ = {"id": "o", "toks": [1], "edge_toks": [1], "nobox_toks": [1], "ocr": []}
    t0_ = {"id": "t0", "toks": [2, 3, 9], "edge_toks": [2, 9], "nobox_toks": [3], "ocr": ["aa", "bb"]}
    t1_ = {"id": "t1", "toks": [], "ocr": ["cc"]}
    put_span([out_, t0_, t1_], [t0_, t1_], [1, 2, 3], ["aa", "bb", "cc"])
    assert (out_["edge_toks"], out_["nobox_toks"], t0_["toks"], t0_["edge_toks"], t0_["nobox_toks"], t1_["toks"]) \
        == ([], [], [1, 2, 9], [2, 9], [], [3]) and "edge_toks" not in t1_
    # a hand fix with `needs` makes no row until John accepts its lines, and one when he has
    hand = [l for l in open(HAND, encoding="utf-8") if not l.startswith("#")]
    head, need = hand[0], [l for l in hand[1:] if (next(csv.DictReader([hand[0], l], delimiter="\t")).get("needs") or "").strip()]
    assert len(need) >= 2, "no hand fix with `needs` to test"
    ids = {i for l in need for i in next(csv.DictReader([head, l], delimiter="\t"))["needs"].split()}
    c, Lw = collections.Counter(), Ledger()
    hand_fixes(Lw, vn_by_tome, line_by_id, c, {}, [head] + need)
    assert not Lw.rows and c["skip: hand fix waiting for John's ruling (needs)"] == len(need)
    # ... it gates on the accepts as read (main's `accepted`), so an accept the line build sets
    # aside later (apply_hang drops a column's foot from `ruled`) still makes the row
    ruled_ = {i: {"detail": "x"} for i in ids}
    accepted_ = frozenset(ruled_)
    ruled_.clear()
    c, La = collections.Counter(), Ledger()
    hand_fixes(La, vn_by_tome, line_by_id, c, accepted_, [head] + need)
    assert len(La.rows) == len(need) and not c["skip: hand fix waiting for John's ruling (needs)"]
    for r in La.rows:      # a deletion takes one space with it, after the words or else before them
        sid, e0, e1, new = r["edit"]
        assert new == "" and vn_by_tome[r["tome"]].sections[sid]["text"][e0:e1] in (" " + r["vn_reads"], r["vn_reads"] + " ")
    # a stale verdict holds when VN's words only moved at the line's edges, away from it
    # (t3 pdf p. 150 R 0, t3 pdf p. 158 R 0), not when its own words moved (t2 pdf p. 370 L 45)
    # or the line's words changed inside (t2 pdf p. 882 L 36, "fulminis. Si" became "ful-")
    assert still_holds("adscendunt", "ab oculis adscendunt species ad sensum".split(),
                       "oculis adscendunt species ad sensum".split())
    assert still_holds("caelum", "ut caelum. Nam sol cum".split(), "distantia, ut caelum. Nam sol cum".split())
    assert not still_holds("explicuimus quaest. seq.", "illis, ut explicuimus quaest. seq.".split(),
                           "illis, ut explicuimus".split())
    assert not still_holds("et", ["et", "non", "et"], ["non", "et"])
    assert not still_holds("fulminis. Si", "laeso, quia non restitit vehementiae fulminis. Si".split(),
                           "laeso, quia non restitit vehementiae ful-".split())
    vnb = [["a", [1]], ["continetur", [2]], ["in", None], ["materia", None]]
    assert hang_split(vnb, ["a", "contine-"]) == (["a", "continetur"], ["tur", "in", "materia"], True)
    assert hang_split(vnb, ["a", "continetur"]) == (["a", "continetur"], ["", "in", "materia"], True)
    assert hang_split(vnb, ["a", "continea-"]) == (["a", "continetur"], ["", "in", "materia"], False)
    assert hang_split([["a", [1]], ["b", None]], ["a"]) == (["a", "b"], [], True)
    # the box missed the line's own last word: it stays, the next two hang
    assert hang_split([["de", [1]], ["explanaverat.", None], ["TERTIA", None], ["SPECIES.", None]],
                      ["de", "explicaverat."]) == (["de", "explanaverat."], ["", "TERTIA", "SPECIES."], True)
    # case and ae folded: VN's praeterea, VN's *qualitatem
    assert hang_split([["Et", [1]], ["praeterea", None], ["x", None], ["y", None]], ["Et", "præ-"])[1:] == (["terea", "x", "y"], True)
    assert hang_split([["in", [1]], ["*qualitatem", None], ["x", None], ["y", None]], ["in", "qua-"])[1:] == (["litatem", "x", "y"], True)
    # a stray print token (a gutter number): what lies past the print's word count still moves
    assert hang_split([["de", [1]], ["fine", [1]], ["TERTIA", None], ["SPECIES.", None]], ["de", "fine", "5"]) \
        == (["de", "fine", "TERTIA"], ["", "SPECIES."], True)
    assert edge_unboxed([False, True, False, False]) == {0, 2, 3} and edge_unboxed([True, True]) == set()
    assert edge_unboxed([False, True, False, False], top=False) == {2, 3}
    assert rest_after("coniuncta", "conjunc-") is None and rest_after("aristoteles", "a-") is None
    ys = [{"_kind": "body", "_fw": False, "page": 1, "col": "L", "_y": y} for y in (100, 180)] + \
         [{"_kind": "body", "_fw": False, "page": 2, "col": "L", "_y": 40 * n} for n in range(20)]
    ab, be = unread_sides(ys)
    assert 1 in ab and 0 in be          # two lines with an unread line between them
    assert protected_loss(["fulminis", "si"], ["fulsi"], [True, True])
    assert not protected_loss(["quod", "si"], ["quodsi"], [True, True])          # VN split a word the print joins
    assert not protected_loss(["etiam", "enim"], ["etenim"], [False, False])     # words on a read line: ruled as usual
    assert not protected_loss(["a"], ["b"], [True])                              # no words lost
    # t2 p. 229: five words on no line and "effective", which maps to the next line
    assert protected_loss(["calefaciunt", "ad", "inuicem", "ut", "stomachus", "effectiue"], [], [True] * 5 + [False])
    fails = []
    for loc, vr, sr, phrase, kind in KNOWN:
        secs = section_with(vn_by_tome, phrase)
        m = [r for r in rows if loc in r["print_location"] and sr in r["should_read"]
             and (vr is None or vr in r["vn_reads"]) and (kind is None or r["kind"] == kind)]
        if not m:
            fails.append(f"known correction missing: {loc} {vr} -> {sr}")
        elif len(secs) != 1:
            fails.append(f"phrase {phrase!r} is in {len(secs)} VN sections, cannot check the section")
        elif m[0]["vn_section"] != secs[0][1]:
            fails.append(f"{loc} {vr}: section {m[0]['vn_section']}, phrase is in {secs[0][1]}")
    if [r for r in rows if "(pdf p. 178), right column" in r["print_location"] and "continua" in r["vn_reads"]]:
        fails.append("com-tinua (t2 p. 178) is in the ledger")
    if not [r for r in misprints if "(pdf p. 178), right column" in r["print_location"] and "continua" in r["vn_reads"]]:
        fails.append("com-tinua (t2 p. 178) is not in the misprint list")
    bad = [r for r in rows if set(r["lines"]) & PLACEMENT_ONLY]
    if bad:
        fails.append(f"{len(bad)} rows from the t2 pp. 25-26 placement rulings: " + "; ".join(f"{r['vn_reads']}->{r['should_read']}" for r in bad))
    # no row whose only difference is VN's conventions
    conv = 0
    for r in rows:
        a = [key(u) for u in UNIT.findall(vnconv(r["vn_reads"]).replace("*", ""))]
        b = [key(u) for u in UNIT.findall(vnconv(r["should_read"]))]
        if a == b and (r["kind"] != "punctuation" or punct(r["vn_reads"]) == punct(r["should_read"])):
            conv += 1
            fails.append(f"row {r['n']} differs only by VN's conventions: {r['vn_reads']!r} / {r['should_read']!r}")
    # apply every edit to a copy of VN's text, in order
    texts = {}
    for t, vn in vn_by_tome.items():
        for sid, s in vn.sections.items():
            texts[(s["file"], sid)] = s["text"]
    applied, failed = 0, []
    nwords = lambda: sum(len(UNIT.findall(t)) for t in texts.values())
    before_moves = None
    for r in rows:
        if r.get("move") and before_moves is None:
            before_moves = nwords()
        if not r["find"]:
            failed.append((r["n"], "no find string", r["status"]))
            continue
        k = (r["vn_file"], r["vn_section"])
        t = texts[k]
        c = count_occ(t, r["find"])
        if c != 1:
            failed.append((r["n"], f"find occurs {c} times", r["find"]))
            continue
        texts[k] = t.replace(r["find"], r["replace"], 1)
        applied += 1
    # each move: two rows, the last ones; with every row made, the span's first and last
    # eight words are once in the tome, in the target section, and no word is gained or lost
    mrows = [r for r in rows if r.get("move")]
    nm = sum(len(v) for v in MOVES.values())
    if len(mrows) != 2 * nm or rows[len(rows) - len(mrows):] != mrows:
        fails.append(f"move rows: {len(mrows)} for {nm} moves, or not last")
    for r in mrows:
        if r["move"][0] != "cut":
            continue
        mv = next(m for t in MOVES.values() for m in t if m["id"] == r["move"][1])
        ws = list(re.finditer(r"\S+", r["find"]))
        tt = {k: v for k, v in texts.items() if k[1] in vn_by_tome[mv["tome"]].sections}
        for name, ph in (("first", r["find"][ws[0].start():ws[7].end()]), ("last", r["find"][ws[-8].start():ws[-1].end()])):
            where = [k[1] for k, v in tt.items() for _ in range(count_occ(v, ph))]
            if where != [mv["dst"]]:
                fails.append(f"move {mv['id']}: its {name} eight words are in sections {where}, not once in {mv['dst']}")
    if before_moves is not None and nwords() != before_moves:
        fails.append(f"the moves change the word count: {before_moves} -> {nwords()}")
    return fails, conv, applied, failed


# ---------------- main ----------------

def main():
    stats = collections.Counter()
    files = sorted({p for g in RULING_GLOBS for p in RULINGS.glob(g)})
    files = [p for p in files if not p.name.startswith(("gt-", "machine-agreed-", "sample-30"))]

    def tier(p):
        return 3 if p.stem.endswith("-rerule") else 2 if p.stem.endswith("-flags") else 1
    ruled = {}
    print("rulings files read:")
    for p in sorted(files, key=lambda p: (tier(p), p.name)):
        d = json.loads(p.read_text())
        c = collections.Counter(v.get("verdict") for v in d.values())
        print(f"  {p.name}: {len(d)} ids ({dict(c)})")
        for lid, v in d.items():
            if v.get("verdict") != "accept":
                stats["flag verdicts skipped (not a ruling)"] += 1
                continue
            old = ruled.get(lid)
            if old and old["tier"] == tier(p) and old["detail"] != v["detail"]:
                print(f"  WARNING {lid}: {old['file']} and {p.name} rule it differently; keeping {p.name}")
            ruled[lid] = {"detail": v["detail"], "file": p.name, "tier": tier(p)}
    if not files or not ruled:
        print(f"no rulings read from {RULINGS}", file=sys.stderr)
        return 1
    for lid, (detail, src) in EXTRA.items():
        ruled.setdefault(lid, {"detail": detail, "file": src, "tier": 0})
    print(f"ids ruled (accept, after overrides): {len(ruled)} (+{len(EXTRA)} from HANDOFF-JST.md)")
    # John's accepts as read, for hand fixes that wait on them (`needs`): the line build may
    # set a ruled line aside below (apply_hang, excluded pages), and the accept still stands
    accepted = frozenset(ruled)

    recs = [json.loads(l) for l in open(MACHINE, encoding="utf-8")]
    print(f"machine verdicts: {MACHINE.name}: {len(recs)} records")
    for f in MACHINE_MORE:
        more = [dict(json.loads(l), source=f.name) for l in open(f, encoding="utf-8")]
        print(f"machine verdicts: {f.name}: {len(more)} records")
        recs += more
    by_tome = load_lines()
    unsure = apply_hang(by_tome, {k: v["detail"] for k, v in ruled.items()})
    for lid in unsure:
        if ruled.pop(lid, None):
            stats["skip: split word at a column's foot, other half on an unread line (foot read)"] += 1
    stats["skip machine: split word at a column's foot, other half on an unread line"] += sum(r["id"] in unsure for r in recs)
    recs = [r for r in recs if r["id"] not in unsure]
    L = Ledger()
    vn_by_tome, mapped = {}, {}
    unmapped_ruled, ruled_targets = [], {}
    for tome in ("t1", "t2", "t3"):
        vn_by_tome[tome] = VN(tome)
        mapped[tome] = map_lines(by_tome[tome], vn_by_tome[tome], stats)
        ruled_targets.update(check_ruled_targets(mapped[tome], ruled))
        unmapped_ruled += [ln["id"] for ln in mapped[tome] if ln["id"] in ruled and ln["unmapped"]]
    words = Words(vn_by_tome)
    reiser_pages()
    for lid in list(ruled):
        why = EXCLUDE_PAGES.get(tuple(lid.split("-")[:2]))
        if why:
            stats[f"skip: ruled line on an excluded page ({why})"] += 1
            del ruled[lid]
    recs_kept = []
    for r in recs:
        why = EXCLUDE_PAGES.get(tuple(r["id"].split("-")[:2]))
        if why:
            stats[f"skip machine: excluded page ({why})"] += 1
        else:
            recs_kept.append(r)
    for tome in ("t1", "t2", "t3"):
        vn, lines = vn_by_tome[tome], mapped[tome]
        ids = {ln["id"] for ln in lines}
        r_t = {k: v for k, v in ruled.items() if k in ids}
        stats[f"ruled lines in {tome}"] = len(r_t)
        compare_tome(tome, vn, lines, r_t, words, L, stats)
        machine(tome, vn, lines, r_t, words, L, stats, [r for r in recs_kept if r["id"].startswith(tome + "-")])
    notes(vn_by_tome, L, stats)
    # ruled lines whose card showed VN words differing from John's line, yet no row and
    # no misprint came of them: the line builder placed VN's words wrongly (or split a
    # word wrongly at the line's end), VN's text is right
    hit = {l for r in L.rows + L.misprints for l in r["lines"]}
    placed = 0
    for tome in ("t1", "t2", "t3"):
        for ln in mapped[tome]:
            if ln["id"] in ruled and ln["id"] not in hit:
                a = [C.fold(w) for w in ln["vn"] if C.fold(w)]
                b = [C.fold(w) for w in ruled[ln["id"]]["detail"].split() if C.fold(w)]
                placed += a != b
    stats["ruled lines whose card differed only by the line builder's placement"] = placed
    missing = [k for k in ruled if not any(k in {l["id"] for l in by_tome[t]} for t in by_tome)]
    if missing:
        print(f"ruled ids not in lines.jsonl: {missing}")

    # VN's editor already notes some of the print's misprints ("the print reads X; read Y"):
    # where a row is one of those, VN is right and the row belongs in the misprint list
    noted = 0
    for r in list(L.rows):
        text = vn_by_tome[r["tome"]].sections[r["vn_section"]]["text"]
        for m in re.finditer(r"the print reads ([^;\]]+); read ([^\]]+?)\.?\]", text):
            pr, vr = C.fold(m.group(1)), C.fold(m.group(2))
            if pr and vr and pr in C.fold(r["should_read"]) and vr in C.fold(r["vn_reads"]):
                L.rows.remove(r)
                r["status"] = f"VN's note: the print reads {m.group(1)}; read {m.group(2)}"
                L.misprints.append(r); noted += 1
                break
    stats["skip: misprint VN's own note already records (misprint list)"] = noted
    line_by_id = {ln["id"]: ln for t in by_tome.values() for ln in t}
    hand_fixes(L, vn_by_tome, line_by_id, stats, accepted)
    moves = [mv for t in ("t1", "t2", "t3") for mv in MOVES[t]]
    check_move_edges(moves, [r["edit"] for r in L.rows if r.get("edit")])
    rows = sorted(L.rows, key=lambda r: (r["sort"][0], r["sort"][1], r["sort"][2], r["sort"][3], r["sort"][4]))
    rows += [r for mv in moves for r in move_rows(mv, vn_by_tome[mv["tome"]], line_by_id)]   # numbered last
    for n, r in enumerate(rows, 1):
        r["n"] = n
    round_trip(rows, vn_by_tome, ALL_LINES, {k: v["detail"] for k, v in ruled.items()}, stats)
    # rows the round trip holds stay out of the export until reviewed (held-review.tsv)
    held_rt = [r for r in rows if r.get("review")]
    rows = [r for r in rows if not r.get("review")]
    check_move_edges(moves, [r["edit"] for r in rows if r.get("edit") and not r.get("move")])   # the round trip widens some
    for n, r in enumerate(rows, 1):
        r["n"] = n
    find_replace(rows, vn_by_tome)
    mis = sorted(L.misprints, key=lambda r: r["sort"])
    for n, r in enumerate(mis, 1):
        r["n"] = n
        r["find"] = r["replace"] = ""
    # the self-test before any output is written: a failing ledger (a move whose paste made
    # no find string, say) leaves the files as they were
    fails, conv, applied, failed = self_test(rows, mis, vn_by_tome, line_by_id)
    if fails or failed:
        for f in failed[:30]:
            print(f"  edit not applied: row {f[0]}: {f[1]}: {f[2]!r}")
        for f in fails:
            print(f"SELF-TEST FAIL: {f}")
        print(f"self-test: edits applied cleanly to a copy of VN: {applied} of {len(rows)}; nothing written")
        return 1
    with open(OUT / "held-review.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["print_location", "basis", "vn_reads", "should_read", "lines", "why"])
        for r in held_rt:
            w.writerow([str(x).replace("\t", " ").replace("\n", "\\n") for x in
                        (r["print_location"], r["basis"], r["vn_reads"], r["should_read"], " ".join(r.get("lines", [])), r["review"])])
    print(f"held for review (the round trip): {len(held_rt)} -> {OUT / 'held-review.tsv'}")

    OUT.mkdir(parents=True, exist_ok=True)
    for path, rs in ((OUT / "vn-corrections.tsv", rows), (OUT / "vn-emended-misprints.tsv", mis)):
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
            w.writerow(COLS)
            for r in rs:
                w.writerow([str(r.get(c, "")).replace("\t", " ").replace("\n", "\\n") for c in COLS])
    # for the review pages (prune_queue.py): which lines the ledger already corrects, and which are footnotes
    by_line = collections.defaultdict(list)
    for r in rows:
        for lid in r.get("lines", []):
            by_line[lid].append({"n": r["n"], "vn_reads": r["vn_reads"], "should_read": r["should_read"],
                                 "status": r.get("status", ""), "review": r.get("review", "")})
    # each edit where it falls in VN's text, for pages that show VN as corrected (column_page.py)
    (VN_DIR / "scan/work/ledger-edits.json").write_text(json.dumps(
        [{"n": r["n"], "tome": r["tome"], "sid": r["edit"][0], "o0": r["edit"][1], "o1": r["edit"][2],
          "new": r["edit"][3], "lines": r.get("lines", []), "review": r.get("review", ""), "status": r.get("status", "")}
         for r in rows if r.get("edit") and not r.get("move")], ensure_ascii=False))
    # the moves, at VN's own offsets, for tome_align.ours_of to splice (kept out of ledger-edits.json,
    # where the cut would blank its text on the column pages)
    MOVES_OUT.write_text(json.dumps([{k: mv[k] for k in ("id", "tome", "src", "o0", "o1", "dst", "at", "head", "tail", "anchor")}
                                     for mv in moves], ensure_ascii=False, indent=1) + "\n")
    (VN_DIR / "scan/work/ledger-lines.json").write_text(json.dumps(
        {"made_from": str(LINES), "rows": by_line, "footnotes": sorted(FOOTNOTE_IDS)}, ensure_ascii=False))
    with open(VN_DIR / "scan/work/stale-verdicts.jsonl", "w", encoding="utf-8") as f:
        f.write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in STALE))
    print(f"lines whose VN words moved since {OLD_LINES.name}: {len(MOVED)} "
          f"(verdicts on them kept where only the line's edges moved: {len(KEPT)}); "
          f"machine verdicts on them, back to cards: {len(STALE)} -> scan/work/stale-verdicts.jsonl")
    with open(OUT / "held-unread.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["tome", "line", "vn_reads", "print_reads", "from"])
        for h in L.held:
            w.writerow([str(x).replace("\t", " ").replace("\n", "\\n") for x in h])
    print(f"held back (VN words with no printed line read under them): {len(L.held)} -> {OUT / 'held-unread.tsv'}")
    (OUT / "vn-corrections.json").write_text(json.dumps(
        [{"file": r["vn_file"], "section_id": r["vn_section"], "find": r["find"], "replace": r["replace"],
          "print_location": r["print_location"], "basis": r["basis"], "status": r["status"]} for r in rows],
        ensure_ascii=False, indent=1) + "\n")

    # ---- report ----
    print(f"lines in lines.jsonl: {sum(len(v) for v in by_tome.values())}; "
          f"with a VN piece that could not be mapped: {stats['lines with an unmapped VN piece']} "
          f"({stats['pieces unmapped']} pieces)")
    print(f"ruled lines with an unmapped VN piece: {len(unmapped_ruled)} {unmapped_ruled[:10]}")
    print(f"ruled lines with no VN words near them: {stats['ruled lines with no VN words near them']} {stats.get('_unplaced', [])[:10]}")
    print(f"moves: {len(moves)}" + "".join(
        f"; {mv['id']} cut {mv['src']}[{mv['o0']}:{mv['o1']}] {mv['words']} words -> after {mv['dst']}[{mv['at']}]; "
        f"anchor {mv['after_line']} confirmed by {LINES.name}; span tokens taken off {len(mv['taken'])} lines outside "
        f"the target {mv['taken']}; target lines holding VN words: {mv['held']} of {mv['targets']}; "
        f"ruled target lines: {ruled_targets.get(mv['id'], [0, 0])[0]}, with none of its words: "
        f"{ruled_targets.get(mv['id'], [0, 0])[1]}" for mv in moves) + f" -> {MOVES_OUT.name}")
    print(f"hand fixes waiting for John's ruling (needs): {len(stats.get('_waiting', []))} {stats.get('_waiting', [])}")
    print("ledger rows by basis and kind:")
    for (b, k), n in sorted(collections.Counter((r["basis"], r["kind"]) for r in rows).items()):
        print(f"  {n:5d}  {b} / {k}")
    print(f"  {len(rows):5d}  total; with a check status: {sum(1 for r in rows if r['status'])}")
    print(f"misprint list rows: {len(mis)}")
    print("skipped, by reason:")
    for k, n in sorted(stats.items()):
        if k.startswith(("skip", "flag", "machine", "ruled lines whose", "round trip")) and not k.startswith("_"):
            print(f"  {n:6d}  {k}")
    for k in ("_overlap", "_machine_unfound", "_machine_unplaced", "_edge", "_vn_has", "_waiting"):
        if stats.get(k):
            print(f"{k[1:]}: {len(stats[k])}; first: {stats[k][:5]}")

    row_gate(rows, vn_by_tome, words)
    print(f"self-test: rows differing only by VN's conventions: {conv}")
    print(f"self-test: edits applied cleanly to a copy of VN: {applied} of {len(rows)}")
    print("self-test passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
