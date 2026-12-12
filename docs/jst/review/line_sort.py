"""Sort the t1 lines whose words differ from the print (line_status.py's "differ") and that
no review page or rulings file holds yet, by what a second reader says (HANDOFF-JST.md,
Next 1: "a second reader decides most").  Machines never rule a reading: every line where
VN's text might change goes to John; this only sorts.

    python3 -I docs/jst/review/line_sort.py [--status S] [--kraken K] [--tess T] [--out DIR]
    python3 -I docs/jst/review/line_sort.py --selftest

Readers: kraken (the line status's "print"), Tesseract (cmp/lines.jsonl, matched to the
line by id and line box), Opus (opus-read/*, cold reads, where they exist).  Words are
compared after taking away what is not a reading: æ/ae, œ/oe, u/v, i/j, case, punctuation
and spacing, VN's † (the print's note number), Reiser's margin line numbers, a lone
consonant at the gutter edge.  A word split at a line's end is compared whole, on both
its lines.

Bins, per line:
  noise       every word where VN and kraken differ, Tesseract reads as VN (where Tesseract
              has a third reading or none, Opus may), and no Opus read is against VN; also
              lines whose words agree once margin and note numbers are taken away
  break       the words agree once the neighbouring lines are joined: a word set on the
              next or the line before, a word split at a different letter
  vn-suspect  kraken and a second reader (Tesseract, or Opus) agree on a word against VN
  split       a differing word no second reader settles: Tesseract a third reading or
              none, and Opus none or no read
  punct-only  only punctuation differs once normalised
  vn-lacks    our text has nothing on the line
"""
from __future__ import annotations

import argparse, collections, difflib, glob, json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
W = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/work"
IDRX = re.compile(r"t[123]-p\d{4}-[LR]-\d\d(?:\+[a-z]\d+)?")
LINE = re.compile(r"^t(\d)-p(\d{4})-([LRF])-(\d\d)(?:\+([a-z])(\d+))?$")
SUPERS = "¹²³⁴⁵⁶⁷⁸⁹⁰"
GUTTER = re.compile(r"^[\dOoSsCcIl|$]{1,3}[.,:;]?$")     # a margin number as a reader sets it
JUNK = re.compile(r"^[b-df-hj-np-tv-zB-DF-HJ-NP-TV-Z]$")   # a lone consonant, no stop: not an abbreviation
BINS = ("noise", "break", "vn-suspect", "split", "punct-only", "vn-lacks")
HYPHEN = ("-", "¬")


# ---------- words ----------

def norm(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "")
    s = s.replace("Æ", "AE").replace("æ", "ae").replace("Œ", "OE").replace("œ", "oe").replace("ſ", "s")
    s = s.translate({ord(c): None for c in SUPERS})
    return s.lower().replace("v", "u").replace("j", "i")


def key(w: str) -> str:
    """A word's letters and digits, in the normal form: what a reading is."""
    return "".join(c for c in norm(w) if c.isalnum())


def loose(k: str) -> str:
    """Tesseract cannot read Reiser's æ ("completz", "quz", "presentare"): the ligature and
    what Tesseract makes of it as one letter.  Used only to ask whether a reader reads as
    VN, never whether it reads as kraken."""
    return re.sub(r"ae|oe|ze|z", "e", k)


def col_of(lid):
    m = LINE.match(lid or "")
    return m.group(3) if m else ""


def gutter_line(lid: str) -> bool:
    """Reiser numbers every fifth line in the gutter (5, 10, ... 50)."""
    m = LINE.match(lid or "")
    return bool(m) and not m.group(5) and (int(m.group(4)) + 1) % 5 == 0


def vn_side(text):
    toks = [t for t in (text or "").split() if key(t)]
    notes = {}
    for i, t in enumerate(toks):
        if "†" in t:
            notes[key(t)] = key(toks[i + 1]) if i + 1 < len(toks) else ""
    return [key(t) for t in toks], bool(toks) and toks[-1].endswith(HYPHEN), notes


