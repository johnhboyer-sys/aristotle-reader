"""Breaks sweep: what a line-by-line comparison cannot see (tome 1).  A finder, never a fixer.

    python3 -I docs/jst/sweeps/break_sweep.py            # run all four checks, write breaks/*.jsonl
    python3 -I docs/jst/sweeps/break_sweep.py --selftest # planted cases must be found; clean text must not

Sources, per printed line, in reading order (headings and empty lines break the run):
  ours = our text (VN with ledger corrections); kr = kraken's print reading; op = Opus 5.5 cold read.
Checks (one JSONL each, in scan/work/sweeps/breaks/):
  1 dittography.jsonl  last word of a line repeated as the next line's first word; a short word
                       the print has and ours lacks (or the reverse) at a line edge
  2 hyphen.jsonl       hyphen joins that are no word; unprinted hyphens (with the line's right edge);
                       syllable division against the Latin rule (clear breaches only)
  3 case.jsonl         lowercase after a full stop that ends a sentence; capital after a comma
  4 quotes.jsonl       « » „ ” counts per paragraph where the sources differ
Also written: abbreviations-provisional.json, summary.json.
"""
import json, re, sys, unicodedata, statistics, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
VN = Path("sources/john-of-st-thomas-vetera-novis")
S = VN / "scan/work"
OUT = S / "sweeps/breaks"
SRC = ("ours", "kr", "op")
FNMARK = "†¹²³⁴⁵⁶⁷⁸⁹⁰*"
OPEN_Q, CLOSE_Q = "«„“‹", "»”’›"

_L = None


def lex():
    global _L
    if _L is None:
        sys.path.insert(0, str(S / "ww"))
        import wwlex
        _L = wwlex.Lex()
    return _L


def fold(w):
    w = unicodedata.normalize("NFD", w.lower().replace("æ", "ae").replace("œ", "oe"))
    return "".join(c for c in w if c.isalpha())


def clean_tokens(text):
    out = []
    for t in (text or "").split():
        t = t.rstrip(FNMARK)
        if t and any(c.isalnum() for c in t) or t in ("-",):
            out.append(t)
    return out


def core(t):
    """letters of a token, ends stripped of punctuation, kept as printed case"""
    return re.sub(r"^[^\w]+|[^\w]+$", "", t.replace("æ", "ae").replace("Æ", "Ae").replace("œ", "oe"))


# ---------------------------------------------------------------- data

def load(limit_ids=None):
    rows = [json.loads(l) for l in open(S / "line-status-t1.jsonl")]
    boxes = {}
    for l in open(S / "cmp-kraken/lines.jsonl"):
        d = json.loads(l)
        if d["tome"] == "t1":
            boxes[d["id"]] = d["lbox"]
    mis = set()
    for r in json.load(open(S / "llm-read/t1/audit/miskeyed.json"))["rows"]:
        mis.update(r["ids"])
    op = {}
    for l in open(S / "llm-read/t1/read.jsonl"):
        d = json.loads(l)
        k = d["id"]
        if k not in mis and k not in op:
            op[k] = d["text"]
    return rows, boxes, op


def build_lines(rows, boxes, op):
    lines, reset = [], True
    for r in rows:
        if r["status"] in ("heading", "empty") or not r["ours"].strip():
            reset = True
            continue
        i = r["id"]
        lines.append({"id": i, "page": int(i.split("-")[1][1:]), "col": i.split("-")[2],
                      "ours": r["ours"], "kr": r["print"], "op": op.get(i),
                      "box": boxes.get(i), "reset": reset, "status": r["status"]})
        reset = False
    return lines


def pairs(lines, a, b):
    """consecutive lines, run unbroken, both having text in sources a and b"""
    for i in range(len(lines) - 1):
        A, B = lines[i], lines[i + 1]
        if B["reset"] or A[a] is None or B[b] is None:
            continue
        yield i, A, B


# ---------------------------------------------------------------- check 1

