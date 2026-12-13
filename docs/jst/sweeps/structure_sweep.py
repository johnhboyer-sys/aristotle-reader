"""Page structure sweep over tome 1: note marks, printed page numbers, gutter line numbers.

    python3 -I docs/jst/sweeps/structure_sweep.py            # report; writes scan/work/sweeps/structure/*
    python3 -I docs/jst/sweeps/structure_sweep.py --selftest # planted failures must be found first

Three checks, each a finder and never a fixer (John rules every hit):

 notes   Superscript note marks in the body (Opus reading; kraken's count as a second
         witness) should run 1, 2, 3 ... on a page in reading order (the numbering is per
         page, left column then right: measured, not assumed); footnotes at the foot
         ("1)", "2)" ...) should carry the same numbers; VN has one dagger for every mark.
 pages   The running head carries Reiser's page number. It should rise by one a pdf page
         inside one run (roman in the front matter, arabic after). Writes reiser-pages.json.
 gutter  Reiser prints 5, 10, 15 ... in the gutter. Where a reader kept one (fused to a
         line, or alone as a line of its own), the lines between two such numbers must
         number the difference. Headings take more than one row, so only runs of plain
         body lines count.

Outputs: notes.jsonl, pages.jsonl, gutter.jsonl, reiser-pages.json, crops/ (checked by eye).
"""
import json, re, sys, unicodedata, collections
from pathlib import Path

S = Path("sources/john-of-st-thomas-vetera-novis/scan/work")
OUT = S / "sweeps/structure"
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
SUPRE = re.compile(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]+")
FNRE = re.compile(r"\s*(\d{1,2})\)")
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


def roman(s):
    t, prev = 0, 0
    for ch in reversed(s):
        v = ROMAN[ch]
        t += -v if v < prev else v
        prev = max(prev, v)
    return t


def to_roman(n):
    out = ""
    for v, s in ((100, "c"), (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out += s; n -= v
    return out


def fold(w):
    w = unicodedata.normalize("NFD", w.lower().replace("æ", "ae").replace("œ", "oe"))
    w = "".join(c for c in w if c.isalpha())
    return w.replace("j", "i").replace("v", "u")


def near(a, b):
    """Same word allowing reader slips: equal, one a prefix of the other, or one edit apart."""
    a, b = fold(a), fold(b)
    if a == b or not a or not b:
        return a == b
    if a.startswith(b) or b.startswith(a):
        return min(len(a), len(b)) >= 3
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    s, l = sorted((a, b), key=len)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))


def anchor_before(text, pos):
    """The word just before a mark at `pos`: last run of letters, punctuation skipped."""
    m = re.search(r"([^\W\d_]+)[^\w]*$", text[:pos])
    return m.group(1) if m else ""


# ---------------------------------------------------------------- check 1: notes

