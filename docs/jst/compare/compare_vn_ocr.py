"""Collate Vetera Novis's Latin against Tesseract's read of Reiser, tome by tome.

Usage: python compare_vn_ocr.py VN_DIR OCR_DIR OUT_DIR [--tomes t1,t2,t3] [--lexicon PATH] [--kraken READ_DIR]

VN_DIR holds the *.la-en.json exports; OCR_DIR holds t1/ t2/ t3/ with pNNNN-{L,R}.hocr
and split.json from ocr_reiser.py.  Writes OUT_DIR/flags.jsonl (one disagreement a
line, with page, column and line box) and OUT_DIR/pages.json (per page: words
compared and flags by class).

Both texts are folded before comparing: lower case, accents dropped, ae for æ,
i for j, u for v, punctuation and pure numbers dropped.  Running heads (top 8% of
the page) and footnotes (type smaller than the column's body) are left out of the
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
        page_info = {"page": p, "lines": 0, "note_lines": 0, "head_lines": 0}
        for side in ("L", "R"):
            lines = parse_hocr(d / f"p{p:04d}-{side}.hocr")
            body = list(lines)
            # running head: first line(s) near the top that are mostly capitals and numerals
            while body and is_head(body[0]) and body[0]["bbox"][1] < 0.2 * h:
                body.pop(0); page_info["head_lines"] += 1
            sizes = sorted(ln["x_size"] for ln in body if ln["x_size"])
            med = sizes[len(sizes) // 2] if sizes else 0
            # footnotes: a block at the foot of the column, in smaller type or numbered "1)"
            while body and ((med and body[-1]["x_size"] < 0.85 * med) or is_note(body[-1])):
                body.pop(); page_info["note_lines"] += 1
            # a numbered note whose continuation lines escaped the test above
            for k, ln in enumerate(body):
                if k > len(body) * 0.6 and is_note(ln):
                    page_info["note_lines"] += len(body) - k; body = body[:k]; break
            off = gx if side == "R" else 0
            ids = [f"{tome}-p{p:04d}-{side}-{li:02d}" for li in range(len(body))]
            order = with_extra(ids, (extra or {}).get((p, side), []))
            for lk, xr, li in order:
                if xr is not None:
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
    # join words hyphenated at line ends
    out, i = [], 0
    while i < len(toks):
        t = toks[i]
        if t["eol"] and re.search(r"[A-Za-zæœ][-¬]$", t["raw"]) and i + 1 < len(toks):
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
            kr = {r["id"]: r["text"] for r in map(json.loads, open(Path(a.kraken) / f"{tome}.jsonl", encoding="utf-8")) if r["kind"] == "body"}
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


if __name__ == "__main__":
    main()