def check_dittography(lines, stats):
    rows = []
    for i in range(len(lines) - 1):
        A, B = lines[i], lines[i + 1]
        if B["reset"]:
            continue
        stats["pairs"] += 1
        seen, absent = {}, {}
        word = None
        for s in SRC:
            if A[s] is None or B[s] is None:
                continue
            ta, tb = clean_tokens(A[s]), clean_tokens(B[s])
            if not ta or not tb:
                continue
            la, fb = ta[-1], tb[0]
            ca, cb = fold(la), fold(fb)
            ok = (len(ca) >= 2 and ca == cb and la[-1].isalpha() and fb[0].isalpha())
            if ok:
                seen[s] = [la, fb]
                word = ca
            else:
                absent[s] = [la, fb]
        if seen:
            kind = ("ours-only" if set(seen) == {"ours"} else
                    "print-only" if "ours" not in seen else "ours+print")
            rows.append({"check": "dittography", "kind": kind, "ids": [A["id"], B["id"]], "word": word,
                         "cross_col": A["col"] != B["col"] or A["page"] != B["page"],
                         "repeat_in": seen, "no_repeat_in": absent,
                         "note": {"ours-only": "VN error candidate", "print-only": "print shows a repeat ours lacks "
                                  "(OCR doubling or ours dropped it)", "ours+print": "misprint candidate (print agrees)"}[kind]})
    # haplography: one short word extra at a line edge, the rest matching
    for k, A in enumerate(lines):
        for p in ("kr", "op"):
            if A[p] is None:
                continue
            ta, tb = clean_tokens(A["ours"]), clean_tokens(A[p])
            fa, fb = [fold(t) for t in ta], [fold(t) for t in tb]
            if len(fa) < 3 or len(fb) < 3 or fa == fb:
                continue
            stats["edge_lines_compared"] += 1
            for side, extra_in, longer, shorter, lt in (
                    ("end", p, fb, fa, tb), ("end", "ours", fa, fb, ta),
                    ("start", p, fb, fa, tb), ("start", "ours", fa, fb, ta)):
                if len(longer) != len(shorter) + 1:
                    continue
                if side == "end" and longer[:-1] == shorter:
                    w = longer[-1]; wr = lt[-1]
                elif side == "start" and longer[1:] == shorter:
                    w = longer[0]; wr = lt[0]
                else:
                    continue
                if not (1 <= len(w) <= 4):
                    continue
                # a word that only moved across the break is not a loss
                nb = lines[k + 1] if k + 1 < len(lines) and not lines[k + 1]["reset"] else None
                pv = lines[k - 1] if k > 0 and not A["reset"] else None
                other = "ours" if extra_in != "ours" else p
                if side == "end" and nb and nb[other] and clean_tokens(nb[other]) and fold(clean_tokens(nb[other])[0]) == w:
                    stats["edge_shifts_dropped"] += 1; continue
                if side == "start" and pv and pv[other] and clean_tokens(pv[other]) and fold(clean_tokens(pv[other])[-1]) == w:
                    stats["edge_shifts_dropped"] += 1; continue
                rows.append({"check": "dittography", "kind": "edge-word-" + ("print-extra" if extra_in != "ours" else "ours-extra"),
                             "ids": [A["id"]], "side": side, "word": wr, "print_source": p,
                             "ours": A["ours"], "print": A[p],
                             "note": ("print has a short word ours lacks (haplography in VN, or print noise)"
                                      if extra_in != "ours" else "ours has a short word the print lacks (VN extra, or print lost it)")})
    return rows


# ---------------------------------------------------------------- check 2

PREFIX = set("""ab abs ad ante anti circum co col com con cor contra cum de dis di dif e ex extra in il im ir inter intra intro
ob oc of op per post prae pre praeter pro prae re red retro se sub subter suc suf sug sup super supra trans tra ultra
quam quo ni nisi nec non et""".split())
STOPS, LIQ = set("bcdgptf"), set("lr")
VOW = set("aeiouyAO")
DIGRAPH = {("c", "h"), ("p", "h"), ("t", "h"), ("r", "h")}


def units(w):
    """lowercase word, ae/oe -> A/O; qu and ch ph th rh stay single units"""
    w = fold(w)
    w = w.replace("ae", "A").replace("oe", "O")
    return w


