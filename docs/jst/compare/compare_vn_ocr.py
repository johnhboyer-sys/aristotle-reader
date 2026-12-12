"""Collate Vetera Novis's Latin against Tesseract's read of Reiser, tome by tome.

Usage: python compare_vn_ocr.py VN_DIR OCR_DIR OUT_DIR [--tomes t1,t2,t3] [--lexicon PATH] [--kraken READ_DIR]

VN_DIR holds the *.la-en.json exports; OCR_DIR holds t1/ t2/ t3/ with pNNNN-{L,R}.hocr
and split.json from ocr_reiser.py.  Writes OUT_DIR/flags.jsonl (one disagreement a
line, with page, column and line box) and OUT_DIR/pages.json (per page: words
compared and flags by class).

Both texts are folded before comparing: lower case, accents dropped, ae for æ,
i for j, u for v, punctuation and pure numbers dropped.  Running heads (page_heads;
headings below them stay, as kind "heading" lines `<first body id>+hN`) and footnotes (type smaller than the column's body) are left out of the
OCR; VN's inline notes ^[...] are left out of VN.  Footnotes are not compared.
"""
import argparse, collections, difflib, html, json, re, sys, unicodedata
from pathlib import Path

PARTS = {  # tome -> VN parts in print order
    "t1": ["prima-pars-artis-logicae", "secunda-pars-artis-logicae"],
    "t2": ["prima-pars-philosophiae-naturalis", "secunda-pars-philosophiae-naturalis"],
    "t3": ["tertia-pars-philosophiae-naturalis"],
}
LEXICON = "/Applications/Diogenes.app/Contents/dependencies/data/latin-analyses.txt"


def fold(w: str) -> str:
    w = unicodedata.normalize("NFD", w.lower().replace("æ", "ae").replace("œ", "oe"))
    w = "".join(c for c in w if not unicodedata.combining(c))
    w = w.replace("j", "i").replace("v", "u")
    return re.sub(r"[^a-z]", "", w)


def load_lexicon(path):
    lex = set()
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            form = line.split("\t", 1)[0].lstrip("-")
            if form:
                lex.add(fold(form))
    if len(lex) < 100000:
        raise SystemExit(f"lexicon {path}: only {len(lex)} forms; wrong file?")
    return lex


def in_lex(w, lex):
    if w in lex:
        return True
    for enc in ("que", "ne", "ue"):
        if w.endswith(enc) and len(w) > len(enc) + 1 and w[: -len(enc)] in lex:
            return True
    return False


# ---------- VN side ----------

NOTE = "\u2020"   # where VN had an inline note: the print's superscript anchor


def strip_notes(t: str, mark: str = "") -> str:
    out, i = [], 0
    while True:
        j = t.find("^[", i)
        if j < 0:
            out.append(t[i:]); break
        out.append(t[i:j] + mark); depth, k = 0, j + 1
        while k < len(t):
            if t[k] == "[": depth += 1
            elif t[k] == "]":
                depth -= 1
                if depth == 0: break
            k += 1
        i = k + 1
    return "".join(out)


def vn_tokens(vn_dir: Path, tome: str):
    toks = []  # (folded, raw, part, section_id)
    for part in PARTS[tome]:
        d = json.loads((vn_dir / f"cursus-philosophicus-thomisticus-{part}.la-en.json").read_text())

        def walk(xs):
            for x in xs:
                t = (x.get("texts") or {}).get("la")
                if t:
                    t = re.sub(r"^#+ ", "", strip_notes(t, NOTE), flags=re.M)   # headings are printed: keep their words
                    for raw in t.split():
                        f = fold(raw)
                        if f:
                            toks.append((f, raw, part, x["id"], []))
                        elif toks:          # numbers, lone marks: shown after the word before
                            toks[-1][4].append(raw)
                walk(x.get("children") or [])
        walk(d["sections"])
    if not toks:
        raise SystemExit(f"{tome}: no VN Latin found")
    return toks


# ---------- OCR side ----------

WORD_RE = re.compile(r"<span class='ocrx_word'[^>]*title='bbox (\d+) (\d+) (\d+) (\d+)[^']*'[^>]*>(.*?)</span>", re.S)


def parse_hocr(path: Path):
    s = path.read_text(encoding="utf-8")
    lines = []
    for m in re.finditer(r"<span class='(?:ocr_line|ocr_header|ocr_caption|ocr_textfloat)'[^>]*title=\"([^\"]*)\"[^>]*>(.*?)(?=<span class='(?:ocr_line|ocr_header|ocr_caption|ocr_textfloat)'|</p>)", s, re.S):
        title, body = m.group(1), m.group(2)
        bb = re.search(r"bbox (\d+) (\d+) (\d+) (\d+)", title)
        xs = re.search(r"x_size ([\d.]+)", title)
        words = [(html.unescape(re.sub(r"<[^>]+>", "", w.group(5))), tuple(map(int, w.group(1, 2, 3, 4))))
                 for w in WORD_RE.finditer(body)]
        words = [(t, b) for t, b in words if t.strip()]
        if bb and words:
            lines.append({"bbox": tuple(map(int, bb.groups())), "x_size": float(xs.group(1)) if xs else 0.0,
                          "words": words})
    return lines


def is_head(ln):
    text = " ".join(w for w, _ in ln["words"])
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(c.isupper() for c in letters) / len(letters) >= 0.6


def is_note(ln):
    return bool(re.match(r"^[\dIl]{1,2}\)", ln["words"][0][0]))


def list_item(ln, above):
    """A line opening "N)" whose number follows the last "M)" in the lines above: an item of a
    list in the body, not a footnote (footnotes start each page at 1).  Over the three tomes
    this spares t1 pdf p. 681 L ("4) Con-" / "5) Omnia") and R ("2) Habere" / "3) Habere") only."""
    num = lambda m: int(m.replace("I", "1").replace("l", "1"))   # OCR reads 1 as I or l (is_note)
    n = re.match(r"^([\dIl]{1,2})\)", ln["words"][0][0])
    prev = re.findall(r"(?<![\w(])([\dIl]{1,2})\)", " ".join(w for l in above for w, _ in l["words"]))
    return bool(n and prev and num(prev[-1]) == num(n.group(1)) - 1)