def page_notes(lines, footnotes):
    """lines: [(id, ours, kraken, opus)] in reading order; footnotes: [numbers] from the foot.
    Returns flags (kind, detail) for one page and counts examined."""
    flags = []
    marks = []   # (number, id, anchor): Opus's marks, plus kraken's on a line where Opus read none
    seen = {}    # id -> number of marks the print is taken to have on that line
    seen_opus = {}
    for lid, ours, kr, op in lines:
        found = []
        for m in SUPRE.finditer(op or ""):
            found.append((int(m.group().translate(SUP)), anchor_before(op, m.start())))
        kfound = [(int(m.group().translate(SUP)), anchor_before(kr or "", m.start())) for m in SUPRE.finditer(kr or "")]
        if found:
            seen_opus[lid] = len(found)
        if len(kfound) > len(found):        # kraken saw a mark Opus missed: it counts, its number is unknown
            found += [(None, kfound[-1][1])] * (len(kfound) - len(found))
        for n, anc in found:
            marks.append((n, lid, anc))
        if found:
            seen[lid] = len(found)
    nums = [m[0] for m in marks]
    unknown = sum(1 for n in nums if n is None)
    known = [n for n in nums if n is not None]
    gaps = (max(known) - len(known)) if known else 0    # numbers missing from 1..max
    if known != sorted(set(known)) or (known and (known[0] > 1 + unknown or gaps > unknown)) \
            or (known and max(known) > len(nums)):
        flags.append(("note_seq", {"marks": nums, "ids": [m[1] for m in marks]}))
    fn = sorted(footnotes)
    if len(set(fn)) != len(fn):
        flags.append(("footnote_repeat", {"footnotes": fn}))
    only_m = sorted(set(known) - set(fn))
    only_f = sorted(set(fn) - set(known))[unknown:]
    if only_m:
        flags.append(("mark_no_footnote", {"numbers": only_m, "marks": nums, "footnotes": fn}))
    if only_f:
        flags.append(("footnote_no_mark", {"numbers": only_f, "marks": nums, "footnotes": fn}))
    # VN's dagger against the print's mark, on lines where VN has text at all
    per_op = collections.Counter(seen)
    per_vn = collections.Counter()
    vn_dag = []  # (id, anchor)
    for lid, ours, kr, op in lines:
        if not ours:
            continue
        for m in re.finditer("†", ours):
            per_vn[lid] += 1
            vn_dag.append((lid, anchor_before(ours, m.start())))
    live = {lid for lid, ours, kr, op in lines if ours}
    n_op = sum(c for l, c in per_op.items() if l in live)
    n_vn = sum(per_vn.values())
    order = {lid: i for i, (lid, *_r) in enumerate(lines)}
    n_opus = sum(c for l, c in seen_opus.items() if l in live)
    if n_op != n_vn:
        flags.append(("dagger_count" if n_opus != n_vn else "dagger_count_kraken_only", {"print_marks": n_op, "vn_daggers": n_vn,
                                        "opus_marks": n_opus,
                                        "print_lines": sorted(l for l in per_op if l in live),
                                        "vn_lines": sorted(per_vn)}))
    else:
        more = [l for l in sorted(set(per_op) | set(per_vn)) if l in live and per_op[l] > per_vn[l]]
        less = [l for l in sorted(set(per_op) | set(per_vn)) if l in live and per_op[l] < per_vn[l]]
        for a in more:     # print has the mark here, VN's dagger sits on a line close by
            b = min(less, key=lambda l: abs(order[l] - order[a]), default=None)
            if b is not None and abs(order[a] - order[b]) <= 2:
                less.remove(b)
                flags.append(("dagger_shift", {"print_id": a, "vn_id": b}))
            else:
                flags.append(("dagger_line", {"id": a, "print_marks": per_op[a], "vn_daggers": per_vn[a]}))
        for b in less:
            flags.append(("dagger_line", {"id": b, "print_marks": per_op[b], "vn_daggers": per_vn[b]}))
        ma = collections.defaultdict(list)
        va = collections.defaultdict(list)
        for n, lid, anc in marks:
            ma[lid].append(anc)
        for lid, anc in vn_dag:
            va[lid].append(anc)
        for lid in ma:
            if lid in va and len(ma[lid]) == len(va[lid]):
                for a, b in zip(ma[lid], va[lid]):
                    if not near(a, b):
                        flags.append(("dagger_word", {"id": lid, "print_word": a, "vn_word": b}))
    return flags, {"marks": len(marks), "footnotes": len(fn), "daggers": n_vn}


def load_status():
    rows = [json.loads(l) for l in open(S / "line-status-t1.jsonl")]
    pages = collections.OrderedDict()
    for r in rows:
        pages.setdefault(int(r["id"][4:8]), []).append(r)
    return pages


def load_opus():
    skip = set()
    for row in json.load(open(S / "llm-read/t1/audit/miskeyed.json"))["rows"]:
        skip.update(row["ids"])
    recs = {}
    for l in open(S / "llm-read/t1/read.jsonl"):
        r = json.loads(l)
        r["_skip"] = r["id"] in skip      # keyed to the wrong line: its text is right, its id is not
        recs[r["id"]] = r
    return recs


def load_cal():
    cal = {}
    for f in ("read-cal/t1.jsonl", "read-cal/t1-252.jsonl"):
        for l in open(S / f):
            r = json.loads(l)
            cal[r["id"]] = r["text"]
    return cal


def run_notes(pages, opus, cal):
    out, ex = [], collections.Counter()
    by_page = collections.defaultdict(list)
    for r in opus.values():
        by_page[int(r["id"][4:8])].append(r)
    for p, rows in pages.items():
        recs = by_page.get(p)
        if not recs:
            ex["pages_without_opus"] += 1
            continue
        ids = {r["id"] for r in rows}
        # a footnote line is not in the body line list (or was keyed to a body id by mistake);
        # a body line that starts "3) ..." is an enumeration in the text
        fn = [int(FNRE.match(r["text"]).group(1)) for r in recs
              if FNRE.match(r["text"]) and (r["id"] not in ids or r["_skip"])]
        lines = []
        for r in rows:
            o = opus.get(r["id"])
            ot = o["text"] if o and not o["_skip"] and not FNRE.match(o["text"]) else None
            lines.append((r["id"], r["ours"], r["print"], ot))
        flags, c = page_notes(lines, fn)
        ex["pages"] += 1
        ex["marks"] += c["marks"]; ex["footnotes"] += c["footnotes"]; ex["daggers"] += c["daggers"]
        kr = sum(len(SUPRE.findall(r["print"])) for r in rows)
        cf = sorted(int(m.group(1)) for k, t in cal.items() if k.startswith("t1-p%04d-" % p)
                    for m in [FNRE.match(t)] if m)
        for kind, d in flags:
            d.update({"check": "notes", "kind": kind, "page": p, "kraken_marks": kr,
                      "calamari_footnotes": cf, "opus_footnotes": sorted(fn)})
            out.append(d)
    return out, ex