def split_category(h, r):
    """h = part before the hyphen, r = rest of the word on the next line; both letters only.
    returns (category, is_breach)"""
    hu, ru = units(h), units(r)
    if not hu or not ru:
        return "empty", False
    hf, rf = fold(h), fold(r)
    cat, breach = _split_category(h, r)
    if breach and (hf in PREFIX or (len(hf) >= 4 and len(rf) >= 4 and lex().ok(hf) and lex().ok(rf))):
        return "compound-by-parts", False
    return cat, breach


def _split_category(h, r):
    hu, ru = units(h), units(r)
    a, b = hu[-1], ru[0]
    if a == "q":
        return "q|u", True
    if (a, b) in DIGRAPH and (len(hu) == 1 or hu[-2] in VOW or True):
        return "digraph-split", True
    if a in VOW and b in VOW:
        if (a == "a" and b in "eu") or (a == "o" and b == "e"):
            return "diphthong-split", True
        return "hiatus", False
    if a in VOW:                      # V | C...
        if b in "xz":
            return "V|x", False
        i = 0
        cl = []
        while i < len(ru) and ru[i] not in VOW:
            if ru[i] == "q" and i + 1 < len(ru) and ru[i + 1] == "u":
                cl.append("qu"); i += 2
            elif i + 1 < len(ru) and (ru[i], ru[i + 1]) in DIGRAPH:
                cl.append(ru[i:i + 2]); i += 2
            else:
                cl.append(ru[i]); i += 1
        if len(cl) <= 1:
            return "V|CV", False
        if len(cl) == 2 and cl[0] in STOPS and cl[1] in LIQ:
            return "V|stop+liquid", False
        if cl[0] == "s":
            return "V|s+C", False     # counted apart: the school rule differs; Reiser's own practice is tallied
        return "V|CC", True
    # h ends in a consonant
    if b in VOW:
        return "VC|V", True
    if a in STOPS and b in LIQ and len(hu) >= 2 and hu[-2] in VOW:
        return "stop|liquid", True
    if a == "s":
        return "s|C", False
    return "C|C", False


def vn_vocab():
    """words of VN's t1 text (whole words, no line breaks); a form seen twice or more counts as VN's"""
    import glob
    sys.path.insert(0, str(HERE))
    from marks_sweep import strip_notes
    v = collections.Counter()
    for f in glob.glob(str(VN / "*artis-logicae.la-en.json")):
        def walk(xs):
            for sec in xs:
                yield sec
                yield from walk(sec.get("children") or [])
        for sec in walk(json.load(open(f))["sections"]):
            for w in re.findall(r"[^\W\d_]+", strip_notes((sec.get("texts") or {}).get("la") or "")):
                v[fold(w)] += 1
    return collections.Counter({k: n for k, n in v.items() if n >= 2})


def clean_join_parts(ta_last, tb_first):
    half = core(ta_last.rstrip("-"))
    rest = core(tb_first)
    return half, rest