NUMISH = re.compile(r"^(?=.*\d)[\dIil|/?s.,]{1,4}$")


def strip_gutter_numbers(words, side):
    """Printed line numbers (5, 10, ...) sit in the gutter: last word of a left-column
    line, first word of a right-column line, sometimes fused to the word."""
    words = list(words)
    if side == "L" and words and NUMISH.match(words[-1][0]) and len(words) > 1:
        words.pop()
    if side == "L" and words:
        w, b = words[-1]
        words[-1] = (re.sub(r"(?<=[A-Za-zæœ])([-/])?\d{1,2}$", lambda m: "-" if m.group(1) else "", w), b)
    if side == "R" and words and NUMISH.match(words[0][0]) and len(words) > 1:
        words.pop(0)
    if side == "R" and words:
        w, b = words[0]
        words[0] = (re.sub(r"^[\dIil]?\d[.,]?(?=[A-Za-zæœ])", "", w), b)
    return words


def kraken_words(text, bbox):
    """A kraken line read as (word, box) pairs: the line's box shared out by letter count."""
    ws = text.split()
    if not ws:
        return []
    x0, y0, x1, y1 = bbox
    n = sum(len(w) for w in ws) + len(ws) - 1
    out, pos = [], 0
    for w in ws:
        a = x0 + (x1 - x0) * pos // max(n, 1); pos += len(w)
        out.append((w, [a, y0, x0 + (x1 - x0) * pos // max(n, 1), y1])); pos += 1
    return out


def with_extra(body_ids, extra):
    """Reading order of a column: Tesseract's body lines (their ids, in Tesseract's
    order, which never changes) with the unread lines put in after the line above them
    ("<id>+uN") or before the line below ("<id>+tN").  Returns [(id, extra record or None,
    line number)]: a body line keeps its index; unread lines take tenths between their
    neighbours (9.1, 9.2 after line 9; 3.8, 3.9 before line 4), so no two share a number;
    a gap of ten or more (index pages: t3 pdf p. 475 L has 11) takes hundredths."""
    after = collections.defaultdict(list); before = collections.defaultdict(list)
    for r in sorted(extra, key=lambda r: r["box"][1]):
        a, mark = r["id"].rsplit("+", 1)
        (after if mark[0] == "u" else before)[a].append(r)
    out = []
    for li, lk in enumerate(body_ids):
        b = before.pop(lk, []); a = after.pop(lk, [])
        if len(a) > 99 or len(b) > 99:
            raise SystemExit(f"{lk}: more than 99 unread lines in one gap")
        sb, sa = (10 if len(b) <= 9 else 100), (10 if len(a) <= 9 else 100)
        out += [(r["id"], r, round(li - (len(b) - n) / sb, 2)) for n, r in enumerate(b)]
        out.append((lk, None, li))
        out += [(r["id"], r, round(li + (n + 1) / sa, 2)) for n, r in enumerate(a)]
    if after or before:
        raise SystemExit(f"unread lines whose neighbour is not a body line: {sorted(after) + sorted(before)}")
    return out


def page_heads(cols, h, w):
    """A page's leading capital lines in the top fifth (is_head), split into the running head
    and the headings printed below it.  The running head is what starts within one line
    height (the page's median) of the page's top line, both columns taken together.
    Measured 12-11 over the three tomes' 5,200 such lines (Tesseract's boxes): running heads
    start at most 0.67 line heights below the page's top line, headings 1.75 or more (one
    title page, t3 pdf p. 2, at 1.0).
    A page with no running head (an opening or title page: t1 pdf pp. 6, 16, 247, 290) keeps
    its top line too: the top line (any line starting within one line height of the top) holds
    no page number (a word of digits) and its capitals are large: the median height of its
    capital words (Tesseract's boxes; no J or Q) 19 per mille of the page's width or more.
    Measured 12-11 over the three tomes' 2,385 pages with leading capitals at the top: of the
    168 with no page number read, running heads (page number lost or misread: t3 pdf p. 473,
    t2 pdf p. 691, the front matter's roman numbers) measure 17.7 per mille at most, opening
    pages 20.9 or more (45 pages, each checked on the page image).  Missed, so losing the top
    line as before: t1 pdf p. 17, whose title Tesseract cut with a "7".  Returns
    ({side: [(k, line)]} the headings, k counting the leading capital lines as read_kraken.py's
    -hNN does; {side: body lines}; the number of running-head lines; the line height)."""
    every = [ln for side in cols for ln in cols[side]]
    if not every:
        return {s: [] for s in cols}, {s: list(cols[s]) for s in cols}, 0, 0
    top = min(ln["bbox"][1] for ln in every)
    hs = sorted(ln["bbox"][3] - ln["bbox"][1] for ln in every)
    lh = hs[len(hs) // 2]
    words = [wd for ln in every if ln["bbox"][1] < top + lh for wd in ln["words"]]
    caps = sorted(b[3] - b[1] for t, b in words if re.fullmatch(r"[A-IK-PR-Z]+\.?", t))
    opening = (caps and caps[(len(caps) - 1) // 2] + caps[len(caps) // 2] >= 2 * 0.019 * w
               and not any(re.fullmatch(r"\W*\d+\W*", t) for t, _ in words))
    heads, bodies, running = {}, {}, 0
    for side, lines in cols.items():
        body, k, heads[side] = list(lines), 0, []
        while body and is_head(body[0]) and body[0]["bbox"][1] < 0.2 * h:
            ln = body.pop(0)
            if opening or ln["bbox"][1] >= top + lh:
                heads[side].append((k, ln))
            else:
                running += 1
            k += 1
        bodies[side] = body
    return heads, bodies, running, lh


def heading_lines(heads, extra, gx, lh, kraken, pfx):
    """The headings as records for with_extra, in the page's frame: {side: [{k, box, words,
    kind}]}.  Words are kraken's (its -hNN read) where given, else Tesseract's.  A heading
    printed across both columns, which Tesseract cut at the gutter ("APP" | "ENDIX"), is one
    line in L: an L and an R heading on one row less than three line heights (the page's
    median, lh) apart (measured
    12-11: cut titles 0 to 2.4, two column headings on one row 5.7 or more).  Where the pieces
    touch (a letter cut in two) they join as one word, and kraken's padded boxes read the cut
    letter twice ("PA" | "ARTEM"): one goes (see the join).  A gutter line number is not part
    of the seam.  A heading the unread-line finder already holds
    (an extra line over it) stays the finder's line."""
    def rec(side, k, ln):
        off = gx if side == "R" else 0
        box = [ln["bbox"][0] + off, ln["bbox"][1], ln["bbox"][2] + off, ln["bbox"][3]]
        kid = f"{pfx}-{side}-h{k:02d}"
        if kraken is not None and kid in kraken:
            return {"k": k, "box": box, "kind": "heading", "kraken": True, "words": kraken_words(kraken[kid], box)}
        return {"k": k, "box": box, "kind": "heading", "kraken": False,
                "words": [(w, [b[0] + off, b[1], b[2] + off, b[3]]) for w, b in ln["words"]]}

    def over(a, b):
        return min(a[3], b[3]) - max(a[1], b[1]) > 0.5 * min(a[3] - a[1], b[3] - b[1])

    def seam(a, b):
        """Tesseract's last L word and first R word, a printed line number in the gutter left
        out, and the gap between them (kraken's word boxes are shared out by letter count)."""
        ta = strip_gutter_numbers(next(ln for k, ln in heads["L"] if k == a["k"])["words"], "L")[-1]
        tb = strip_gutter_numbers(next(ln for k, ln in heads["R"] if k == b["k"])["words"], "R")[0]
        return ta[0], tb[0], tb[1][0] + gx - ta[1][2]

    out = {s: [rec(s, k, ln) for k, ln in heads[s]] for s in heads}
    for s in out:
        out[s] = [r for r in out[s] if not any(over(r["box"], x["box"]) for x in extra.get(s, []))]
    for a in out.get("L", []):
        for b in list(out.get("R", [])):
            if not (a["words"] and b["words"] and over(a["box"], b["box"])):
                continue
            ta, tb, gap = seam(a, b)
            if gap >= 3 * lh:
                continue
            # an L heading on this row nearer the gutter is the one cut there
            if any(c is not a and c["words"] and over(c["box"], b["box"]) and seam(c, b)[2] < gap for c in out["L"]):
                continue
            wa, wb = strip_gutter_numbers(a["words"], "L"), strip_gutter_numbers(b["words"], "R")
            if gap <= 0.25 * lh:
                x, y = wa[-1][0], wb[0][0]
                # one of a letter both halves read goes, where it is really doubled: the gutter
                # cut ink (the halves' Tesseract boxes touch: t2 pdf p. 308 "PHYSI" | "ICORUM", both
                # readers read the cut I twice) or kraken, whose boxes run 10 px past the gutter,
                # read more letters at the seam than Tesseract (t1 pdf p. 247 "PA" for "P,")
                more = len(fold(x)) > len(fold(ta)) or len(fold(y)) > len(fold(tb))
                if (gap <= 0 or more) and x[-1:].isalpha() and x[-1:].lower() == y[:1].lower():
                    y = y[1:]
                wa[-1] = (x + y, [wa[-1][1][0], wa[-1][1][1], wb[0][1][2], wb[0][1][3]]); wb = wb[1:]
            a["words"] = wa + wb
            a["box"] = [min(a["box"][0], b["box"][0]), min(a["box"][1], b["box"][1]),
                        max(a["box"][2], b["box"][2]), max(a["box"][3], b["box"][3])]
            out["R"].remove(b)
            break
    return out


def ocr_tokens(ocr_dir: Path, tome: str, kraken: dict = None, extra: dict = None):
    d = ocr_dir / tome
    splits = json.loads((d / "split.json").read_text())
    if not splits:
        raise SystemExit(f"{tome}: split.json is empty")
    toks, pages, lines_out = [], {}, {}
    for rec in splits:
        if rec.get("noimage"):
            continue
        p, h, gx = rec["page"], rec["h"], rec["gutter"]
        page_info = {"page": p, "lines": 0, "note_lines": 0, "head_lines": 0, "heading_lines": 0}
        cols = {side: parse_hocr(d / f"p{p:04d}-{side}.hocr") for side in ("L", "R")}
        heads, bodies, page_info["head_lines"], lh = page_heads(cols, h, rec["w"])
        heads = heading_lines(heads, {s: (extra or {}).get((p, s), []) for s in cols}, gx, lh, kraken,
                              f"{tome}-p{p:04d}")
        for side in ("L", "R"):
            body = bodies[side]
            sizes = sorted(ln["x_size"] for ln in body if ln["x_size"])
            med = sizes[len(sizes) // 2] if sizes else 0
            # footnotes: a block at the foot of the column, in smaller type or numbered "1)"
            while body and ((med and body[-1]["x_size"] < 0.85 * med) or is_note(body[-1])):
                body.pop(); page_info["note_lines"] += 1
            # a numbered note whose continuation lines escaped the test above; not an item of a
            # list the body is counting ("N)" after "N-1)" in the three lines above: t1 pdf p. 681)
            for k, ln in enumerate(body):
                if k > len(body) * 0.6 and is_note(ln):
                    if not list_item(ln, body[max(0, k - 3):k]):
                        page_info["note_lines"] += len(body) - k; body = body[:k]
                    break   # after a list item, stop: Tesseract reads its later "7)" as "1)" (t1 pdf p. 681 R 28)
            off = gx if side == "R" else 0
            ids = [f"{tome}-p{p:04d}-{side}-{li:02d}" for li in range(len(body))]
            # a column with headings but no body line: they hang off the id its line 00 would have
            base = ids[0] if ids else f"{tome}-p{p:04d}-{side}-00"
            hs = [dict(r, id=f"{base}+h{r['k']}") for r in heads[side]]
            page_info["heading_lines"] += len(hs)
            order = with_extra(ids or [base], (extra or {}).get((p, side), []) + hs)
            if not ids:
                order = [o for o in order if o[1] is not None]
            for lk, xr, li in order:
                if xr is not None and xr.get("kind") == "heading":
                    # a heading below the running head (page_heads, heading_lines)
                    words = strip_gutter_numbers([(w, [wb[0] - off, wb[1], wb[2] - off, wb[3]]) for w, wb in xr["words"]], side)
                    lbox = list(xr["box"])
                    kind = "heading"
                elif xr is not None:
                    # a printed line Tesseract never read (find_unread.py, read_unread.py): kraken's
                    # text, its box shared out by letter count, in the column's own frame
                    b = xr["box"]
                    words = strip_gutter_numbers([(w, [wb[0] - off, wb[1], wb[2] - off, wb[3]])
                                                  for w, wb in kraken_words(xr["text"], b)], side)
                    lbox = list(b)
                    kind = "unread"
                else:
                    ln = body[li]
                    page_info["lines"] += 1
                    src = kraken_words(kraken[lk], ln["bbox"]) if kraken is not None and lk in kraken else ln["words"]
                    words = strip_gutter_numbers(src, side)
                    lbox = [ln["bbox"][0] + off, ln["bbox"][1], ln["bbox"][2] + off, ln["bbox"][3]]
                    kind = None
                lines_out[lk] = {"id": lk, "tome": tome, "page": p, "col": side, "line": li, "lbox": lbox,
                                 "ocr": [[raw, [wb[0] + off, wb[1], wb[2] + off, wb[3]]] for raw, wb in words],
                                 "vn": []}
                if kind:
                    lines_out[lk]["kind"] = kind
                for wi, (raw, wb) in enumerate(words):
                    toks.append({"raw": raw, "page": p, "col": side, "line": li, "lk": lk, "lbox": lbox,
                                 "wbox": [wb[0] + off, wb[1], wb[2] + off, wb[3]],
                                 "eol": wi == len(words) - 1})
        pages[p] = page_info
    # join words hyphenated at line ends; a body line's word never goes on in a heading (t3 pdf
    # p. 117: L's last line "ge-", R's first "QUÆSTIO IV.")
    def heading(t):
        return lines_out[t["lk"]].get("kind") == "heading"

    out, i = [], 0
    while i < len(toks):
        t = toks[i]
        if t["eol"] and re.search(r"[A-Za-zæœ][-¬]$", t["raw"]) and i + 1 < len(toks) \
                and (heading(t) or not heading(toks[i + 1])):
            nxt = toks[i + 1]
            t = dict(t, raw=t["raw"][:-1] + nxt["raw"], joined=True, first=t["raw"],
                     second={"lk": nxt["lk"], "wbox": nxt["wbox"]})
            i += 1
        f = fold(t["raw"])
        if f:
            t["f"] = f
            out.append(t)
        i += 1
    return out, pages, lines_out


def split_at_letters(raw, k):
    """raw cut after its k-th letter (as fold counts letters)."""
    n = 0
    for pos, c in enumerate(raw):
        if n >= k:
            if raw[pos - 1:pos + 1].lower() == "ae":   # Tesseract read æ- as a-: the print never splits æ
                pos += 1
            return raw[:pos], raw[pos:]
        n += len(fold(c))
    return raw, ""


def cut_letters(vn_fold, ocr_fold, k):
    """Where Tesseract's k-th letter falls in VN's word. Tesseract reads æ as one
    letter (z, c, g) where VN's fold has two, so counting letters alone cuts
    "repræse-" for the print's "repræsen-"."""
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ocr_fold, vn_fold, autojunk=False).get_opcodes():
        if tag == "insert" and i1 == k:     # letters Tesseract lacks at the break: they open the next line
            return j1
        if i1 <= k < i2 or (k == i2 and tag == "replace"):
            return j1 + (k - i1) if tag == "equal" else (j2 if k == i2 else j1 + min(k - i1, j2 - j1))
    return k


def clip(t, n=400):
    return t if len(t) <= n else t[:n] + " …"


MAX_LOOSE = 6   # VN words Tesseract lacks, at most, put on the line before


def place_vn(vn, ocr, ops, lines_out):
    """Give each printed line the VN words that stand on it, each with the box of
    the Tesseract word it lines up with (None when it has no partner)."""
    def put(t, raw, box, tail=()):
        lines_out[t]["vn"].append([raw, box])
        lines_out[t]["vn"].extend([x, None] for x in tail)

    for tag, i1, i2, j1, j2 in ops:
        if tag == "insert":
            continue
        if tag == "delete":                      # VN words Tesseract lacks: end of the line before
            if j1 == 0 or j1 >= len(ocr) or i2 - i1 > MAX_LOOSE:
                continue                         # a long run is a flag of its own, on no line
            for k in range(i1, i2):
                put(ocr[j1 - 1]["lk"], vn[k][1], None, vn[k][4])
            continue
        if tag == "replace" and i2 - i1 == 1 and j2 - j1 == 2 and ocr[j1]["lk"] != ocr[j1 + 1]["lk"]:
            # a word broken at a line's end whose hyphen Tesseract missed ("partici" / "pati;")
            f1, f2 = ocr[j1]["f"], ocr[j1 + 1]["f"]
            k = len(f1) - 1 if vn[i1][0] == f1[:-1] + f2 else len(f1)   # "des" for "de-"
            a, b = split_at_letters(vn[i1][1], k)
            if a and b:
                put(ocr[j1]["lk"], a + "-", ocr[j1]["wbox"])
                nxt = lines_out[ocr[j1 + 1]["lk"]]["vn"]
                nxt[0:0] = [[b, ocr[j1 + 1]["wbox"]]] + [[x, None] for x in vn[i1][4]]
                continue
        same_len = (i2 - i1) == (j2 - j1)
        if (i2 - i1) > 2 * (j2 - j1) + MAX_LOOSE:   # VN runs far past what Tesseract has: place none
            continue
        for n, k in enumerate(range(i1, i2)):
            j = j1 + (n if same_len else n * (j2 - j1) // (i2 - i1))
            t, raw = ocr[j], vn[k][1]
            box = t["wbox"] if same_len else None
            if t.get("joined") and same_len:
                a, b = split_at_letters(raw, cut_letters(vn[k][0], t["f"], len(fold(t["first"][:-1]))))
                if a and b:
                    put(t["lk"], a + "-", t["wbox"])
                    nxt = lines_out[t["second"]["lk"]]["vn"]
                    nxt[0:0] = [[b, t["second"]["wbox"]]] + [[x, None] for x in vn[k][4]]
                    continue
            put(t["lk"], raw, box, vn[k][4])


# ---------- alignment ----------

def anchors(a, b, n=4):
    """Pairs (i, j) of n-grams unique in both a and b, kept in increasing order of both (LIS)."""
    def grams(xs):
        c, pos = collections.Counter(), {}
        for i in range(len(xs) - n + 1):
            g = tuple(xs[i:i + n]); c[g] += 1; pos[g] = i
        return {g: pos[g] for g, k in c.items() if k == 1}
    ga, gb = grams(a), grams(b)
    pairs = sorted((ga[g], gb[g]) for g in ga.keys() & gb.keys())
    # longest increasing subsequence on j
    import bisect
    tails, idx, prev = [], [], [None] * len(pairs)
    for k, (_, j) in enumerate(pairs):
        pos = bisect.bisect_left(tails, j)
        if pos == len(tails): tails.append(j); idx.append(k)
        else: tails[pos] = j; idx[pos] = k
        prev[k] = idx[pos - 1] if pos else None
    seq, k = [], idx[-1] if idx else None
    while k is not None:
        seq.append(pairs[k]); k = prev[k]
    return seq[::-1]


def opcodes(a, b, n=4):
    """difflib opcodes over the whole of a and b, computed between unique anchors."""
    ops, ai, bj = [], 0, 0
    for (i, j) in anchors(a, b, n) + [(len(a), len(b))]:
        if i < ai or j < bj:
            continue
        sm = difflib.SequenceMatcher(None, a[ai:i], b[bj:j], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            ops.append((tag, ai + i1, ai + i2, bj + j1, bj + j2))
        ai, bj = i, j
    return ops


# Tesseract's usual slips on this print, as (VN fold, OCR fold) pieces
SLIPS = {("e", "c"), ("c", "e"), ("t", "f"), ("f", "t"), ("t", "l"), ("ae", "z"), ("ae", "c"),
         ("ae", "s"), ("ae", "g"), ("ae", "e"), ("ae", "a"), ("ae", ""), ("ae", "se"), ("ae", "ze"), ("ae", "zc"),
         ("ae", "sc"), ("m", "rn"), ("rn", "m"), ("l", ""), ("", "l"), ("i", "l"), ("l", "i"), ("u", "ii"),
         ("n", "u"), ("u", "n"), ("h", "b"), ("b", "h"), ("", "s"), ("s", ""), ("t", ""), ("ci", "a"),
         ("a", "z"), ("a", ""), ("o", "e"), ("e", "o"), ("a", "e"), ("ni", "m"), ("m", "ni"), ("in", "m"), ("", "i"), ("i", "")}


def slip(vn_word, ocr_word):
    """True when the OCR word differs from VN's only by Tesseract's usual slips."""
    if vn_word == ocr_word:
        return True
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, vn_word, ocr_word, autojunk=False).get_opcodes():
        if tag != "equal" and (vn_word[i1:i2], ocr_word[j1:j2]) not in SLIPS:
            return False
    return True


def classify(vn_words, ocr_words, lex):
    if not ocr_words:
        return "vn-only"
    if not vn_words:
        return "ocr-only"
    vl = all(in_lex(w, lex) for w in vn_words)
    ol = all(in_lex(w, lex) for w in ocr_words)
    if vl and ol: return "both-words"
    if vl and not ol: return "ocr-nonword"
    if ol and not vl: return "vn-nonword"
    return "neither"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vn_dir"); ap.add_argument("ocr_dir"); ap.add_argument("out_dir")
    ap.add_argument("--tomes", default="t1,t2,t3"); ap.add_argument("--lexicon", default=LEXICON)
    ap.add_argument("--kraken", help="dir of read_kraken.py output: its line text replaces Tesseract's words on body lines")
    ap.add_argument("--extra", help="read_unread.py output: printed lines Tesseract never read, put in the reading order")
    a = ap.parse_args()
    lex = load_lexicon(a.lexicon)
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    flags_f = open(out / "flags.jsonl", "w")
    (out / "lines.jsonl").write_text("")
    page_stats = {}
    for tome in a.tomes.split(","):
        vn = vn_tokens(Path(a.vn_dir), tome)
        kr = None
        if a.kraken:
            kr = {r["id"]: r["text"] for r in map(json.loads, open(Path(a.kraken) / f"{tome}.jsonl", encoding="utf-8")) if r["kind"] in ("body", "head")}
        ex = collections.defaultdict(list)
        if a.extra:
            for r in map(json.loads, open(a.extra, encoding="utf-8")):
                if r["tome"] == tome and r["text"].strip() and not r.get("note") and not r.get("low"):
                    ex[(r["page"], r["col"])].append(r)
        ocr, pages, lines_out = ocr_tokens(Path(a.ocr_dir), tome, kr, ex)
        va, ob = [t[0] for t in vn], [t["f"] for t in ocr]
        ops = opcodes(va, ob)
        matched_ocr = sum(j2 - j1 for tag, i1, i2, j1, j2 in ops if tag == "equal")
        stats = collections.defaultdict(lambda: collections.Counter())
        shown_by_line = collections.Counter()
        for t in ocr:
            stats[t["page"]]["ocr_words"] += 1
        for tag, i1, i2, j1, j2 in ops:
            if tag == "equal":
                for k, t in zip(range(i1, i2), ocr[j1:j2]):
                    stats[t["page"]]["agree"] += 1
                    stats[t["page"]]["part:" + vn[k][2]] += 1
                continue
            vw, ow = va[i1:i2], ob[j1:j2]
            # VN text outside the scanned pages (j at either end) is not a disagreement
            if not ow and (j1 == 0 or j1 == len(ob)):
                continue
            anchor = ocr[j1] if j1 < len(ocr) else ocr[j1 - 1]
            if not ow and j1 > 0:
                anchor = ocr[j1 - 1]
            cls = classify(vw, ow, lex)
            is_slip = bool(vw) and bool(ow) and slip("".join(vw), "".join(ow))
            show = cls == "both-words" or not is_slip  # what goes to John's tap page
            if show:
                shown_by_line[anchor["lk"]] += 1
            stats[anchor["page"]][cls] += 1
            flags_f.write(json.dumps({
                "tome": tome, "page": anchor["page"], "col": anchor["col"], "lbox": anchor["lbox"],
                "class": cls, "ocr_slip": is_slip, "show": show, "n_vn": len(vw), "n_ocr": len(ow),
                "vn": clip(" ".join(vn[k][1] for k in range(i1, min(i2, i1 + 80)))),
                "ocr": clip(" ".join(ocr[k]["raw"] for k in range(j1, min(j2, j1 + 80)))),
                "vn_ctx": clip(" ".join(vn[k][1] for k in range(max(0, i1 - 6), min(len(vn), i1 + 6, i2 + 6)))),
                "vn_section": vn[min(i1, len(vn) - 1)][3], "vn_part": vn[min(i1, len(vn) - 1)][2],
            }, ensure_ascii=False) + "\n")
        place_vn(vn, ocr, ops, lines_out)
        flagged = shown_by_line
        with open(out / "lines.jsonl", "a") as lf:
            for lk, rec in lines_out.items():
                lf.write(json.dumps({**rec, "n_diff": flagged.get(lk, 0)}, ensure_ascii=False) + "\n")
        for p, info in pages.items():
            page_stats[f"{tome}:{p}"] = {**info, **stats.get(p, {})}
        print(f"{tome}: VN {len(va)} words, OCR {len(ob)} words, agree {matched_ocr} "
              f"({matched_ocr / max(1, len(ob)):.1%} of OCR)", flush=True)
    (out / "pages.json").write_text(json.dumps(page_stats, indent=0))


def selftest():
    import tempfile

    def hocr(lines):     # [(bbox, [(word, bbox)])] in the column's frame
        out = ["<div class='ocr_page'><p class='ocr_par'>"]
        for (x0, y0, x1, y1), ws in lines:
            out.append(f"<span class='ocr_line' id='l' title=\"bbox {x0} {y0} {x1} {y1}; x_size 30\">")
            out += [f"<span class='ocrx_word' id='w' title='bbox {a} {b} {c} {d}; x_wconf 90'>{w}</span>"
                    for w, (a, b, c, d) in ws]
        return "".join(out) + "</p></div>"

    def ln(y, *ws):       # a line of words, each (text, x0, x1), 30 px high from y
        return [min(a for _, a, _ in ws), y, max(b for _, _, b in ws), y + 30], [(w, (a, y, b, y + 30)) for w, a, b in ws]

    body = lambda y0, n, x0, x1: [ln(y0 + 40 * i, (f"verbum{i}", x0, x1 - 100), ("et", x1 - 80, x1)) for i in range(n)]
    # every page: h 1200, gutter 500, a running head across both columns at the top (40)
    RL, RR = ln(40, ("12", 60, 90), ("LOG.", 200, 260), ("I.", 270, 290)), ln(42, ("DE", 20, 60), ("GENERE", 80, 200), ("13", 400, 440))

    def run(L, R, kraken=None, extra=None, head=True):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "t9"; d.mkdir()
            (d / "split.json").write_text(json.dumps([{"page": 1, "h": 1200, "w": 1000, "gutter": 500}]))
            RH = ([RL], [RR]) if head else ([], [])
            (d / "p0001-L.hocr").write_text(hocr(RH[0] + L)); (d / "p0001-R.hocr").write_text(hocr(RH[1] + R))
            toks, pages, lines = ocr_tokens(Path(td), "t9", kraken, extra)
        txt = {k: " ".join(w for w, _ in v["ocr"]) for k, v in lines.items()}
        heads = {k: txt[k] for k, v in lines.items() if v.get("kind") == "heading"}
        return toks, pages[1], lines, txt, heads

    P = "t9-p0001-"
    fails = []

    def case(f):
        try:
            f()
        except AssertionError as e:
            fails.append(f"{f.__name__}: {e}")
        return f

    @case
    def title():
        # a title printed across the gutter and cut there (L ends at the gutter, R starts at it;
        # kraken's padded boxes read the cut letter twice: "PA" | "ARTEM"); a heading centred in
        # each column on one row (not one line: far apart); in R a second heading the unread-line
        # finder already holds as +t1; then the bodies
        L = [ln(120, ("AD", 150, 190), ("SECUNDAM", 210, 420), ("P,", 460, 500)),
             ln(180, ("DE", 150, 190), ("FINE", 210, 300))] + body(260, 5, 20, 480)
        R = [ln(120, ("iRTEM", 0, 120), ("SUMMULARUM", 140, 400)),
             ln(180, ("QUID", 200, 260), ("SIT", 280, 330)),
             ln(220, ("ADHUC", 30, 150), ("TAMEN", 170, 300), ("quo", 320, 380))] + body(260, 5, 30, 480)
        extra = {(1, "R"): [{"id": P + "R-00+t1", "box": [530, 218, 880, 252], "text": "ADHUC TAMEN quo"}]}
        kr = {P + "L-h01": "AD SECUNDAM PA", P + "R-h01": "ARTEM SUMMULARUM"}
        for kraken, ttl in ((None, "AD SECUNDAM P,iRTEM SUMMULARUM"), (kr, "AD SECUNDAM PARTEM SUMMULARUM")):
            toks, page, lines, txt, heads = run(L, R, kraken, extra)
            # the body lines as they were before headings were kept: same text, box, line, no kind (finding 8)
            for c, x0, off in (("L", 20, 0), ("R", 30, 500)):
                for i in range(5):
                    r = lines[f"{P}{c}-{i:02d}"]
                    got = (txt[r["id"]], r["lbox"], r["line"], r.get("kind"))
                    assert got == (f"verbum{i} et", [x0 + off, 260 + 40 * i, 480 + off, 290 + 40 * i], i, None), got
            # the running head is dropped; the cut title is one line, in L; each column heading
            # its own; the R heading the finder already holds stays the finder's line
            assert {k: (lines[k]["line"], t) for k, t in heads.items()} == {
                P + "L-00+h1": (-0.2, ttl), P + "L-00+h2": (-0.1, "DE FINE"), P + "R-00+h2": (-0.2, "QUID SIT")}, heads
            assert lines[P + "R-00+t1"]["kind"] == "unread" and lines[P + "R-00+t1"]["line"] == -0.1
            assert lines[P + "L-00+h1"]["lbox"] == [150, 120, 900, 150], lines[P + "L-00+h1"]["lbox"]
            # reading order: each column's lines top to bottom, L before R (finding 8)
            seen = list(dict.fromkeys(t["lk"] for t in toks))
            assert seen == [P + "L-00+h1", P + "L-00+h2"] + [f"{P}L-{i:02d}" for i in range(5)] + \
                [P + "R-00+h2", P + "R-00+t1"] + [f"{P}R-{i:02d}" for i in range(5)], seen
            assert page["head_lines"] == 2 and page["heading_lines"] == 3, page

    @case
    def f1_heading_on_column_with_no_body_line():
        # L: a heading and then only a footnote; the heading takes the id line 00 would have
        L = [ln(120, ("QUAESTIO", 150, 330), ("PRIMA", 350, 450)), ln(800, ("1)", 20, 50), ("nota", 60, 140))]
        toks, page, lines, txt, heads = run(L, body(160, 5, 30, 480))
        assert heads == {P + "L-00+h1": "QUAESTIO PRIMA"} and lines[P + "L-00+h1"]["line"] == -0.1, heads
        assert P + "L-00" not in lines and page["heading_lines"] == 1, (sorted(lines), page)

    @case
    def f2_gutter_number_between_two_headings():
        # the line number "10" sits in the gutter after L's heading: the seam is measured from the
        # text (6.5 line heights apart: two headings), and the number goes
        L = [ln(120, ("DE", 100, 160), ("ANIMA", 180, 320), ("10", 460, 495))] + body(200, 5, 20, 480)
        R = [ln(120, ("QUAESTIO", 80, 250))] + body(200, 5, 30, 480)
        heads = run(L, R)[4]
        assert heads == {P + "L-00+h1": "DE ANIMA", P + "R-00+h1": "QUAESTIO"}, heads

    @case
    def f3_seam_letter_kept_when_not_doubled():
        # halves 5 px apart (touching: one word), both kraken; the A ending L and the A starting R
        # are two letters: kraken read no more than Tesseract, and the gutter cut no ink
        L = [ln(120, ("THEO", 200, 300), ("LOGIA", 320, 495))] + body(200, 5, 20, 480)
        R = [ln(120, ("ARISTOTELIS", 0, 200))] + body(200, 5, 30, 480)
        heads = run(L, R, {P + "L-h01": "THEO LOGIA", P + "R-h01": "ARISTOTELIS"})[4]
        assert heads == {P + "L-00+h1": "THEO LOGIAARISTOTELIS"}, heads

    @case
    def f3_doubled_letter_dropped():
        # the doubled letter is there: the gutter cut ink (gap 0: Tesseract and kraken both read
        # the cut I, t2 pdf p. 308), or kraken read a letter more than Tesseract (gap 6: "PHYSIC"
        # for "PHYSI", as t2 pdf pp. 406, 430)
        for tl, tr, kl, kr in ((("PHYSI", 400, 500), ("ICORUM", 0, 150), "PHYSI", "ICORUM"),
                               (("PHYSI", 380, 494), ("CORUM", 0, 120), "PHYSIC", "CORUM")):
            L = [ln(120, tl)] + body(200, 5, 20, 480)
            R = [ln(120, tr)] + body(200, 5, 30, 480)
            heads = run(L, R, {P + "L-h01": kl, P + "R-h01": kr})[4]
            assert heads == {P + "L-00+h1": "PHYSICORUM"}, heads

    @case
    def f4_gutter_number_at_the_seam():
        # kraken's L box takes in the line number: it is not the seam word.  PA ends 40 px before
        # the gutter (1.3 line heights): no letter is cut, so two words
        L = [ln(120, ("PA", 400, 460), ("10", 470, 500))] + body(200, 5, 20, 480)
        R = [ln(120, ("ARTEM", 0, 120), ("SUMMULARUM", 140, 400))] + body(200, 5, 30, 480)
        heads = run(L, R, {P + "L-h01": "PA 10", P + "R-h01": "ARTEM SUMMULARUM"})[4]
        assert heads == {P + "L-00+h1": "PA ARTEM SUMMULARUM"}, heads

    @case
    def f4_tesseract_only_cut_letter():
        # no kraken: Tesseract read the cut A on both sides (gap 0); one goes
        L = [ln(120, ("PA", 400, 500))] + body(200, 5, 20, 480)
        R = [ln(120, ("ARTEM", 0, 120), ("SUMMULARUM", 140, 400))] + body(200, 5, 30, 480)
        heads = run(L, R)[4]
        assert heads == {P + "L-00+h1": "PARTEM SUMMULARUM"}, heads

    @case
    def f5_finder_holds_one_half():
        # left as it is (never on the three tomes): the R half the finder holds stays its +t1 line,
        # and the L half stays a heading of its own
        L = [ln(120, ("AD", 150, 190), ("SECUNDAM", 210, 420), ("PA", 460, 500))] + body(200, 5, 20, 480)
        R = [ln(120, ("ARTEM", 0, 120), ("SUMMULARUM", 140, 400))] + body(200, 5, 30, 480)
        extra = {(1, "R"): [{"id": P + "R-00+t1", "box": [500, 120, 900, 150], "text": "ARTEM SUMMULARUM"}]}
        _, _, lines, txt, heads = run(L, R, {P + "L-h01": "AD SECUNDAM PA", P + "R-h01": "ARTEM SUMMULARUM"}, extra)
        assert heads == {P + "L-00+h1": "AD SECUNDAM PA"} and txt[P + "R-00+t1"] == "ARTEM SUMMULARUM", (heads, txt)

    @case
    def f6_nearest_l_heading_takes_the_r_half():
        # two L headings on R's row: the one at the gutter (5 px) is cut there, not the first (80 px)
        L = [ln(120, ("INTRO", 300, 420)), ln(122, ("DUCTIO", 430, 495))] + body(200, 5, 20, 480)
        R = [ln(120, ("NEM", 0, 100))] + body(200, 5, 30, 480)
        heads = run(L, R)[4]
        assert heads == {P + "L-00+h1": "INTRO", P + "L-00+h2": "DUCTIONEM"}, heads

    @case
    def f7_body_hyphen_not_into_a_heading():
        # L's last body line ends "phi-"; R opens with a heading: the heading's word is its own
        # (t3 pdf p. 117: L "ge-", R "QUÆSTIO IV.")
        L = body(160, 4, 20, 480) + [ln(320, ("verbum4", 20, 380), ("phi-", 400, 480))]
        R = [ln(120, ("LOSOPHIA", 150, 350))] + body(160, 5, 30, 480)
        toks = run(L, R)[0]
        got = [(t["raw"], t["lk"]) for t in toks if t["lk"] in (P + "L-04", P + "R-00+h1")]
        assert got == [("verbum4", P + "L-04"), ("phi-", P + "L-04"), ("LOSOPHIA", P + "R-00+h1")], got

    @case
    def f7_heading_hyphen_goes_on_in_the_body():
        # kept: a heading line that ends in a hyphen is a caps lead-in whose word goes on in line 00
        # (t1 pdf p. 97 R: "QUANTUM AD SECUNDUM. In con-" / "ditionalibus"; all 11 such on the tomes)
        L = [ln(120, ("QUANTUM", 20, 200), ("In", 220, 260), ("con-", 280, 480)),
             ln(160, ("ditionalibus", 20, 300), ("sunt", 320, 400))] + body(200, 4, 20, 480)
        toks = run(L, body(160, 5, 30, 480))[0]
        t = next(t for t in toks if t.get("joined"))
        assert (t["raw"], t["lk"], t["second"]["lk"]) == ("conditionalibus", P + "L-00+h1", P + "L-00"), t

    def big(y, x0, x1, word, hgt):   # one capital word hgt px high (the page is 1000 px wide)
        return [x0, y, x1, y + hgt], [(word, (x0, y, x1, y + hgt))]

    @case
    def f8_opening_page_keeps_its_top_line():
        # no running head: the page opens with a title in large capitals (40 px, 40 per mille of
        # the page's width), cut at the gutter, then a heading; the title is +h0, the heading keeps
        # the id and line number it had when the title was taken for a running head (t1 pdf p. 247)
        L = [big(40, 380, 500, "APP", 40), ln(120, ("AD", 150, 190), ("SECUNDAM", 210, 420))] + body(200, 5, 20, 480)
        R = [big(40, 0, 150, "ENDIX", 40)] + body(200, 5, 30, 480)
        _, page, lines, txt, heads = run(L, R, head=False)
        assert {k: (lines[k]["line"], t) for k, t in heads.items()} == {
            P + "L-00+h0": (-0.2, "APPENDIX"), P + "L-00+h1": (-0.1, "AD SECUNDAM")}, heads
        assert page["head_lines"] == 0 and page["heading_lines"] == 2, page

    @case
    def f8_running_head_without_its_number_still_goes():
        # a running head whose page number Tesseract never read (t3 pdf p. 473 "INDEX THOMISTICUS"):
        # small capitals (15 per mille of the width), so still a running head
        L = [big(40, 300, 420, "INDEX", 15), ln(120, ("DE", 150, 190), ("FINE", 210, 300))] + body(200, 5, 20, 480)
        R = [big(40, 20, 200, "THOMISTICUS", 15)] + body(200, 5, 30, 480)
        _, page, lines, txt, heads = run(L, R, head=False)
        assert heads == {P + "L-00+h1": "DE FINE"} and page["head_lines"] == 2, (heads, page)

    @case
    def f9_numbered_list_in_the_body_is_no_note():
        # low in the column a line opens "3)" after body text holding "2)": an item of the body's
        # list, so it and the lines after it stay body (t1 pdf p. 681 L "4) Con-" / "5) Omnia",
        # R "2) Habere quanti-" / "3) Habere"); a "1)" there is still a note
        L = body(160, 7, 20, 480) + [ln(440, ("vitia.", 20, 100), ("2)", 120, 150), ("Habere", 170, 300)),
                                     ln(480, ("3)", 20, 50), ("Habere", 70, 200)), ln(520, ("nulum", 20, 120)),
                                     ln(560, ("ipsum", 20, 120))]
        lines = run(L, body(160, 5, 30, 480))[2]
        got = [k for k in lines if k.startswith(P + "L-")]
        assert got == [f"{P}L-{i:02d}" for i in range(11)], got
        L[8] = ln(480, ("1)", 20, 50), ("Habere", 70, 200))
        lines = run(L, body(160, 5, 30, 480))[2]
        got = [k for k in lines if k.startswith(P + "L-")]
        assert got == [f"{P}L-{i:02d}" for i in range(8)], got
        # after a spared item the scan stops: a later item Tesseract reads as "1)" (p. 681 R 28,
        # "7) Habere possidendo") stays body. Known limit: a real note "1)" lower in the same
        # column in body-sized type would stay too (Codex 12-12, finding 1; no case in the data)
        L[8] = ln(480, ("3)", 20, 50), ("Habere", 70, 200))
        L[10] = ln(560, ("1)", 20, 50), ("Habere", 70, 200))
        L.append(ln(600, ("ipsum", 20, 120)))
        lines = run(L, body(160, 5, 30, 480))[2]
        got = [k for k in lines if k.startswith(P + "L-")]
        assert got == [f"{P}L-{i:02d}" for i in range(12)], got
        # OCR's "I)" for 1) counts as 1: "2)" after "I)" is a list item
        L = body(160, 7, 20, 480) + [ln(440, ("vitia.", 20, 100), ("I)", 120, 150), ("Habere", 170, 300)),
                                     ln(480, ("2)", 20, 50), ("Habere", 70, 200)), ln(520, ("nulum", 20, 120)),
                                     ln(560, ("ipsum", 20, 120))]
        lines = run(L, body(160, 5, 30, 480))[2]
        got = [k for k in lines if k.startswith(P + "L-")]
        assert got == [f"{P}L-{i:02d}" for i in range(11)], got

    if fails:
        raise SystemExit("selftest failed:\n  " + "\n  ".join(fails))
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        main()