# ---------------------------------------------------------------- check 2: page numbers

def head_number(text, roman_ok=True):
    """Reiser's page number in a running head: roman or arabic at the start or end of the text."""
    t = text.strip().rstrip(".").strip()
    cands = []
    for pat in (r"^(\d{1,3})(?=\D|$)", r"(?<=\D)(\d{1,3})$", r"^(\d{1,3})$"):
        m = re.search(pat, t)
        if m:
            cands.append(("a", int(m.group(1))))
    if roman_ok:
        u = t.replace(" .", "")
        for pat in (r"^([IVXL]{2,6})\b", r"\b([IVXL]{2,6})$", r"^(I)$"):
            m = re.search(pat, u)
            if m:
                cands.append(("r", roman(m.group(1))))
    return cands


def infer_map(reads, span=8):
    """reads: {pdf: [(script, n), ...]}.  Returns {pdf: (script, n_inferred, offset)} from the
    commonest offset among neighbours of the same script (a run of one-per-page numbering)."""
    out = {}
    for p in sorted(reads):
        pass
    allp = sorted(reads)
    for p in allp:
        for script in {s for s, _ in reads[p]}:
            offs = collections.Counter()
            for q in range(p - span, p + span + 1):
                if q == p:
                    continue
                for s2, n2 in reads.get(q, []):
                    if s2 == script:
                        offs[q - n2] += 1
            if offs:
                off, votes = offs.most_common(1)[0]
                out[(p, script)] = (p - off, off, votes)
    return out


def check_pages(opus_reads, cal_reads, pdf_pages):
    """opus_reads/cal_reads: {pdf: [(script,n)]}. Returns flags, map, examined counts."""
    flags, pmap = [], {}
    inf = infer_map(opus_reads)
    # offset per page: prefer same-script inference; fall back to nearest page's offset
    last = {}
    for p in pdf_pages:
        reads = opus_reads.get(p, [])
        creads = cal_reads.get(p, [])
        entry = {"pdf": p, "opus": [f"{s}{n}" for s, n in reads], "calamari": [f"{s}{n}" for s, n in creads]}
        if not reads:
            entry["status"] = "no_head_read"
            # infer from the neighbours' offset
            near_offs = [inf[(q, s)][1] for q in range(p - 3, p + 4) for s in ("a", "r") if (q, s) in inf]
            if near_offs:
                off = collections.Counter(near_offs).most_common(1)[0][0]
                entry["inferred"] = p - off
            cmatch = [n for s, n in creads if s == "a"]
            pmap[p] = entry
            if cmatch and "inferred" in entry:
                exp = str(entry["inferred"])
                # calamari drops leading digits; flag only a number that is no tail of the expectation
                bad = [n for n in cmatch if not exp.endswith(str(n))]
                if bad and entry["inferred"] >= 1:
                    flags.append({"check": "pages", "kind": "calamari_only_mismatch", "pdf": p,
                                  "calamari": bad, "inferred": entry["inferred"]})
            continue
        good = []
        for s, n in reads:
            if (p, s) in inf:
                exp, off, votes = inf[(p, s)]
                good.append((s, n, exp, off, votes))
        if not good:
            entry["status"] = "unplaced"; pmap[p] = entry; continue
        ok = [g for g in good if g[1] == g[2]]
        if ok:
            s, n, exp, off, votes = ok[0]
            entry["status"] = "ok"
            entry["reiser"] = to_roman(n) if s == "r" else str(n)
            if len(reads) > 1 and len({r for r in reads}) > 1:
                entry["note"] = "head lines disagree: " + ", ".join(f"{a}{b}" for a, b in reads)
        else:
            s, n, exp, off, votes = good[0]
            entry["status"] = "mismatch"
            entry["reiser_read"] = to_roman(n) if s == "r" else str(n)
            entry["reiser_expected"] = to_roman(exp) if s == "r" else str(exp)
            entry["offset_expected"] = off
            pmap[p] = entry
            flags.append({"check": "pages", "kind": "head_mismatch", "pdf": p,
                          "read": entry["reiser_read"], "expected": entry["reiser_expected"],
                          "calamari": entry["calamari"], "neighbour_votes": votes})
            continue
        pmap[p] = entry
    # repeats: the same number on two adjacent pdf pages
    for p in pdf_pages:
        a, b = pmap.get(p, {}), pmap.get(p + 1, {})
        ra, rb = a.get("reiser") or a.get("reiser_read"), b.get("reiser") or b.get("reiser_read")
        if ra and ra == rb:
            flags.append({"check": "pages", "kind": "repeat", "pdf": p, "read": ra})
    # offset shifts that persist: pages whose expectation differs from the page before by more than one
    prev = None
    for p in pdf_pages:
        e = pmap.get(p, {})
        if e.get("status") == "ok":
            cur = (e["reiser"].isdigit(), p - (int(e["reiser"]) if e["reiser"].isdigit() else roman(e["reiser"].upper())))
            if prev and prev[1][0] == cur[0] and prev[1][1] != cur[1]:
                flags.append({"check": "pages", "kind": "offset_shift", "pdf": p, "from_offset": prev[1][1],
                              "to_offset": cur[1], "after_pdf": prev[0]})
            prev = (p, cur)
    ex = {"pdf_pages": len(pdf_pages), "opus_heads": sum(1 for p in pdf_pages if opus_reads.get(p)),
          "calamari_heads": sum(1 for p in pdf_pages if cal_reads.get(p)),
          "placed_ok": sum(1 for e in pmap.values() if e.get("status") == "ok")}
    return flags, pmap, ex