def check_hyphen(lines, stats, vocab, tally):
    L = lex()
    from sys import maxsize
    ok = lambda w: bool(w) and (L.ok(w) or vocab.get(fold(w), 0) > 0)
    # right edge of the usual line, per page and column
    edge = {}
    byc = collections.defaultdict(list)
    for l in lines:
        if l["box"]:
            byc[(l["page"], l["col"])].append(l["box"][2])
    for k, v in byc.items():
        v.sort()
        edge[k] = v[int(0.8 * (len(v) - 1))]
    rows = []
    for i in range(len(lines) - 1):
        A, B = lines[i], lines[i + 1]
        if B["reset"]:
            continue
        stats["pairs"] += 1
        joined = {}
        for s in SRC:
            if A[s] is None or B[s] is None:
                continue
            ta, tb = clean_tokens(A[s]), clean_tokens(B[s])
            if not ta or not tb:
                continue
            joined[s] = (ta, tb)
        # --- 2a/2c: lines ending in a hyphen
        hy = {s: v for s, v in joined.items() if v[0][-1].endswith("-") and len(v[0][-1]) > 1}
        parts = {}
        for s, (ta, tb) in hy.items():
            half, rest = clean_join_parts(ta[-1], tb[0])
            if half and rest and half[0].isalpha() and "-" not in half + rest:
                parts[s] = (half, rest)
        cats = {}
        for s, (half, rest) in parts.items():
            stats["hyphen_splits_" + s] += 1
            cats[s] = split_category(half, rest)
            tally[s][cats[s][0]] += 1
        # 2a: a print join that is no word
        jn = {s: h + r for s, (h, r) in parts.items()}
        bad = [s for s in ("kr", "op") if s in jn and not ok(jn[s])]
        if bad:
            ours_j = jn.get("ours")
            ours_ok = None if ours_j is None else ok(ours_j)
            same = ours_j is not None and fold(ours_j) == fold(jn[bad[0]])
            kind = ("join-nonword-print-and-ours-agree" if same else "join-nonword-ours-differs" if ours_j else "join-nonword-ours-has-no-hyphen")
            kind += "-kr+op" if len(bad) == 2 else "-" + bad[0] + "-only"
            rows.append({"check": "hyphen", "kind": kind, "ids": [A["id"], B["id"]], "joins": jn, "ours_join_is_word": ours_ok,
                         "ours": [A["ours"], B["ours"]], "kr": [A["kr"], B["kr"]]})
        # 2c: syllable division, one row a pair of lines
        br = [s for s in SRC if s in cats and cats[s][1]]
        if br:
            first = br[0]
            halves = {s: parts[s][0] + "-|" + parts[s][1] for s in parts}
            rows.append({"check": "hyphen", "kind": "syllable-" + cats[first][0], "source": first, "breach_in": br,
                         "ids": [A["id"], B["id"]], "splits": halves,
                         "splits_agree": len({fold(parts[s][0]) for s in parts}) == 1})
        # --- 2b: no hyphen, two non-words that join into a word
        for s, (ta, tb) in joined.items():
            if s in hy:
                continue
            w1, w2 = core(ta[-1]), core(tb[0])
            if len(w1) < 2 or len(w2) < 2 or not w1[0].isalpha() or not w2[0].isalpha():
                continue
            if re.search(r"[.,;:?!»”)]$", ta[-1]):
                continue
            stats["nohyphen_pairs_" + s] += 1
            if ok(w1) or ok(w2) or not ok(w1 + w2):
                continue
            rows.append(unprinted(A, B, s, w1, w2, edge, joined))
    return rows


def unprinted(A, B, s, w1, w2, edge, joined):
    row = {"check": "hyphen", "kind": "unprinted-hyphen", "ids": [A["id"], B["id"]], "source": s,
           "words": [w1, w2], "join": w1 + w2,
           "hyphen_in": {t: bool(v[0][-1].endswith("-")) for t, v in joined.items()},
           "ours": [A["ours"], B["ours"]]}
    if A["box"]:
        x0, y0, x1, y1 = A["box"]
        e = edge.get((A["page"], A["col"]))
        cw = (x1 - x0) / max(1, len(A["kr"]))
        row.update({"line_right_x": x1, "column_usual_right_x": e, "short_px": (e - x1) if e else None,
                    "short_in_chars": round((e - x1) / cw, 2) if e and cw else None})
    return row


# ---------------------------------------------------------------- check 3

def stream(lines, src):
    """list of (line_idx, token), hyphen joins merged, broken at resets"""
    toks, seg = [], []
    segs = []
    for k, l in enumerate(lines):
        if l["reset"] and seg:
            segs.append(seg); seg = []
        if l[src] is None:
            if seg:
                segs.append(seg); seg = []
            continue
        ts = clean_tokens(l[src])
        for j, t in enumerate(ts):
            if seg and seg[-1][2] and j == 0 and seg[-1][0] == k - 1:
                prev = seg[-1]
                seg[-1] = (prev[0], prev[1][:-1] + t, False)
                continue
            seg.append((k, t, j == len(ts) - 1 and t.endswith("-") and len(t) > 1))
    if seg:
        segs.append(seg)
    return segs


def tail_stop(t):
    t2 = re.sub(r"[»”’)\]›]+$", "", t)
    return t2[-1] if t2 and t2[-1] in ".,;:?!" else ""


def head_alpha(t):
    t2 = re.sub(r"^[«„“‹(\[‘]+", "", t)
    return t2


def is_exempt_abbr(t):
    c = core(t)
    return bool(re.fullmatch(r"\d+|[A-Za-z]|[ivxlcdmIVXLCDM]+", c))