def reader_side(text, lid="", vn_edge="", notes=None):
    """A reader's line as keys, and whether it ends in a hyphen.  At the gutter edge (an L
    line's end, an R line's start): on a fifth line the margin number goes, a token of its
    own or fused to VN's word there; on any line a lone consonant VN lacks goes.  After a
    word VN marks with † a digit or two, fused or apart, is the print's note number."""
    toks = [t for t in (text or "").split() if key(t)]
    col = col_of(lid)
    if toks and col in "LR" and col:
        i = -1 if col == "L" else 0
        if gutter_line(lid):
            if GUTTER.match(toks[i]) and key(toks[i]) != vn_edge and len(toks) > 1:
                toks.pop(i)
            for n in (1, 2):    # fused: the rest is VN's word there, or a word's first half ("quid-4s")
                if not toks or key(toks[i]) == vn_edge:
                    break
                w = toks[i]
                cut = w[:-n] if col == "L" else w[n:]
                if len(w) > n and re.fullmatch(r"[\dOoSsCc|]+", w[-n:] if col == "L" else w[:n]) and key(cut) and \
                        ((vn_edge and key(cut) == vn_edge) or (col == "L" and cut.endswith(HYPHEN))):
                    toks[i] = cut
        if toks and JUNK.match(toks[i]) and key(toks[i]) != vn_edge and len(toks) > 1:
            toks.pop(i)
    keys, notes = [], notes or {}
    for t in toks:
        k = key(t)
        if notes and k not in notes:
            if keys and keys[-1] in notes and k.isdigit() and len(k) <= 2 and notes[keys[-1]] != k:
                continue                       # "fine 1." for VN's "fine.†"
            for n in notes:                     # "2.1" for VN's "2.†"
                if n and k.startswith(n) and k[len(n):].isdigit() and len(k) - len(n) <= 2:
                    k = n
                    break
        keys.append(k)
    return keys, bool(toks) and toks[-1].endswith(HYPHEN)


def joined(prev, cur, nxt):
    """cur's keys with a word split at either end made whole: (keys, hy) each."""
    keys = list(cur[0])
    if keys and prev[1] and prev[0]:
        keys[0] = prev[0][-1] + keys[0]
    if keys and cur[1] and nxt[0]:
        keys[-1] = keys[-1] + nxt[0][0]
    return keys


def debris(R, vwords):
    """A reader's three lines with a scrap at the head of a line after a hyphen taken off
    ("confirma-" / "si tur,": letters the line box takes from the other column's edge), when
    the half word joins the word after the scrap, and not the scrap, into one of VN's words."""
    R = [(list(k), hy) for k, hy in R]
    for a in (0, 1):
        (ka, hya), (kb, hyb) = R[a], R[a + 1]
        if hya and ka and len(kb) >= 2 and len(kb[0]) <= 3 and ka[-1] + kb[1] in vwords \
                and ka[-1] + kb[0] not in vwords:
            R[a + 1] = (kb[1:], hyb if len(kb) > 1 else hya)
    return R


def around(prev, cur, nxt):
    """The words of the lines before and after, a split word whole."""
    pw, nw = list(prev[0]), list(nxt[0])
    if pw and prev[1] and cur[0]:
        pw[-1] = pw[-1] + cur[0][0]
    if nw and cur[1] and cur[0]:
        nw[0] = cur[0][-1] + nw[0]
    return pw, nw


def punct_of(text: str) -> str:
    q = str.maketrans({c: '"' for c in "«»„“”‚‘’"})
    return "".join(c for c in norm(text).translate(q) if not c.isalnum() and not c.isspace()
                   and c not in "*†#_-¬|$")


# ---------- the break: a word set on the line before or after ----------

def peel(v, k, vp, vn, kp, kn, vhy=False, khy=False, vphy=False, kphy=False):
    """How many words to take off each end of VN's line (v) and a reader's (k): the words
    one sets on the next (or the previous) line and the other here.  vp/vn, kp/kn: the
    lines before and after.  A word set twice (VN's line and the next both start with it)
    is not a break, unless it is one word split over the two.
    Returns (v from start, v from end, k from start, k from end)."""
    vs = ve = ks = ke = 0
    cut = lambda x, s, e: x[s:len(x) - e]
    while True:
        v2, k2 = cut(v, vs, ve), cut(k, ks, ke)
        if not (v2 or k2) or (v2 and k2 and v2[-1] == k2[-1]):
            break
        for m in (3, 2, 1):
            if len(v2) >= m and v2[-m:] == kn[:m] and not (vn[:m] == v2[-m:] and not (m == 1 and vhy and ve == 0)):
                ve += m; break
            if len(k2) >= m and k2[-m:] == vn[:m] and not (kn[:m] == k2[-m:] and not (m == 1 and khy and ke == 0)):
                ke += m; break
        else:
            break
    while True:
        v2, k2 = cut(v, vs, ve), cut(k, ks, ke)
        if not (v2 or k2) or (v2 and k2 and v2[0] == k2[0]):
            break
        for m in (3, 2, 1):
            if len(v2) >= m and len(kp) >= m and v2[:m] == kp[-m:] and not (vp[-m:] == v2[:m] and not (m == 1 and vphy and vs == 0)):
                vs += m; break
            if len(k2) >= m and len(vp) >= m and k2[:m] == vp[-m:] and not (kp[-m:] == k2[:m] and not (m == 1 and kphy and ks == 0)):
                ks += m; break
        else:
            break
    return vs, ve, ks, ke