def collect_heads(opus, cal):
    o, c = collections.defaultdict(list), collections.defaultdict(list)
    for r in opus.values():
        m = re.match(r"t1-p(\d+)-[LR]-h00$", r["id"])
        ids = [r["id"]] + [i for i in (r.get("ids") or []) if i != r["id"]]
        for i in ids:
            m = re.match(r"t1-p(\d+)-[LR]-h00$", i)
            if m:
                for cnd in head_number(r["text"], int(m.group(1)) < 43):
                    if cnd not in o[int(m.group(1))]:
                        o[int(m.group(1))].append(cnd)
                break
    for i, t in cal.items():
        m = re.match(r"t1-p(\d+)-[LR]-h00$", i)
        if m:
            for cnd in head_number(t, False):
                if cnd not in c[int(m.group(1))]:
                    c[int(m.group(1))].append(cnd)
    return o, c


# ---------------------------------------------------------------- check 3: gutter numbers

GUT = re.compile(r"^(\d{1,2})[Oo]?$")


def gutter_value(tok):
    """5, 10, 15 ... as a reader prints them: '3o' is 30, 'O' for 0; None when it is no gutter number."""
    t = tok.strip()
    if not re.fullmatch(r"\d{1,2}[Oo]?", t):
        return None
    v = int(t[:-1] + "0") if t[-1] in "Oo" else int(t)
    return v if v % 5 == 0 and 5 <= v <= 65 else None


def line_gutter(text):
    ws = text.split()
    if not ws:
        return None
    if len(ws) == 1:
        v = gutter_value(ws[0])
        return (v, "alone") if v else None
    for w, where in ((ws[-1], "end"), (ws[0], "start")):
        v = gutter_value(w)
        if v:
            return (v, where)
    return None


def shouty(t):
    """A line mostly in capitals is a heading, which takes more rows than one line."""
    letters = [c for c in t if c.isalpha()]
    return len(letters) >= 8 and sum(c.isupper() for c in letters) >= 0.6 * len(letters)