SEED = ("etc. ibid. viz. vid. seq. sq. cap. art. lib. disp. lect. text. ff. sc. scil. cf. cfr. n. nn. p. pp. praes. resp. "
        "arg. obj. concl. prop. dist. sect. tract. cit. loc. num. dub. quaest. q. c. l. v. S. D. Metaph. Phys.").split()


def abbreviations(streams_ours):
    n_low, n_all = collections.Counter(), collections.Counter()
    for seg in streams_ours:
        for (k1, t1, _), (k2, t2, _) in zip(seg, seg[1:]):
            if tail_stop(t1) != ".":
                continue
            h = head_alpha(t2)
            if not h or not h[0].isalpha():
                continue
            key = fold(core(t1)) + "."
            n_all[key] += 1
            if h[0].islower():
                n_low[key] += 1
    out = {k: {"followed_lower": n_low[k], "all": n_all[k], "from": "text"} for k in n_all
           if n_low[k] >= 3 and n_low[k] / n_all[k] > 0.5}
    for k in SEED:
        key = fold(k) + "."
        out.setdefault(key, {"followed_lower": n_low[key], "all": n_all[key], "from": "seed"})
    return out


VOCAB = {}


def truncated(c):
    """a capitalised or lowercase stem that is no word at all ('Quodlib', 'Generat'): a cut-off abbreviation"""
    f = fold(c)
    return len(f) >= 3 and not lex().ok(f) and VOCAB.get(f, 0) == 0


def case_flags(streams, abbr, cap_ratio):
    """{(line_idx, fold w1, fold w2): (kind, raw w1, raw w2)}"""
    out = {}
    for seg in streams:
        for (k1, t1, _), (k2, t2, _) in zip(seg, seg[1:]):
            st = tail_stop(t1)
            h = head_alpha(t2)
            if not st or not h or not h[0].isalpha():
                continue
            c1, c2 = core(t1), core(t2)
            key = (k1, fold(c1), fold(c2))
            if st in ".?!" and h[0].islower():
                if st == "." and (fold(c1) + "." in abbr or is_exempt_abbr(t1) or truncated(c1)):
                    continue
                out[key] = ("lower-after-stop", t1, t2)
            elif st == "," and h[0].isupper() and len(c2) > 1 and not c2.isupper() and fold(c2) in cap_ratio:
                out[key] = ("capital-after-comma", t1, t2)
    return out


def find_pair(streams, k, f1, f2):
    for seg in streams:
        for (k1, t1, _), (k2, t2, _) in zip(seg, seg[1:]):
            if abs(k1 - k) <= 1 and fold(core(t1)) == f1 and fold(core(t2)) == f2:
                return t1 + " " + t2
    return None


def check_case(lines, stats, abbr_file=None):
    ss = {s: stream(lines, s) for s in SRC}
    abbr = abbreviations(ss["ours"])
    if abbr_file:
        abbr_file.update(abbr)
    # words that are lowercase far more often than capitalised mid-sentence
    low, cap = collections.Counter(), collections.Counter()
    for seg in ss["ours"]:
        for j, (k, t, _) in enumerate(seg):
            c = core(t)
            if not c or not c[0].isalpha():
                continue
            f = fold(c)
            if c[0].islower():
                low[f] += 1
            elif j > 0 and tail_stop(seg[j - 1][1]) in (",", ";", ":", "") and len(c) > 1:
                cap[f] += 1
    cap_ratio = {f for f in low if low[f] >= 3 and cap[f] <= 0.1 * low[f]}
    stats["tokens_ours"] = sum(len(s) for s in ss["ours"])
    stats["abbreviations"] = len(abbr)
    flags = {s: case_flags(ss[s], abbr, cap_ratio) for s in SRC}
    stats["flags_ours"], stats["flags_kr"], stats["flags_op"] = (len(flags[s]) for s in SRC)
    keys = {}
    for s in SRC:
        for k, v in flags[s].items():
            keys.setdefault(k, {})[s] = v
    rows = []
    for (k, f1, f2), by in keys.items():
        l = lines[k]
        kind = next(iter(by.values()))[0]
        seen = {}
        for s in SRC:
            if s in by:
                seen[s] = by[s][1] + " " + by[s][2]
            else:
                seen[s] = find_pair(ss[s], k, f1, f2)
        flagged = sorted(by)
        verdict = ("ours-only: print shows the other case or stop (VN error candidate)" if flagged == ["ours"] else
                   "print-only: ours differs (print OCR error or Reiser misprint)" if "ours" not in flagged else
                   "ours and print agree: legitimate or misprint candidate")
        rows.append({"check": "case", "kind": kind, "ids": [l["id"]], "flagged_in": flagged, "reading": seen,
                     "verdict_hint": verdict, "ours_line": l["ours"]})
    return rows, abbr