# ---------- a second reader ----------

def mapping(base, other, f):
    """base index -> other index, for the words the two read alike (through f)."""
    m = {}
    sm = difflib.SequenceMatcher(None, [f(x) for x in base], [f(x) for x in other], autojunk=False)
    for i, j, n in sm.get_matching_blocks():
        for d in range(n):
            m[i + d] = j + d
    return m


def reads(base, a0, a1, other, f=lambda x: x, gone=frozenset()):
    """Does `other` read base[a0:a1] as base does?  Each word of the span matched in turn,
    nothing of the reader's own between them; for an empty span, the words either side
    matched side by side (or at the line's edge).  gone: base indices the reader sets on
    a neighbouring line (a break, not a reading), which count as read."""
    m = mapping(base, other, f)
    if a0 < a1:
        js = [m.get(i) for i in range(a0, a1) if i not in gone]
        if any(j is None for j in js):
            return False
        return all(b == a + 1 for a, b in zip(js, js[1:]))
    left = -1 if a0 == 0 else m.get(a0 - 1)
    right = len(other) if a0 == len(base) else m.get(a0)
    return left is not None and right is not None and right == left + 1


def split_cells(v, k):
    """VN's words against kraken's: the places they differ, word by word where the two
    have as many words there."""
    for tag, a0, a1, b0, b1 in difflib.SequenceMatcher(None, v, k, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace" and a1 - a0 == b1 - b0:
            for d in range(a1 - a0):
                yield a0 + d, a0 + d + 1, b0 + d, b0 + d + 1
        else:
            yield a0, a1, b0, b1


def word_bins(vj, kj, cuts, readers):
    """Each place where VN and kraken differ (after the break is taken off), who reads it
    how.  vj, kj: the joined lines; cuts: peel's answer for VN against kraken; readers:
    {name: (keys, (vs, ve, rs, re) against VN)} or None for a reader with no line."""
    vs, ve, ks, ke = cuts
    v2, k2 = vj[vs:len(vj) - ve], kj[ks:len(kj) - ke]
    out = []
    for a0, a1, b0, b1 in split_cells(v2, k2):
        A0, A1, B0, B1 = a0 + vs, a1 + vs, b0 + ks, b1 + ks          # in the joined lines
        said = {}
        for name, r in readers.items():
            if r is None:
                continue
            rk, (rvs, rve, rrs, rre) = r
            r2 = rk[rrs:len(rk) - rre]
            gone = {i for i in range(len(vj)) if i < rvs or i >= len(vj) - rve}
            v_r = vj[rvs:len(vj) - rve]
            # VN's side, against the reader peeled as VN is: what it sets on a neighbouring line is no reading
            inside = [i - rvs for i in range(A0, A1) if i not in gone]
            if A0 < A1:
                vn_ok = not inside or reads(v_r, inside[0], inside[-1] + 1, r2, loose)
            else:
                vn_ok = 0 <= A0 - rvs <= len(v_r) and reads(v_r, A0 - rvs, A0 - rvs, r2, loose)
            kr_ok = reads(kj, B0, B1, rk)       # kraken and the reader set the print's lines alike
            said[name] = (vn_ok, kr_ok)
        t, o = said.get("tesseract"), said.get("opus")
        vw, kw = v2[a0:a1], k2[b0:b1]
        if t and t[1]:                      # first: two readers against VN is never noise
            b = ("vn-suspect", "tesseract")
        elif o and o[1] and not o[0]:       # Opus with kraken outranks Tesseract with VN
            b = ("vn-suspect", "opus")
        elif len(vw) == 1 and len(kw) == 1 and re.fullmatch(re.escape(vw[0]) + r"\d{1,2}", kw[0]):
            b = ("split", "a note number VN lacks?")    # Tesseract drops superscripts: it cannot say
        elif "".join(vw) == "".join(kw):
            b = ("noise", "spacing")        # the same letters, the words run together or apart
        elif t and t[0]:
            b = ("noise", "tesseract")
        elif o and o[0]:
            b = ("noise", "opus")
        else:
            b = ("split", "no tesseract" if t is None else "third reading")
        out.append((b[0], b[1], " ".join(v2[a0:a1]), " ".join(k2[b0:b1])))
    return out


EMPTY = {"id": "", "ours": "", "print": "", "tess": None, "opus": None}


def sort_line(cur, prev=None, nxt=None):
    """One line's bin and its differing words.  Each of cur, prev, nxt: {id, ours, print,
    tess, opus} (prev/nxt: the lines before and after in reading order)."""
    prev, nxt = prev or EMPTY, nxt or EMPTY
    if not key(cur["ours"]):
        return "vn-lacks", []
    col = col_of(cur["id"])
    V = [vn_side(l["ours"]) for l in (prev, cur, nxt)]
    vk, vhy, notes = V[1]
    V = [x[:2] for x in V]
    edge = (vk[-1] if col == "L" else vk[0]) if vk else ""

    def sides(field, fallback=None):     # a reader's three lines; a missing neighbour from kraken
        out = []
        for i, l in enumerate((prev, cur, nxt)):
            txt = l[field]
            if txt is None:
                if i == 1:
                    return None
                txt = l["print"] if fallback is None else None
            out.append(reader_side(txt, l["id"], edge if i == 1 else "", notes if i == 1 else None))
        return out
    vwords = set(joined(*V)) | set(around(*V)[0][-1:]) | set(around(*V)[1][:1])
    K = debris(sides("print"), vwords)
    if vk == K[1][0]:
        same_p = punct_of(cur["ours"]) == punct_of(cur["print"])
        return ("noise" if same_p else "punct-only"), [("noise" if same_p else "punct-only", "rule", "", "")]
    vj, (vp, vn) = joined(*V), around(*V)

    def against(R):
        rj, (rp, rn) = joined(*R), around(*R)
        return rj, peel(vj, rj, vp, vn, rp, rn, vhy, R[1][1], V[0][1], R[0][1])
    kj, cuts = against(K)
    vs, ve, ks, ke = cuts
    if vj[vs:len(vj) - ve] == kj[ks:len(kj) - ke]:
        return "break", [("break", "neighbours", " ".join(vk), " ".join(K[1][0]))]
    readers = {}
    for name in ("tesseract", "opus"):
        R = sides("tess" if name == "tesseract" else "opus")
        if R is not None and name == "opus":
            R[0], R[2] = K[0], K[2]          # Opus read single lines: the print's neighbours from kraken
        readers[name] = None if R is None else against(debris(R, vwords))
    wb = word_bins(vj, kj, cuts, readers)
    bins = {b for b, *_ in wb}
    for b in ("vn-suspect", "split"):
        if b in bins:
            return b, wb
    return "noise", wb + ([("break", "neighbours", "", "")] if any(cuts) else [])


# ---------- the run ----------

def lbox_iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / u if u > 0 else 0.0


def covered_ids():
    ids = set()
    for g in (W / "john-q").glob("*/queue.json"):
        ids |= set(IDRX.findall(g.read_text(encoding="utf-8")))
    for g in (ROOT / "docs/jst/rulings").glob("*.json"):
        ids |= set(IDRX.findall(g.read_text(encoding="utf-8")))
    return ids


def load_opus():
    op = {}
    for f in sorted(glob.glob(str(W / "opus-read/**/*.jsonl"), recursive=True)):
        for l in open(f, encoding="utf-8"):
            r = json.loads(l)
            if isinstance(r, dict) and r.get("id") and isinstance(r.get("text"), str):
                op.setdefault(r["id"], r["text"])
    return op


def run(a):
    status = [json.loads(l) for l in open(a.status, encoding="utf-8")]
    cov = covered_ids()
    todo = [i for i, r in enumerate(status) if r["status"] == "differ" and r["id"] not in cov]
    want = {status[i]["id"] for i in todo}
    near = {status[j]["id"] for i in todo for j in (i - 1, i, i + 1) if 0 <= j < len(status)}
    kbox = {}
    for l in open(a.kraken, encoding="utf-8"):
        r = json.loads(l)
        if r["id"] in want:
            kbox[r["id"]] = r["lbox"]
    pages = {(int(LINE.match(i).group(2)), LINE.match(i).group(3)) for i in want if LINE.match(i)}
    tess_by_id, tess_by_col = {}, collections.defaultdict(list)
    for l in open(a.tess, encoding="utf-8"):
        r = json.loads(l)
        if r.get("tome") != "t1" or (r["page"], r["col"]) not in pages:
            continue
        tess_by_id[r["id"]] = r
        tess_by_col[(r["page"], r["col"])].append(r)
    opus = load_opus()
    ttext = lambda r: " ".join(w for w, _ in r["ocr"]) if r and r["ocr"] else None

    def line(j, tess=None):
        r = status[j] if 0 <= j < len(status) else None
        if r is None:
            return dict(EMPTY)
        t = tess if tess is not None else ttext(tess_by_id.get(r["id"]))
        return {"id": r["id"], "ours": r["ours"], "print": r["print"], "tess": t, "opus": opus.get(r["id"])}

    rows, tess_how = [], collections.Counter()
    for i in todo:
        lid = status[i]["id"]
        tess, how = None, "no line box"
        lb = kbox.get(lid)
        if lb:
            cand = tess_by_id.get(lid)
            if cand and lbox_iou(cand["lbox"], lb) >= 0.5:
                tess, how = cand, "by id"
            else:
                m = LINE.match(lid)
                best = max(tess_by_col.get((int(m.group(2)), m.group(3)), []),
                           key=lambda x: lbox_iou(x["lbox"], lb), default=None)
                if best and lbox_iou(best["lbox"], lb) >= 0.5:
                    tess, how = best, "by box"
                else:
                    how = "no record"
        if tess is not None and not ttext(tess):
            tess, how = None, "empty"
        tess_how[how] += 1
        cur = line(i); cur["tess"] = ttext(tess)
        b, wb = sort_line(cur, line(i - 1), line(i + 1))
        rows.append({"id": lid, "bin": b, "ours": cur["ours"], "kraken": cur["print"], "tesseract": cur["tess"],
                     "opus": cur["opus"], "tess_match": how, "words": wb})
    return rows, tess_how, len(todo)


QUEUES = (("vn-suspect", "JST · t1 lines both readers read against VN"),
          ("split", "JST · t1 lines no second reader settles"))
PER_PAGE = 120


def page_key(lid):
    m = LINE.match(lid)
    return (int(m.group(2)), m.group(3), int(m.group(4)), m.group(5) or "", int(m.group(6) or 0))


def diff_note(r):
    return "; ".join(f"VN {v or '∅'} / kraken {k or '∅'} ({b}, {who})" for b, who, v, k in r["words"]
                     if b in ("vn-suspect", "split"))


def write(rows, tess_how, n, out: Path, kraken: Path, status: Path):
    out.mkdir(parents=True, exist_ok=True)
    clean = lambda s: (s or "").replace("\t", " ").replace("\n", " ")
    with open(out / "triage.tsv", "w", encoding="utf-8") as f:
        f.write("id\tbin\tours\tkraken\ttesseract\tdiffering\n")
        for r in rows:
            d = " | ".join(f"{b} ({who}): {v} / {k}" if (v or k) else f"{b} ({who})" for b, who, v, k in r["words"])
            f.write("\t".join(clean(x) for x in (r["id"], r["bin"], r["ours"], r["kraken"], r["tesseract"], d)) + "\n")
    with open(out / "triage.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    c = collections.Counter(r["bin"] for r in rows)
    assert sum(c.values()) == n, (sum(c.values()), n)
    # the card queues: ids in page order, PER_PAGE to a review page
    chunks = []
    for b, title in QUEUES:
        ids = sorted((r["id"] for r in rows if r["bin"] == b), key=page_key)
        parts = [ids[i:i + PER_PAGE] for i in range(0, len(ids), PER_PAGE)]
        for j, part in enumerate(parts, 1):
            chunks.append((f"{title} ({j} of {len(parts)})", part))
    with open(out / "queues.json", "w", encoding="utf-8") as f:
        json.dump([{"title": t, "ids": ids} for t, ids in chunks], f, ensure_ascii=False, indent=0)
    # line_review build reads its lines from the line build; the cards carry the text this sort
    # compared: the line status's placement (tome_align), not the line build's, which differs on
    # some lines.  Every line of a card's page takes it, or line_review's lead_numbers moves a
    # number the line build left on the line before onto a card that already has it.
    by = {r["id"]: r for r in rows if r["bin"] in ("vn-suspect", "split")}
    pages = {page_key(i)[0] for i in by}
    ours = {}
    for l in open(status, encoding="utf-8"):
        r = json.loads(l)
        if LINE.match(r["id"]) and page_key(r["id"])[0] in pages:
            ours[r["id"]] = r["ours"]
    with open(kraken, encoding="utf-8") as fi, open(out / "cards-lines.jsonl", "w", encoding="utf-8") as fo:
        for l in fi:
            r = json.loads(l)
            if r.get("tome") != "t1" or r["page"] not in pages:
                continue
            if r["id"] in ours:
                r["vn"] = boxed(ours[r["id"]].split(), r["vn"], lambda w: w.replace("*", ""))
            if r["id"] in by:
                x = by[r["id"]]
                r["ocr"] = [[w, b or r["lbox"]] for w, b in boxed(x["kraken"].split(), r["ocr"])]   # the page needs a box
                r["n_diff"] = max(1, r.get("n_diff") or 0)
            fo.write(json.dumps(r, ensure_ascii=False) + "\n")
    write_md(rows, tess_how, n, out, chunks)
    print(f"{n} uncovered differ lines; " + ", ".join(f"{b} {c[b]}" for b in BINS) + f"; Tesseract: {dict(tess_how)}")
    print(f"{len(chunks)} review pages: " + ", ".join(str(len(i)) for _, i in chunks))


def boxed(words, old, f=lambda w: w):
    """words with the boxes of `old` (the line build's [word, box] pairs) where the words
    are the same; None where not."""
    out = [[w, None] for w in words]
    sm = difflib.SequenceMatcher(None, [f(w) for w in words], [f(w) for w, _ in old], autojunk=False)
    for i, j, k in sm.get_matching_blocks():
        for d in range(k):
            out[i + d][1] = old[j + d][1]
    return out


def write_md(rows, tess_how, n, out, chunks):
    c = collections.Counter(r["bin"] for r in rows)
    L = [f"# t1 line sort ({len(rows)} lines)", "",
         "Made by `python3 -I docs/jst/review/line_sort.py` from `line-status-t1.snapshot.jsonl`: the "
         f"{n} lines whose status is `differ` and that no review page (`john-q/*/queue.json`) or "
         "rulings file (`docs/jst/rulings/*.json`) holds.  Rules: the script's docstring.", "",
         "| bin | lines | card |", "|---|---:|---|"]
    card = {"vn-suspect": "yes", "split": "yes"}
    L += [f"| {b} | {c[b]} | {card.get(b, 'no')} |" for b in BINS]
    L += ["", f"Tesseract (cmp/lines.jsonl) for the line: " + ", ".join(f"{v} {k}" for k, v in sorted(tess_how.items())) +
          ".  A match by id is kept only when its line box overlaps kraken's (IoU 0.5 or more).", "",
          "Who settled each differing word: " + ", ".join(
              f"{k[0]}/{k[1]} {v}" for k, v in sorted(collections.Counter(
                  (w[0], w[1]) for r in rows for w in r["words"]).items())), "",
          "## Review pages", ""]
    L += [f"- {t}: {len(ids)} cards, {ids[0]} .. {ids[-1]}" for t, ids in chunks]
    for b in ("vn-suspect", "split"):
        per = collections.Counter(page_key(r["id"])[0] for r in rows if r["bin"] == b)
        L += ["", f"## {b} by pdf page", "", ", ".join(f"p. {p}: {k}" for p, k in sorted(per.items()))]
    L += ["", "## Ten of each (the first ten in page order)"]
    for b in BINS:
        L += ["", f"### {b}", ""]
        for r in sorted((r for r in rows if r["bin"] == b), key=lambda r: page_key(r["id"]))[:10]:
            d = "; ".join(f"{v or '∅'} / {k or '∅'} ({x}, {who})" for x, who, v, k in r["words"] if v or k)
            L.append(f"- `{r['id']}` VN «{r['ours']}» · kraken «{r['kraken']}» · Tesseract «{r['tesseract'] or '—'}»"
                     + (f" · {d}" if d else ""))
    L += ["", "## vn-lacks: printed lines where our text has nothing, by pdf page", ""]
    lacks = collections.defaultdict(list)
    for r in rows:
        if r["bin"] == "vn-lacks":
            lacks[page_key(r["id"])[0]].append(r)
    for p, rs in sorted(lacks.items()):
        L.append(f"- p. {p} ({len(rs)}): " + " · ".join(f"{r['id'].split('-', 2)[2]} «{r['kraken']}»" for r in rs))
    (out / "triage.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def annotate(dirs):
    """After line_review build: row 1 of each card is kraken's (say so), Tesseract's line
    as row 3 where it differs, and the place the sort found as the card's note."""
    rows = {json.loads(l)["id"]: json.loads(l) for l in open(W / "triage-1212/triage.jsonl", encoding="utf-8")}
    for d in map(Path, dirs):
        q = json.loads((d / "queue.json").read_text(encoding="utf-8"))
        for e in q["entries"]:
            r = rows[e["id"]]
            e["alt_name"] = "kraken"
            t = (r["tesseract"] or "").split()
            if t and t != [w for w, _ in e["ocr"]]:
                e["alt2"], e["alt2_name"] = t, "tesseract"
            e["note"] = diff_note(r)
        (d / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0), encoding="utf-8")
        print(f"{d.name}: {len(q['entries'])} cards annotated")


# ---------- self-test ----------

def L(lid, ours, kr, te=None, op=None):
    return {"id": lid, "ours": ours, "print": kr, "tess": te, "opus": op}


def selftest():
    A, B, C = "t1-p0100-L-01", "t1-p0100-L-02", "t1-p0100-L-03"
    cases = [
        # written first: both readers against VN must never land in noise, however loosely
        # Tesseract's e for æ would match VN's ae
        ("both readers against VN never noise", [L(A, "praesentare ipsum", "presentare ipsum", "presentare ipsum")], "vn-suspect"),
        ("both readers against VN, plain", [L(A, "per causis, quae vera", "per causis, quæ vere", "per causis, que vere")], "vn-suspect"),
        ("Opus with kraken against VN outranks Tesseract with VN", [L(A, "ut dicit", "ut dicat", "ut dicit", "ut dicat")], "vn-suspect"),
        ("a word VN doubles: both readers lack it", [L(A, "ut ex aliis et", "ut ex aliis", "ut ex aliis"),
                                                     L(B, "et ratio", "et ratio")], "vn-suspect"),
        ("noise: kraken alone", [L(A, "pio, scilicet conversione alicuius pro-", "pio, scilicet converione alicuius pro-",
                                   "pio, scilicet conversione alicuius pro-")], "noise"),
        ("noise: Tesseract's z for æ", [L(A, "nis completae, scilicet", "nis compleiæ, scilicet", "nis completz, scilicet")], "noise"),
        ("noise: a gutter speck kraken reads", [L(A, "ad esse vel", "ad esse vel o", "ad esse vel")], "noise"),
        ("split: three readings", [L(A, "nobis a cognoscibili", "nobis a cognescihili", "nobis a eognoseibili")], "split"),
        ("split: no Tesseract", [L(A, "nobis a cognoscibili", "nobis a cognescihili")], "split"),
        ("noise by Opus where Tesseract has none", [L(A, "nobis a cognoscibili", "nobis a cognescihili", None,
                                                      "nobis a cognoscibili,")], "noise"),
        ("break: a word VN sets on this line, the print on the next",
         [L(A, "tionis, ut ex aliis. Constat", "tionis, ut ex aliis.", "tionis, ut ex aliis."),
          L(B, "ratio est", "Constat ratio est")], "break"),
        ("break: a different hyphen split", [L(A, "totum compo-", "totum composi-", "totum composi-"),
                                             L(B, "situm est", "tum est")], "break"),
        ("break: VN whole, the print split, a speck before the second half",
         [L("t1-p0816-R-02", "est secundum ordinem", "est secundum ordi-", "est secundum ordi-"),
          L("t1-p0816-R-03", "causandi, secunda", "r nem causandi, secunda")], "break"),
        ("break: the second half, seen from its own line",
         [L("t1-p0816-R-02", "est secundum ordinem", "est secundum ordi-"),
          L("t1-p0816-R-03", "causandi, secunda", "r nem causandi, secunda", "nem causandi, secunda")], "break", 1),
        ("break: a scrap of the other column before the second half",
         [L("t1-p0755-R-03", "Unde etiam confirmatur,", "Unde etiam confirma-", "Unde etiam confirma-"),
          L("t1-p0755-R-04", "quia intelligere", "si tur, quia intelligere", "[5 tur, quia intelligere")], "break"),
        ("a split word misread is compared whole", [L(A, "aut per eff-", "aut per eli-", "aut per effi-"),
                                                    L(B, "icientiam visionis", "cientiam visionis", "cientiam visionis")], "noise"),
        ("break: a number VN sets at the line before's end",
         [L(A, "dicit S. Thomas 1.", "dicit S. Thomas"), L(B, "Contra Gent. cap. 55.", "1. Contra Gent. cap. 55.",
                                                        "1. Contra Gent. cap. 55.")], "break", 1),
        ("margin number fused on a fifth line", [L("t1-p0704-L-49", "potentiam. Ergo signum attingitur a",
                                                   "potentiam. Ergo signum attingitur aso", "potentiam. Ergo attinpitur a 5o")], "noise"),
        ("margin number on its own", [L("t1-p0324-L-49", "Ergo non exigit distinctum", "Ergo non exigit distinctum 5o",
                                        "Ergo non exigit distinctum 5o")], "noise"),
        ("note number fused for VN's †", [L("t1-p0548-R-31", "art. 3. ad 2.†, ubi in-", "art. 3. ad 2.1, ubi in-",
                                            "art. 3. ad 2.3, ubi in-")], "noise"),
        ("note number apart for VN's †", [L(A, "cap. de Proprio in fine.† Videri etiam", "cap. de Proprio in fine 1. Videri etiam",
                                            "cap. de Proprio in fine 1. Videri etiam")], "noise"),
        ("a citation number after a † word stays", [L(A, "in fine.† 2. Videri", "in fine 2. Videri", "in fine 2. Videri")], "punct-only"),
        ("punct-only", [L(A, "Ergo, signum", "Ergo signum;", "Ergo signum")], "punct-only"),
        ("a margin number fused to the first half of a split word, on the line before",
         [L("t1-p0636-L-44", "eiusdem quid-", "eiusdem quid-", "eiusdem quid-4s"),
          L("t1-p0636-R-00", "itatis et generis", "ditatis et generis", "ditatis et generis")], "vn-suspect", 1),
        ("margin number fused to a number on an R line", [L("t1-p0810-R-14", "26.† Et sic est", "126.⁴ Et sic est",
                                                          "1526.4 Et sic est")], "noise"),
        ("a digit after a word VN does not mark: a note number VN may lack", [L(A, "in hoc puncto.", "in hoc puncto.3",
                                                                                 "in hoc puncto.")], "split"),
        ("words run together are spacing", [L(A, "oppositum autem etiam est", "oppositumautemetiamest",
                                              "oppositumautemetiam est")], "noise"),
        ("words run together in VN, apart in both readers", [L(A, "quamvis sit", "quam vis sit", "quam vis sit")], "vn-suspect"),
        ("u/v, i/j, case are not readings", [L(A, "Vnde Iesus,", "unde jesus;", "unde jesus;")], "punct-only"),
        ("vn-lacks", [L("t1-p0033-L-02", "", "Index syntheticus", "Index")], "vn-lacks"),
    ]
    bad = 0
    for name, lines, want, *at in cases:
        i = at[0] if at else 0
        got, wb = sort_line(lines[i], lines[i - 1] if i > 0 else None, lines[i + 1] if i + 1 < len(lines) else None)
        if got != want:
            bad += 1
            print(f"FAIL {name}: got {got}, want {want}  {wb}")
    print(f"selftest: {len(cases) - bad}/{len(cases)} pass")
    return bad == 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--selftest", action="store_true")
    p.add_argument("--status", default=str(W / "triage-1212/line-status-t1.snapshot.jsonl"))
    p.add_argument("--kraken", default=str(W / "triage-1212/cmp-kraken-lines.snapshot.jsonl"))
    p.add_argument("--tess", default=str(W / "cmp/lines.jsonl"))
    p.add_argument("--out", default=str(W / "triage-1212"))
    p.add_argument("--annotate", nargs="+", metavar="QDIR", help="after line_review build: name the rows, add Tesseract's")
    a = p.parse_args(argv)
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.annotate:
        return annotate(a.annotate)
    rows, how, n = run(a)
    write(rows, how, n, Path(a.out), Path(a.kraken), Path(a.status))


if __name__ == "__main__":
    main()