def column_check(col):
    """col: [(id, status, texts)] one column in reading order, texts = {reader: text}.
    Anchors are lines where a reader kept a gutter number. Returns flags and counts."""
    flags = []
    col_text = {lid: texts.get("kraken", "") or texts.get("calamari", "") for lid, _s, texts in col}
    anchors = []   # (index among real lines, n, kind, id, reader)
    real = []      # lines that are not themselves a lone gutter number
    ys = []        # their vertical centres, where known
    for lid, status, texts in col:
        g = None
        for rd in ("calamari", "kraken", "opus"):
            gg = line_gutter(texts.get(rd, "") or "")
            if gg:
                g = (gg, rd); break
        if g and g[0][1] == "alone":
            anchors.append((len(real), g[0][0], "alone", lid, g[1], texts.get("y")))
        else:
            if g:
                n = g[0][0]
                # Calamari often drops the tens digit ("15" read "5"): take the longer number
                # only when it is exactly the line's own place
                if g[1] == "calamari" and n < len(real) + 1 - 4:
                    for k in (10, 20, 30, 40, 50):
                        if n + k == len(real) + 1:
                            n += k; break
                anchors.append((len(real), n, "fused", lid, g[1], texts.get("y")))
            real.append((lid, "heading" if shouty(texts.get("kraken", "") or texts.get("calamari", "")) else status))
            ys.append(texts.get("y"))
    gaps = sorted(b - a for a, b in zip(ys, ys[1:]) if a is not None and b is not None and b > a)
    pitch = gaps[len(gaps) // 2] if gaps else None

    def plain(lo, hi, y_before=None, y_after=None):   # real lines lo..hi-1 are all body lines, with no blank row between
        if any(st in ("heading", "empty") for _, st in real[lo:hi]):
            return False
        if pitch:
            seg = ys[max(lo - 1, 0):hi]
            seg = ([y_before] if y_before else []) + seg + ([y_after] if y_after else [])   # lone numbers' own heights
            if any(a is not None and b is not None and b - a > 1.45 * pitch for a, b in zip(seg, seg[1:])):
                return False
        return True

    # a blank row inside running text, where no heading or paragraph display explains it,
    # is a line our list lacks (or a printed gap: the page image decides)
    if pitch:
        for i in range(len(real) - 1):
            (ida, sa), (idb, sb) = real[i], real[i + 1]
            ya, yb = ys[i], ys[i + 1]
            if ya is None or yb is None or sa in ("heading", "empty") or sb in ("heading", "empty"):
                continue
            ratio = (yb - ya) / pitch
            if 1.8 <= ratio < 3.5 and not shouty(col_text.get(ida, "")) and not shouty(col_text.get(idb, "")) \
                    and not re.match(r"\s*\d+\)|.*\bPa [IVXL]+", col_text.get(idb, "")):
                flags.append({"kind": "gap_in_text", "from_id": ida, "to_id": idb,
                              "rows_between": round(ratio, 2), "verdict": "line_missing"})

    kept = []   # drop anchors that do not increase: they are no gutter numbers
    for a in anchors:
        if not kept or a[1] > kept[-1][1]:
            kept.append(a)
    coord = lambda a: a[0] + (1 if a[2] == "fused" else 0.5)   # row of the number among real lines
    # a number that disagrees with the count above AND below it, where those two agree with
    # each other, is a digit in the text and no gutter number (the column top counts as an anchor)
    changed = True
    while changed:
        changed = False
        offs = [(0.0, "top")] if kept and plain(0, kept[0][0]) else []
        offs += [(coord(a) - a[1], a) for a in kept]
        for i in range(1, len(offs) - 1):
            if abs(offs[i - 1][0] - offs[i + 1][0]) <= 1 and abs(offs[i][0] - offs[i - 1][0]) > 1:
                kept.remove(offs[i][1]); changed = True
                break
    n_span, prev, top, lone = 0, None, None, 0
    for a in kept:
        if prev is None:
            if plain(0, a[0] + (1 if a[2] == "fused" else 0)):
                n_span += 1
                tol = 0 if a[2] == "fused" else 1
                if abs(coord(a) - a[1]) > tol:
                    top = {"kind": "gutter_top", "id": a[3], "number": a[1], "lines_counted": coord(a),
                           "numbers_say": a[1], "reader": a[4], "type": a[2]}
        else:
            lo = prev[0] + (1 if prev[2] == "fused" else 0)
            hi = a[0] + (1 if a[2] == "fused" else 0)
            if plain(max(lo - 1, 0) if prev[2] == "fused" else lo, hi,
                     prev[5] if prev[2] == "alone" else None, a[5] if a[2] == "alone" else None):
                n_span += 1
                have, want = coord(a) - coord(prev), a[1] - prev[1]
                tol = 0 if prev[2] == a[2] else 1
                if abs(have - want) > tol:
                    flags.append({"kind": "gutter_span", "from_id": prev[3], "to_id": a[3],
                                  "from_number": prev[1], "to_number": a[1], "lines_between": have,
                                  "numbers_say": want,
                                  "verdict": "line_missing" if have < want else "line_extra",
                                  "readers": [prev[4], a[4]]})
                    top = None   # the first number disagrees with the second too: one lone number, no proof
                elif top:
                    top["corroborated_by"] = a[3]
                    top["verdict"] = "line_extra" if top["lines_counted"] > top["numbers_say"] else "line_missing"
                    flags.append(top)
                    top = None
            elif top:
                top = None
        prev = a
    if top:
        lone += 1          # one number at the top, nothing to confirm it: could be a digit in the text
    return flags, {"anchors": len(kept), "spans": n_span, "uncorroborated_top": lone}


def load_y():
    y = {}
    for l in open(S / "cmp-kraken/lines.jsonl"):
        if '"tome": "t1"' in l:
            r = json.loads(l)
            y[r["id"]] = (r["lbox"][1] + r["lbox"][3]) / 2
    return y


def run_gutter(pages, opus, cal):
    out, ex = [], collections.Counter()
    ycent = load_y()
    for p, rows in pages.items():
        for c in "LR":
            col = []
            for r in rows:
                m = re.match(r"t1-p\d+-%s-(\d+)(\+.*)?$" % c, r["id"])
                if not m:
                    continue
                o = opus.get(r["id"])
                col.append((r["id"], r["status"], {"y": ycent.get(r["id"]), "kraken": r["print"], "calamari": cal.get(r["id"], ""),
                                                  "opus": o["text"] if o and not o["_skip"] else ""}))
            if not col:
                continue
            flags, cnt = column_check(col)
            ex["columns"] += 1
            ex["anchors"] += cnt["anchors"]; ex["spans_checked"] += cnt["spans"]; ex["uncorroborated_top"] += cnt["uncorroborated_top"]
            ex["columns_with_anchor"] += 1 if cnt["anchors"] else 0
            if cnt["anchors"] >= 2 and not flags and ex["control_tries"] < 60:
                # planted control on real columns: drop a line from the middle, the check must notice
                ex["control_tries"] += 1
                mid = len(col) // 2
                f2, _ = column_check(col[:mid] + col[mid + 1:])
                ex["control_found"] += 1 if f2 else 0
            for f in flags:
                f.update({"check": "gutter", "page": p, "col": c})
                out.append(f)
    return out, ex


# ---------------------------------------------------------------- selftest

def selftest():
    bad = []

    def need(cond, what):
        if not cond:
            bad.append(what)

    mk = lambda *xs: [(f"t1-p0001-L-{i:02d}", ours, "", op) for i, (ours, op) in enumerate(xs)]
    # notes: clean page is clean (and examined something)
    fl, c = page_notes(mk(("a b†", "a b ¹"), ("c d†", "c d ²")), [1, 2])
    need(not fl and c["marks"] == 2, "clean notes page must give no flag and count 2 marks")
    # gap in sequence
    fl, _ = page_notes(mk(("a b†", "a b ¹"), ("c d†", "c d ³")), [1, 3])
    need(any(k == "note_seq" for k, _ in fl), "1,3 must flag note_seq")
    # repeat
    fl, _ = page_notes(mk(("a b†", "a b ¹"), ("c d†", "c d ¹")), [1, 1])
    need(any(k == "note_seq" for k, _ in fl) and any(k == "footnote_repeat" for k, _ in fl), "1,1 must flag")
    # mark without footnote, footnote without mark
    fl, _ = page_notes(mk(("a b†", "a b ¹"), ("c d†", "c d ²")), [1])
    need(any(k == "mark_no_footnote" for k, _ in fl), "mark 2 with no footnote must flag")
    fl, _ = page_notes(mk(("a b†", "a b ¹")), [1, 2])
    need(any(k == "footnote_no_mark" for k, _ in fl), "footnote 2 with no mark must flag")
    # VN dropped a dagger / added one
    fl, _ = page_notes(mk(("a b", "a b ¹"), ("c d†", "c d ²")), [1, 2])
    need(any(k == "dagger_count" for k, _ in fl), "dropped dagger must flag")
    fl, _ = page_notes(mk(("a b†", "a b"), ("c d†", "c d ¹")), [1])
    need(any(k == "dagger_count" for k, _ in fl), "added dagger must flag")
    # dagger on another line / another word
    fl, _ = page_notes(mk(("a b", "a b ¹"), ("c d†", "c d")), [1])
    need(any(k in ("dagger_line", "dagger_shift") for k, _ in fl), "dagger on the wrong line must flag")
    fl, _ = page_notes([("t1-p0001-L-00", "a b", "a b", "a b"), ("t1-p0001-L-01", "c d", "c d²", "c d")], [2])
    need(any(k == "dagger_count_kraken_only" for k, _ in fl), "a mark only kraken sees is a weak witness")
    fl, _ = page_notes(mk(("a b", "a b ¹"), ("x", "x"), ("y", "y"), ("c d†", "c d")), [1])
    need(any(k == "dagger_line" for k, _ in fl), "dagger three lines off is a dagger_line pair")
    fl, _ = page_notes(mk(("a b", "a b"), ("c d", "c d")), [])
    need(not fl, "no notes, no flag")
    fl, _ = page_notes([("t1-p0001-L-00", "a b†", "a b ¹", None)], [1])
    need(not fl, "kraken witness covers a line Opus has no record for")
    fl, _ = page_notes(mk(("alpha beta† gamma", "alpha beta gamma ¹")), [1])
    need(any(k == "dagger_word" for k, _ in fl), "dagger on the wrong word must flag")
    fl, _ = page_notes(mk(("ibi.†", "ibi ¹.")), [1])
    need(not fl, "mark before or after the stop is the same word")
    # pages: 20 pages, offset 10, page 15 reads 25 (a misbound leaf)
    heads = {p: [("a", p - 10)] for p in range(11, 31)}
    heads[15] = [("a", 15)]
    fl, pm, ex = check_pages(heads, {}, list(range(11, 31)))
    need(any(f["kind"] == "head_mismatch" and f["pdf"] == 15 for f in fl), "misbound page must flag head_mismatch")
    need(ex["opus_heads"] == 20, "pages check must say how many heads it read")
    heads = {p: [("a", p - 10)] for p in range(11, 31)}
    fl, pm, ex = check_pages(heads, {}, list(range(11, 31)))
    need(not [f for f in fl if f["kind"] != "calamari_only_mismatch"], "clean run of pages must give no flag")
    heads[20] = [("a", 9)]; heads[21] = [("a", 11)]   # repeat-ish: 9 then 11 no repeat
    heads = {p: [("a", p - 10)] for p in range(11, 31)}; heads[21] = [("a", 10)]  # repeat 10,10
    fl, _, _ = check_pages(heads, {}, list(range(11, 31)))
    need(any(f["kind"] == "repeat" for f in fl), "same number twice must flag repeat")
    need(head_number("DE ORATIONE ET MODO SCIENDI 233") == [("a", 233)], "number at the end")
    need(head_number("222 LOG. I. P. ILLUSTR. Q. II. ART. III.", False) == [("a", 222)], "number at the start")
    need(head_number("XVI EDITORIS PRÆFATIO") == [("r", 16)], "roman at the start")
    need(head_number("222 LOG. I. P. Q. II. ART. III.", False) == [("a", 222)], "no roman after page 43")
    # gutter: 10 lines, numbers at lines 5 and 10, but one line missing between them
    col = [(f"t1-p0001-L-{i:02d}", "same", {"calamari": "word"}) for i in range(9)]
    col[4] = (col[4][0], "same", {"calamari": "text 5"})
    col[8] = (col[8][0], "same", {"calamari": "text 10"})
    fl, c = column_check(col)
    need(any(f["kind"] == "gutter_span" and f["verdict"] == "line_missing" for f in fl), "missing line must flag")
    need(c["anchors"] == 2, "gutter check must count its anchors")
    col = [(f"t1-p0001-L-{i:02d}", "same", {"calamari": "word"}) for i in range(11)]
    col[4] = (col[4][0], "same", {"calamari": "text 5"})
    col[10] = (col[10][0], "same", {"calamari": "text 10"})
    fl, _ = column_check(col)
    need(any(f["verdict"] == "line_extra" for f in fl if f["kind"] == "gutter_span"), "extra line must flag")
    col = [(f"t1-p0001-L-{i:02d}", "same", {"calamari": "word"}) for i in range(10)]
    col[4] = (col[4][0], "same", {"calamari": "text 5"})
    col[9] = (col[9][0], "same", {"calamari": "text 1o"})
    fl, c = column_check(col)
    need(not fl and c["spans"] >= 1, "a right column of 5 lines is clean")
    col = [(f"t1-p0001-L-{i:02d}", "heading" if i == 5 else "same", {"calamari": "word"}) for i in range(14)]
    col[4] = (col[4][0], "same", {"calamari": "text 5"})
    col[12] = (col[12][0], "same", {"calamari": "text 10"})
    fl, c = column_check(col)
    need(not fl and c["spans"] == 1, "a heading between two numbers is not counted, not flagged")
    # one stray digit at a line end (a "5" in the text) proves nothing; two numbers that agree with each other do
    col = [(f"t1-p0001-L-{i:02d}", "same", {"calamari": "word"}) for i in range(30)]
    col[20] = (col[20][0], "same", {"calamari": "cap. 5"})
    fl, c = column_check(col)
    need(not fl and c["uncorroborated_top"] == 1, "a lone mismatching number must not flag")
    col = [(f"t1-p0001-L-{i:02d}", "same", {"calamari": "word"}) for i in range(30)]
    col[5] = (col[5][0], "same", {"calamari": "text 5"})     # a line extra above: row 6 carries the 5
    col[10] = (col[10][0], "same", {"calamari": "text 10"})
    fl, c = column_check(col)
    need(any(f["kind"] == "gutter_top" and f["verdict"] == "line_extra" for f in fl), "two agreeing numbers off the top must flag")
    col = [(f"t1-p0001-L-{i:02d}", "same", {"calamari": "word"}) for i in range(30)]
    col[9] = (col[9][0], "same", {"calamari": "text 5"})      # stray digit between two good numbers
    col[19] = (col[19][0], "same", {"calamari": "text 20"})
    col[24] = (col[24][0], "same", {"calamari": "text 25"})
    fl, c = column_check(col)
    need(not fl and c["anchors"] == 2, "a stray digit between two agreeing numbers is dropped, not flagged")
    col = [(f"t1-p0001-L-{i:02d}", "same", {"calamari": "word", "y": 30.0 * i + (30 if i >= 7 else 0)}) for i in range(14)]
    fl, c = column_check(col)
    need(any(f["kind"] == "gap_in_text" for f in fl), "a blank row inside running text must flag")
    # a blank gap of rows between two numbers: the lines are fewer than the numbers say, and that is no error
    col = [(f"t1-p0001-L-{i:02d}", "same", {"calamari": "word", "y": 30.0 * i + (150 if i >= 7 else 0)}) for i in range(14)]
    col[4] = (col[4][0], "same", {"calamari": "text 5", "y": 120.0})
    col[11] = (col[11][0], "same", {"calamari": "text 10", "y": 30.0 * 11 + 150})
    fl, c = column_check(col)
    need(not fl, "a blank gap between numbers must not flag")
    col = [(f"t1-p0001-L-{i:02d}", "same", {"calamari": "word"}) for i in range(30)]
    col[4] = (col[4][0], "same", {"calamari": "text 5"})
    col[14] = (col[14][0], "same", {"calamari": "text 5"})     # "15" with its tens digit dropped
    col[24] = (col[24][0], "same", {"calamari": "text 25"})
    fl, c = column_check(col)
    need(not fl and c["anchors"] == 3, "a dropped tens digit that fits the line's place is repaired")
    need(gutter_value("3o") == 30 and gutter_value("Io") is None and gutter_value("12") is None, "gutter_value")
    if bad:
        print("SELFTEST FAILED:")
        for b in bad:
            print("  -", b)
        sys.exit(1)
    print("selftest ok")


# ---------------------------------------------------------------- main

def main():
    if "--selftest" in sys.argv:
        selftest(); return
    selftest()
    OUT.mkdir(parents=True, exist_ok=True)
    pages, opus, cal = load_status(), load_opus(), load_cal()

    notes, ex1 = run_notes(pages, opus, cal)
    with open(OUT / "notes.jsonl", "w") as f:
        for n in notes:
            f.write(json.dumps(n, ensure_ascii=False) + "\n")

    oh, ch = collect_heads(opus, cal)
    pdf_pages = list(range(6, 883))
    pg, pmap, ex2 = check_pages(oh, ch, pdf_pages)
    with open(OUT / "pages.jsonl", "w") as f:
        for n in pg:
            f.write(json.dumps(n, ensure_ascii=False) + "\n")
    json.dump({"note": "pdf page -> Reiser page; status ok = head read agrees with its neighbours; "
                       "inferred = no head read, number from the run's offset",
               "pages": {str(p): pmap[p] for p in sorted(pmap)}},
              open(OUT / "reiser-pages.json", "w"), ensure_ascii=False, indent=1)

    gut, ex3 = run_gutter(pages, opus, cal)
    with open(OUT / "gutter.jsonl", "w") as f:
        for n in gut:
            f.write(json.dumps(n, ensure_ascii=False) + "\n")

    # positive control: pdf p. 265 shows Reiser 233 where 223 belongs
    ctl = [f for f in pg if f.get("pdf") == 265 and f["kind"] == "head_mismatch"]
    print("examined: notes", dict(ex1), "| pages", ex2, "| gutter", dict(ex3))
    for name, fl in (("notes", notes), ("pages", pg), ("gutter", gut)):
        print(name, dict(collections.Counter(x["kind"] for x in fl)))
    print("positive control pdf 265:", ctl[0] if ctl else "NOT FOUND")
    if not ctl:
        sys.exit(2)
    if not ex3["control_found"]:
        print("gutter planted control found nothing: the check is blind")
        sys.exit(3)


if __name__ == "__main__":
    main()