# ---------------------------------------------------------------- check 4

def paragraphs(lines):
    """split the unbroken run into paragraphs: a short previous line or an indented line starts one"""
    cols = collections.defaultdict(list)
    for l in lines:
        if l["box"]:
            cols[(l["page"], l["col"])].append(l["box"])
    geo = {}
    for k, bs in cols.items():
        x1s = sorted(b[2] for b in bs)
        x0s = sorted(b[0] for b in bs)
        geo[k] = (x0s[int(0.3 * (len(x0s) - 1))], x1s[int(0.85 * (len(x1s) - 1))])
    paras, cur = [], []
    prev = None
    for l in lines:
        newp = l["reset"]
        if prev and not newp and l["box"] and prev["box"]:
            g = geo[(prev["page"], prev["col"])]
            g2 = geo[(l["page"], l["col"])]
            cw = (prev["box"][2] - prev["box"][0]) / max(1, len(prev["kr"]))
            if (g[1] - prev["box"][2]) > 2 * cw or (l["box"][0] - g2[0]) > 2 * cw:
                newp = True
        if newp and cur:
            paras.append(cur); cur = []
        cur.append(l)
        prev = l
    if cur:
        paras.append(cur)
    return paras


def qcount(text):
    return {"«": text.count("«"), "»": text.count("»"), "„": text.count("„"), "”": text.count("”")}


def check_quotes(lines, stats):
    rows = []
    ps = paragraphs(lines)
    stats["paragraphs"] = len(ps)
    for p in ps:
        if any(l["kr"] is None for l in p):
            continue
        cnt = {}
        for s in SRC:
            if any(l[s] is None for l in p):
                continue
            cnt[s] = qcount(" ".join(l[s] for l in p))
        if "ours" not in cnt or len(cnt) < 2:
            continue
        stats["paragraphs_compared"] += 1
        bal = lambda c: (c["«"] - c["»"], c["„"] - c["”"])
        differs = [s for s in cnt if s != "ours" and cnt[s] != cnt["ours"]]
        if not differs:
            continue
        ob = bal(cnt["ours"])
        kinds = []
        if ob != (0, 0):
            kinds.append("ours-unbalanced")
        for s in differs:
            if bal(cnt[s]) != (0, 0):
                kinds.append(s + "-unbalanced")
        rows.append({"check": "quotes", "kind": "+".join(kinds) or "counts-differ-both-balanced",
                     "ids": [p[0]["id"], p[-1]["id"]], "lines": len(p), "counts": cnt, "differs": differs})
    return rows


# ---------------------------------------------------------------- selftest

def L_(i, ours, kr=None, op=None, reset=False, col="L", page=1, box=None):
    return {"id": i, "page": page, "col": col, "ours": ours, "kr": ours if kr is None else kr,
            "op": op, "box": box, "reset": reset, "status": "same"}


def selftest(null=False):
    f = {"n": 0}

    def ok(cond, msg):
        f["n"] += 1
        print(("ok   " if cond else "FAIL ") + msg)
        if not cond:
            f["bad"] = f.get("bad", 0) + 1

    run = (lambda fn, *a: []) if null else (lambda fn, *a: fn(*a))
    st = collections.Counter
    # 1 dittography: planted repeat across a break
    ls = [L_("a1", "dicit quod et", reset=True), L_("a2", "et omnis homo est"), L_("a3", "animal rationale")]
    r = run(check_dittography, ls, st())
    ok(any(x["kind"] == "ours+print" and x["word"] == "et" for x in r), "dittography: planted 'et | et' found")
    ls2 = [L_("b1", "dicit quod", kr="dicit quod et", reset=True), L_("b2", "et omnis homo", kr="et omnis homo")]
    r = run(check_dittography, ls2, st())
    ok(any(x["kind"] == "print-only" for x in r), "dittography: repeat only in print reported as print-only")
    ls3 = [L_("c1", "dicit quod et", reset=True), L_("c2", "omnis homo est"), L_("c3", "bonum")]
    r = run(check_dittography, ls3, st())
    ok(not any(x["kind"] != "x" and x["ids"][0] == "c1" for x in r) or null, "dittography: clean text gives none")
    ls4 = [L_("d1", "ergo omnis homo animal est", kr="ergo omnis homo animal est ut", reset=True), L_("d2", "bonum est")]
    r = run(check_dittography, ls4, st())
    ok(any(x["kind"] == "edge-word-print-extra" and x["word"] == "ut" for x in r), "haplography: print-extra 'ut' at the edge found")
    ls5 = [L_("e1", "ergo omnis homo animal est", kr="ergo omnis homo animal est ut", reset=True), L_("e2", "ut bonum est", kr="bonum est")]
    r = run(check_dittography, ls5, st())
    ok(not any(x["kind"].startswith("edge-word") and x["ids"] == ["e1"] for x in r) or null, "haplography: a word that only moved across the break is dropped")
    # 2 hyphens
    vocab = collections.Counter({"propositio": 5, "terminus": 5})
    tally = collections.defaultdict(collections.Counter)
    h1 = [L_("h1", "ergo ter-", kr="ergo ter-", reset=True), L_("h2", "mimus est"), ]
    r = run(check_hyphen, h1, st(), vocab, tally)
    ok(any(x["kind"].startswith("join-nonword") for x in r), "hyphen: 'ter-|mimus' joins to a non-word")
    h2 = [L_("h3", "dicitur concep", reset=True), L_("h4", "tionem est")]
    r = run(check_hyphen, h2, st(), vocab, tally)
    ok(any(x["kind"] == "unprinted-hyphen" and x["join"] == "conceptionem" for x in r), "hyphen: unprinted hyphen 'concep|tionem' found")
    h3 = [L_("h5", "bonum est", reset=True), L_("h6", "ergo malum")]
    r = run(check_hyphen, h3, st(), vocab, tally)
    ok(not r or null, "hyphen: ordinary words give none")
    for half, rest, cat in (("prim", "o", "VC|V"), ("te", "rminus", "V|CC"), ("pat", "ris", "stop|liquid"),
                            ("syl", "logismus", "C|C")):
        c, b = (None, None) if null else split_category(half, rest)
        ok(c == cat, f"syllable: {half}-|{rest} -> {cat}")
    c, b = split_category("sub", "iecto") if not null else (None, True)
    ok(not b, "syllable: prefix 'sub-|iecto' is a compound, not a breach")
    c, b = split_category("ter", "mini") if not null else (None, True)
    ok(not b, "syllable: 'ter-|mini' is lawful")
    # 3 case
    cs = [L_("k1", "est ratio. et sic", reset=True), L_("k2", "q. ut dicitur. quod bonum"), L_("k3", "Item aliud.")]
    cs = [dict(x, op=x["ours"]) for x in cs]
    r, ab = run(lambda *a: (check_case(*a)), cs, st()) if not null else ([], {})
    ok(any(x["kind"] == "lower-after-stop" and x["reading"]["ours"].startswith("ratio.") for x in r), "case: lowercase after 'ratio.' flagged")
    ok(any(x["kind"] == "lower-after-stop" and "dicitur." in x["reading"]["ours"] for x in r), "case: lowercase after 'dicitur.' flagged")
    ok(not any("q." in x["reading"]["ours"] for x in r), "case: 'q. ut' (abbreviation form, exempt single letter) not flagged")
    # abbreviation learned from the text: 'art.' followed by lowercase 3+ times
    ab_lines = [L_(f"m{i}", "ut dicitur art. praecedenti", reset=(i == 0)) for i in range(4)]
    ab_lines = [dict(x, op=x["ours"]) for x in ab_lines]
    ss = {"ours": stream(ab_lines, "ours")}
    ok("art." in abbreviations(ss["ours"]) or null, "case: 'art.' learned as an abbreviation from text")
    # 4 quotes
    qs = [L_("q1", "dixit «bonum est", kr="dixit bonum est", reset=True, box=[0, 0, 100, 10]),
          L_("q2", "malum», et", kr="malum », et", box=[0, 0, 100, 10])]
    qs = [dict(x, op=x["ours"]) for x in qs]
    r = run(check_quotes, qs, st())
    ok(any("kr-unbalanced" in x["kind"] for x in r), "quotes: print missing « reported where sources differ")
    qs2 = [L_("q3", "dixit «bonum est", reset=True, box=[0, 0, 100, 10]), L_("q4", "malum », et", box=[0, 0, 100, 10])]
    qs2 = [dict(x, op=x["ours"]) for x in qs2]
    r = run(check_quotes, qs2, st())
    ok(not r or null, "quotes: all sources agree -> none, even if the paragraph is unbalanced")
    print(f"{f['n']} cases, {f.get('bad', 0)} failed")
    return not f.get("bad")


# ---------------------------------------------------------------- main

def write(name, rows):
    with open(OUT / name, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main():
    if "--selftest-null" in sys.argv:
        sys.exit(0 if selftest(null=True) else 1)
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    OUT.mkdir(parents=True, exist_ok=True)
    rows, boxes, op = load()
    lines = build_lines(rows, boxes, op)
    summary = {"body_lines": len(lines), "lines_with_opus": sum(1 for l in lines if l["op"] is not None),
               "lines_with_box": sum(1 for l in lines if l["box"])}
    print("examined:", summary)
    # citations.json from the style agent, if it exists
    cj = Path("docs/jst/style/citations.json")
    summary["citations_json_used"] = cj.exists()

    c = collections.Counter()
    r1 = check_dittography(lines, c)
    write("dittography.jsonl", r1)
    summary["dittography"] = {"examined": dict(c), "counts": dict(collections.Counter(r["kind"] for r in r1))}

    # vocabulary: VN words not at a hyphen break
    vocab = vn_vocab()
    VOCAB.update(vocab)
    c = collections.Counter()
    tally = collections.defaultdict(collections.Counter)
    r2 = check_hyphen(lines, c, vocab, tally)
    # syllable breaches: keep only categories Reiser rarely breaks
    totals = {s: sum(tally[s].values()) for s in SRC}
    rate = {s: {k: v / totals[s] for k, v in tally[s].items()} for s in SRC if totals[s]}
    kept, dropped = [], collections.Counter()
    for r in r2:
        if r["kind"].startswith("syllable-"):
            cat = r["kind"][9:]
            b = set(r["breach_in"])
            if not ("ours" in b or {"kr", "op"} <= b):   # one OCR engine alone is noise
                dropped[("one-reader-only", cat)] += 1
                continue
            if rate.get(r["source"], {}).get(cat, 0) > 0.05:
                dropped[(r["source"], cat)] += 1
                continue
        kept.append(r)
    write("hyphen.jsonl", kept)
    summary["hyphen"] = {"examined": dict(c), "counts": dict(collections.Counter(r["kind"] for r in kept)),
                         "split_categories": {s: dict(tally[s]) for s in SRC},
                         "category_share": {s: {k: round(v, 4) for k, v in rate.get(s, {}).items()} for s in SRC},
                         "breach_categories_not_flagged_because_over_5pct": {f"{a}:{b}": n for (a, b), n in dropped.items()}}

    c = collections.Counter()
    abbr = {}
    r3, abbr = check_case(lines, c)
    write("case.jsonl", r3)
    (OUT / "abbreviations-provisional.json").write_text(json.dumps(
        {"note": "provisional: tokens ending '.' followed by lowercase >50% of the time (>=3 times) in VN t1; "
                 "docs/jst/style/citations.json did not exist when this ran" if not cj.exists() else "citations.json exists; not read",
         "abbreviations": abbr}, ensure_ascii=False, indent=1))
    summary["case"] = {"examined": dict(c), "counts": dict(collections.Counter(
        (r["kind"], "+".join(r["flagged_in"])) .__str__() for r in r3))}

    c = collections.Counter()
    r4 = check_quotes(lines, c)
    write("quotes.jsonl", r4)
    summary["quotes"] = {"examined": dict(c), "counts": dict(collections.Counter(r["kind"] for r in r4))}
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
