"""Tome 1 headings against VN's section titles.

VN keeps headings outside its running text, as section titles (titles.la, section_type,
heading_number), so line-status marks those printed lines "heading" and nothing has compared
them.  For the Reiser-layout edition every printed heading line needs its own checked text.

    python3 -I docs/jst/sweeps/heading_check.py            # writes OUT/blocks.jsonl, OUT/lines.jsonl
    python3 -I docs/jst/sweeps/heading_check.py --selftest
    uv run -q --with pillow python -I docs/jst/sweeps/heading_check.py --crops 50,64   # OUT/crops/, these
                                                       blocks (non-match only, at most 15)

OUT = $S/sweeps/headings.

Heading lines: line-status "heading" lines, and lines in capitals (no lower-case word) joined to
them through empty or number-only lines (a heading line onto which the tome alignment bled a VN
word reads "differ"; a heading subtitle VN keeps in its text reads "same").  A line cut at the
gutter (a centred heading across the page: an L and an R line at one height, touching) is one
row.  Consecutive heading rows make a run; each label row (CAPUT II., QUÆSTIO III., ARTICULUS
PRIMUS., LIBER ..., PRÆLUDIUM ..., APPENDIX, DISPUTATIO ...) starts a block, the rows after it are
its title.  Running heads (kraken's -hNN lines the line build did not keep) are furniture,
listed apart as class running-head.

Blocks and VN's sections (both parts of tome 1, book order) are aligned as two sequences
(dynamic programming, never block by block).  A section's VN text may begin with paragraphs in
capitals that the print sets as part of the heading (liber 4, appendix 1): VN's title is
compared with and without them, and the closer one kept (vn_source "title" or "title+text").
A block no section takes is compared with VN's words on its lines (line-status `ours`) when
VN keeps it in its text (vn_source "text", e.g. SOLVUNTUR ARGUMENTA.); else no-vn-section.

Compare: cal_judge.strict on upper-cased text, quotation marks of every style one mark, line-end
hyphens dropped.  So case is not a difference for the class; it is reported apart (`case`), with
æ against ae (`ae`: VN writes ae, strict cannot see it).  Each reader's difference from VN is
`letters` (fold differs), `punct` (fold equal, strict differs), or `final-punct` (only the mark
at the end of the title differs).  A reader missing a row of a block did not read the block.
A row cut at the gutter is read in halves whose boxes overlap, so a letter can come twice
("ILLUSTRANDU UM"): each reader's text is taken as read or with the repeated letter once,
whichever VN equals (`seam` names the readers so taken).

The class is kraken's and Opus's.  Calamari misreads large capitals (B/R, F/P, E/I) even at conf
0.95: on heading lines where kraken and Opus agree, it differs from them 54 times in 205.  It is
reported (`cal`, `cal_agrees`; a line under conf 0.8 counts as unread), not counted.

Classes: match (kraken and Opus, each that read the block, equal VN's title, label consistent with
section_type + heading_number), vn-differs (readers equal each other, not VN; n_readers says how
many), readers-differ, no-vn-section, no-print-heading (a VN section no block took), running-head.
"""
import collections, difflib, json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/work"
OUT = S / "sweeps/headings"
VN_FILES = [ROOT / f"sources/john-of-st-thomas-vetera-novis/cursus-philosophicus-thomisticus-{p}-pars-artis-logicae.la-en.json"
            for p in ("prima", "secunda")]
sys.path.insert(0, str(ROOT / "docs/jst/review"))
from cal_judge import fold, strict  # noqa: E402
from line_review import page_image  # noqa: E402

CAL_MIN = 0.8
LABELS = ("caput", "quaestio", "articulus", "liber", "praeludium", "appendix", "disputatio")
ORD = {"prim": 1, "secund": 2, "terti": 3, "quart": 4, "quint": 5, "sext": 6, "septim": 7, "octav": 8,
       "non": 9, "decim": 10}
QUOTES = str.maketrans({c: '"' for c in "«»„”“‚‘’\""})


# ---------- text helpers ----------

def roman(s):
    vals = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}
    s = (s or "").replace("u", "v")   # fold writes v as u
    if not s or any(c not in vals for c in s):
        return None
    n = 0
    for a, b in zip(s, s[1:] + " "):
        n += -vals[a] if b in vals and vals[b] > vals[a] else vals[a]
    return n if n > 0 else None


def parse_label(text):
    """(type, number or None) when the whole row is a label, else None."""
    f = fold(text)
    for t in LABELS:
        if f.startswith(t):
            rest = f[len(t):]
            if rest == "":
                return (t, None)
            r = roman(rest)
            if r:
                return (t, r)
            for k, v in ORD.items():
                if rest in (k + "us", k + "a", k + "um"):
                    return (t, v)
    return None


def caps_line(t):
    """Letters, mostly capitals, no lower-case word of two letters or more."""
    letters = [c for c in t if c.isalpha()]
    if len(letters) < 2:
        return False
    if re.search(r"[a-zæœ]{2,}", t):
        return False
    return sum(c.isupper() for c in letters) / len(letters) > 0.6


def no_letters(t):
    return len([c for c in (t or "") if c.isalpha()]) < 2


def join_rows(texts):
    """Rows of a block as one string: a hyphen at a row's end joins the word."""
    out = ""
    for t in texts:
        t = (t or "").strip()
        if not t:
            continue
        if out.endswith("-"):
            out = out[:-1] + t
        else:
            out = (out + " " + t).strip()
    return out


def seam_variants(pieces):
    """A row read in pieces (the halves of a line cut at the gutter): joined as read, and with the
    letters both halves repeat at the seam (one or two; the cut boxes overlap) read once."""
    out = [""]
    for k, p in enumerate(pieces):
        nxt = []
        for o in out:
            nxt.append((o + " " + p).strip())
            if k:
                a, b = re.sub(r"[^A-Za-zÆæŒœ]+$", "", o), p.lstrip()
                for n in (1, 2):
                    if len(a) >= n and len(b) > n and a[-n:].upper() == b[:n].upper() and b[:n].isalpha():
                        nxt.append((o + b[n:]).strip())
        out = nxt[:8]
    return out


def pick(vn, cands):
    """The candidate VN equals, else the one closest to VN."""
    for c in cands:
        if norm(c) == norm(vn):
            return c
    return max(cands, key=lambda c: sim(c, vn))


def norm(t):
    """strict, upper-cased, one quotation mark."""
    return strict((t or "").upper().translate(QUOTES))


def diff_kinds(vn, pr):
    """What separates a reader's title from VN's: [] when equal under norm."""
    kinds = []
    if norm(vn) != norm(pr):
        if fold(vn) != fold(pr):
            kinds.append("letters")
        else:
            a, b = norm(vn), norm(pr)
            strip_end = lambda s: re.sub(r"[^\w]+$", "", s)
            kinds.append("final-punct" if strip_end(a) == strip_end(b) else "punct")
    return kinds


def case_ae(vn, pr):
    k = []
    if norm(vn) == norm(pr) and strict(vn.translate(QUOTES)) != strict(pr.translate(QUOTES)):
        k.append("case")
    if re.search("[æÆœŒ]", pr) and not re.search("[æÆœŒ]", vn):
        k.append("ae")
    return k


def sim(a, b):
    a, b = fold(a), fold(b)
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def clean_vn(t):
    t = re.sub(r"\^\[[^\]]*\]", "", t or "")
    t = re.sub(r"^#+\s*", "", t.strip())
    return re.sub(r"[*_]", "", t).strip()


# ---------- VN sections ----------

def vn_sections(files=VN_FILES):
    out = []

    def walk(ss, part, depth):
        for s in ss:
            text = (s.get("texts") or {}).get("la") or ""
            sub = []
            for para in text.split("\n\n"):
                p = clean_vn(para)
                if p and caps_line(p) and not re.search(r"[a-z]", p):
                    sub.append(p)
                else:
                    break
            out.append({"part": part, "depth": depth, "type": s["section_type"], "number": s.get("heading_number"),
                        "title": clean_vn((s.get("titles") or {}).get("la") or ""), "sub": sub, "sid": s.get("id")})
            walk(s.get("children") or [], part, depth + 1)

    for f in files:
        d = json.load(open(f, encoding="utf-8"))
        walk(d["sections"], f.name.split("-pars-")[0].rsplit("-", 1)[1], 0)
    return out


def vn_candidates(sec):
    """VN's title alone, then with each leading paragraph of capitals its text begins with (those
    paragraphs alone when the first repeats the title, as textus 1 does)."""
    c = [("title", sec["title"])]
    sub = sec["sub"]
    if sub and fold(sub[0]) == fold(sec["title"]):
        sub = sub[1:]
    for k in range(1, len(sub) + 1):
        c.append(("title+text", " ".join([sec["title"]] + sub[:k])))
    return c


# ---------- blocks ----------

def make_rows(lines, box, heading):
    """Rows in reading order: a heading L line and a heading R line at one height that touch at the
    gutter are one row (its L line's place).  Returns [[id, ...], ...]."""
    by_page = collections.defaultdict(list)
    for lid in lines:
        by_page[page_of(lid)].append(lid)
    partner = {}
    for p, ids in by_page.items():
        ls = [i for i in ids if col_of(i) == "L" and heading(i) and i in box]
        rs = [i for i in ids if col_of(i) == "R" and heading(i) and i in box]
        for a in ls:
            for b in rs:
                if b in partner.values():
                    continue
                A, B = box[a], box[b]
                h = min(A[3] - A[1], B[3] - B[1])
                ov = min(A[3], B[3]) - max(A[1], B[1])
                if h > 0 and ov / h > 0.5 and -60 <= B[0] - A[2] <= 30:   # 26 px: LIBER PRIMUS (p. 49); 35 px: two column lines (p. 242)
                    partner[a] = b
                    break
    taken = set(partner.values())
    return [[i] + ([partner[i]] if i in partner else []) for i in lines if i not in taken]


def page_of(i):
    return int(i.split("-")[1][1:])


def col_of(i):
    return i.split("-")[2][0]


def runs_of(rows, is_head, skippable):
    """Runs of consecutive heading rows; skippable rows (empty, numbers) neither join nor break."""
    runs, cur = [], []
    for r in rows:
        if cur and page_of(r[0]) != page_of(cur[-1][0]):
            runs.append(cur)
            cur = []
        if is_head(r):
            cur.append(r)
        elif skippable(r) and cur:
            continue
        else:
            if cur:
                runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    return runs


def blocks_of(run, row_text):
    """Split a run at label rows: [{"label_rows", "title_rows", "label"}]."""
    out = []
    for r in run:
        lab = None
        for t in row_text(r):
            lab = lab or parse_label(t or "")
        if lab or not out:
            out.append({"label_rows": [r] if lab else [], "title_rows": [] if lab else [r], "label": lab})
        else:
            out[-1]["title_rows"].append(r)
    return out


# ---------- sequence alignment ----------

def pair_score(blk, sec):
    """(value, candidate) for setting block against section, or (None, None) when they cannot pair."""
    lab = blk.get("label")
    bonus = 0.0
    if lab:
        if lab[0] != sec["type"]:
            return None, None
        bonus += 0.3
        if lab[1] is not None and lab[1] == sec["number"]:
            bonus += 0.3
        elif lab[1] is not None:
            bonus -= 0.3
    if lab and not fold(blk["title_text"]):
        return bonus - 0.1, ("title", sec["title"])   # a label with no title under it pairs by the label alone
    best = max(((sim(blk["title_text"], t), (src, t)) for src, t in vn_candidates(sec)), key=lambda x: x[0])
    s = best[0]
    if s < (0.5 if lab else 0.6) and not (lab and bonus >= 0.6 and s >= 0.2):
        return None, None
    return s + bonus - 0.45, best[1]


def align(blocks, secs):
    """Monotone alignment of blocks with sections maximising summed pair values.
    Returns {block index: (section index, candidate)}."""
    n, m = len(blocks), len(secs)
    sc = {}
    for i in range(n):
        for j in range(m):
            v, cand = pair_score(blocks[i], secs[j])
            if v is not None and v > 0:
                sc[i, j] = (v, cand)
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            best = max(D[i - 1][j], D[i][j - 1])
            if (i - 1, j - 1) in sc:
                best = max(best, D[i - 1][j - 1] + sc[i - 1, j - 1][0])
            D[i][j] = best
    out, i, j = {}, n, m
    while i > 0 and j > 0:
        if (i - 1, j - 1) in sc and abs(D[i][j] - (D[i - 1][j - 1] + sc[i - 1, j - 1][0])) < 1e-9:
            out[i - 1] = (j - 1, sc[i - 1, j - 1][1])
            i, j = i - 1, j - 1
        elif D[i][j] == D[i - 1][j]:
            i -= 1
        else:
            j -= 1
    return out


# ---------- classification ----------

def classify(vn_text, reads, label_ok=True):
    """reads: {reader: title text or None (unread)}.  Returns (class, detail)."""
    got = {k: v for k, v in reads.items() if v is not None and fold(v)}
    if not got:
        return "readers-differ", {"why": "no reader read the block"}
    eq = {k: norm(v) == norm(vn_text) for k, v in got.items()}
    kinds = {k: diff_kinds(vn_text, v) for k, v in got.items()}
    if all(eq.values()) and label_ok is not False:
        return "match", {"kinds": kinds}
    if not any(eq.values()) and len({norm(v) for v in got.values()}) == 1:
        return "vn-differs", {"kinds": kinds, "n_readers": len(got)}
    if all(eq.values()) and label_ok is False:
        return "vn-differs", {"kinds": kinds, "n_readers": len(got), "why": "label"}
    return "readers-differ", {"kinds": kinds}


def per_line(vn_text, row_texts):
    """VN's words set on the print's rows: [str per row].  Characters are aligned on fold; a VN word
    the print breaks across rows is cut there, with a hyphen."""
    P, prow = "", []
    for k, t in enumerate(row_texts):
        f = fold(t or "")
        P += f
        prow += [k] * len(f)
    V, vraw = "", []
    for ci, ch in enumerate(vn_text):
        f = fold(ch)
        V += f
        vraw += [ci] * len(f)
    rows_of_raw = [None] * len(vn_text)
    if P and V:
        sm = difflib.SequenceMatcher(None, V, P, autojunk=False)
        vrow = [None] * len(V)
        for a, b, size in sm.get_matching_blocks():
            for d in range(size):
                vrow[a + d] = prow[b + d]
        last = next((r for r in vrow if r is not None), 0)
        for k in range(len(vrow)):
            if vrow[k] is None:
                vrow[k] = last
            last = vrow[k]
        # keep rows non-decreasing
        for k in range(1, len(vrow)):
            vrow[k] = max(vrow[k], vrow[k - 1])
        for k, ci in enumerate(vraw):
            rows_of_raw[ci] = vrow[k]
    last = 0
    for ci in range(len(vn_text)):
        if rows_of_raw[ci] is None:
            rows_of_raw[ci] = last
        last = rows_of_raw[ci]
    out = [[] for _ in row_texts]
    for m in re.finditer(r"\S+", vn_text):
        segs = collections.OrderedDict()
        for ci in range(m.start(), m.end()):
            segs.setdefault(rows_of_raw[ci], []).append(vn_text[ci])
        keys = list(segs)
        for n, r in enumerate(keys):
            piece = "".join(segs[r]) + ("-" if n < len(keys) - 1 else "")
            if r < len(out):
                out[r].append(piece)
    return [" ".join(w) for w in out]


# ---------- data ----------

def load():
    ls = [json.loads(l) for l in open(S / "line-status-t1.jsonl", encoding="utf-8")]
    box = {}
    for l in open(S / "cmp-kraken/lines.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r["tome"] == "t1":
            box[r["id"]] = r["lbox"]
    ft2 = {}
    for l in open(S / "read-ft2/t1.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if re.search(r"-[LR]-h\d\d$", r["id"]):
            ft2[r["id"]] = r
    bad = set()
    for row in json.load(open(S / "llm-read/t1/audit/miskeyed.json"))["rows"]:
        bad.update(row["ids"])
    opus = {}
    for l in open(S / "llm-read/t1/read.jsonl", encoding="utf-8"):
        r = json.loads(l)
        keys = list(r.get("ids") or [r["id"]])
        if set(keys) & bad:
            continue
        rec = {"text": r["text"], "key": r["id"]}
        for k in keys + list(r.get("aliases") or []):
            opus.setdefault(k, rec)
    cal = {}
    for f in ("t1.jsonl", "t1-252.jsonl"):
        for l in open(S / "read-cal" / f, encoding="utf-8"):
            r = json.loads(l)
            cal[r["id"]] = r
    return ls, box, ft2, opus, cal


def reader_ids(lid, box, ft2):
    """Ids the readers use for a line-status id: a +hN line is kraken's -hNN line(s) at its height."""
    m = re.match(r"(t1-p\d{4})-([LR])-\d\d\+h(\d+)$", lid)
    if not m:
        return [lid]
    out = []
    for c in "LR":
        k = f"{m.group(1)}-{c}-h{int(m.group(3)):02d}"
        if k in ft2 and lid in box:
            A, B = box[lid], ft2[k]["lbox"]
            if min(A[3], B[3]) - max(A[1], B[1]) > 0.3 * (B[3] - B[1]):
                out.append(k)
    return out


def main():
    ls, box, ft2, opus, cal = load()
    st = {r["id"]: r for r in ls}
    order = [r["id"] for r in ls]
    pos = {i: k for k, i in enumerate(order)}

    # heading lines: status heading, then capital lines joined to them (through skippable lines)
    skip_line = lambda i: st[i]["status"] == "empty" or no_letters(st[i]["print"])
    head = {i for i in order if st[i]["status"] == "heading"}
    changed = True
    while changed:
        changed = False
        for k, i in enumerate(order):
            if i in head or skip_line(i) or not caps_line(st[i]["print"]):
                continue
            for step in (-1, 1):
                j = k + step
                while 0 <= j < len(order) and skip_line(order[j]) and page_of(order[j]) == page_of(i):
                    j += step
                if 0 <= j < len(order) and order[j] in head and page_of(order[j]) == page_of(i) \
                        and col_of(order[j]) == col_of(i):
                    head.add(i)
                    changed = True
                    break
    absorbed = head - {i for i in order if st[i]["status"] == "heading"}
    rows = make_rows(order, box, lambda i: i in head)

    def rtext(row, reader):
        """A reader's text of a row (None: unread)."""
        p = rpieces(row, reader)
        return " ".join(p) if p else None

    def rvariants(row, reader):
        p = rpieces(row, reader)
        return seam_variants(p) if p else None

    def rpieces(row, reader):
        if reader == "kraken":
            return [st[i]["print"] for i in row if st[i]["print"]] or None
        parts, seen = [], set()
        rids = [x for i in row for x in ([i] + reader_ids(i, box, ft2))]
        if reader == "opus":
            for x in rids:
                rec = opus.get(x)
                if rec and id(rec) not in seen:
                    seen.add(id(rec))
                    parts.append(rec["text"])
            return parts or None
        # calamari keys plain ids and -hNN, never +hN
        rids = [x for i in row for x in (reader_ids(i, box, ft2) if "+h" in i else [i])]
        for x in rids:
            r = cal.get(x)
            if r is None or r["conf"] < CAL_MIN:
                return None
            parts.append(r["text"])
        return parts or None

    is_head = lambda r: r[0] in head
    skippable = lambda r: all(skip_line(i) for i in r)
    runs = runs_of(rows, is_head, skippable)
    # a capital line VN has as its own text ("same") ends no run: PUNCTUM HUIUS DIFFICULTATIS (p. 434)
    # is a lead-in under a title, but EXHIBENS ... (p. 247) between heading lines is a subtitle
    trail_same = lambda r: all(i in absorbed and st[i]["status"] == "same" for i in r)
    for run in runs:
        while run and trail_same(run[-1]):
            run.pop()
    runs = [r for r in runs if r]
    blocks = []
    for run in runs:
        for b in blocks_of(run, lambda r: [rtext(r, "kraken"), rtext(r, "opus")]):
            b["title_text"] = join_rows(rtext(r, "kraken") or rtext(r, "opus") or "" for r in b["title_rows"])
            b["rows"] = b["label_rows"] + b["title_rows"]
            blocks.append(b)

    # running heads: kraken's -hNN lines no +hN line took
    used = {x for i in order if "+h" in i for x in reader_ids(i, box, ft2)}
    rh = collections.defaultdict(list)
    for k, r in ft2.items():
        if k not in used:
            rh[page_of(k)].append(k)

    secs = vn_sections()
    pairs = align(blocks, secs)
    taken = {j for j, _ in pairs.values()}
    out_b, out_l, tally, line_tally = [], [], collections.Counter(), collections.Counter()
    for bi, b in enumerate(blocks):
        cands = {}
        for rd in ("kraken", "opus", "cal"):
            vs = [rvariants(r, rd) for r in b["title_rows"]]
            if b["title_rows"] and all(v is not None for v in vs):
                combos = [[]]
                for v in vs:
                    combos = [c + [x] for c in combos for x in v][:32]
                cands[rd] = [join_rows(c) for c in combos]
            else:
                cands[rd] = None
        reads = {rd: (c[0] if c else None) for rd, c in cands.items()}
        labs = {}
        for rd in ("kraken", "opus", "cal"):
            if b["label_rows"]:
                t = rtext(b["label_rows"][0], rd)
                labs[rd] = parse_label(t) if t else None
        rec = {"block": bi, "page": page_of(b["rows"][0][0]), "ids": [i for r in b["rows"] for i in r],
               "label_ids": [i for r in b["label_rows"] for i in r],
               "label": {k: list(v) if v else None for k, v in labs.items()} if b["label_rows"] else None,
               "kraken": reads["kraken"], "opus": reads["opus"], "cal": reads["cal"],
               "absorbed": [i for r in b["rows"] for i in r if i in absorbed]}
        vn_text, label_ok = None, None
        if bi in pairs:
            j, (src, vn_text) = pairs[bi]
            sec = secs[j]
            rec.update({"vn_source": src, "vn": vn_text, "section": {k: sec[k] for k in ("part", "type", "number", "sid")}})
            if b["label_rows"]:
                parsed = [v for v in labs.values() if v]
                label_ok = any(v[0] == sec["type"] and v[1] in (None, sec["number"]) for v in parsed) if parsed else None
                rec["label_ok"] = label_ok
        else:
            ours = join_rows(st[i]["ours"] for r in b["title_rows"] for i in r)
            if ours and sim(ours, b["title_text"]) >= 0.6:
                vn_text = ours
                rec.update({"vn_source": "text", "vn": ours})
        if vn_text is None:
            cls, det = "no-vn-section", {}
        elif not b["title_rows"]:
            cls, det = "vn-differs", {"why": "title-unprinted", "kinds": {}, "n_readers": 0}
        else:
            seam = []
            for rd, c in cands.items():
                if c:
                    reads[rd] = pick(vn_text, c)
                    if reads[rd] != c[0]:
                        seam.append(rd)
            # the class is kraken's and Opus's: Calamari misreads large capitals (B/R, F/P, E/I) even at
            # conf 0.95 (on heading lines where kraken and Opus agree it differs from them 54 times in 205)
            cls, det = classify(vn_text, {"kraken": reads["kraken"], "opus": reads["opus"]}, label_ok)
            if reads["cal"] is not None:
                det["cal_agrees"] = norm(reads["cal"]) == norm(vn_text)
            if seam:
                det["seam"] = seam
            rec.update({"kraken": reads["kraken"], "opus": reads["opus"], "cal": reads["cal"]})
            ref = reads["kraken"] or reads["opus"] or ""
            det["case_ae"] = case_ae(vn_text, ref) if ref else []
        rec["class"] = cls
        if any(re.search(r"[a-z]{3,}", rtext(r, "opus") or "") for r in b["rows"]):
            rec["opus_lower"] = True   # Opus reads lower-case words here: likely not a heading (a note's end)
        rec.update(det)
        tally[cls] += 1
        line_tally[cls] += sum(len(r) for r in b["rows"])
        out_b.append(rec)
        # per line
        title_vn = None
        if cls in ("match", "vn-differs") and b["title_rows"]:
            best = max((rd for rd in ("kraken", "opus", "cal") if reads[rd]), key=lambda rd: (sim(reads[rd], vn_text), rd == "kraken"))
            title_vn = per_line(vn_text, [rtext(r, best) or "" for r in b["title_rows"]])
        for r in b["label_rows"] + b["title_rows"]:
            is_lab = r in b["label_rows"]
            lrec = {"id": r[0], "ids": r, "vn_line": None, "kraken": rtext(r, "kraken"), "opus": rtext(r, "opus"),
                    "cal": rtext(r, "cal"), "class": cls, "block": bi, "part": "label" if is_lab else "title"}
            if is_lab:
                lrec["label_ok"] = label_ok
            elif title_vn is not None:
                lrec["vn_line"] = title_vn[b["title_rows"].index(r)]
            out_l.append(lrec)
    for k, (p, ids) in enumerate(sorted(rh.items())):
        ids = sorted(ids, key=lambda x: (x.split("-")[-1], col_of(x)))
        rec = {"block": f"rh{k}", "page": p, "ids": ids, "class": "running-head",
               "kraken": " ".join(ft2[i]["text"] for i in ids),
               "opus": " ".join(opus[i]["text"] for i in ids if i in opus) or None,
               "cal": " ".join(cal[i]["text"] for i in ids if i in cal) or None}
        out_b.append(rec)
        tally["running-head"] += 1
        line_tally["running-head"] += len(ids)
    prev = None
    sec_block = {j: bi for bi, (j, _) in pairs.items()}
    for j, sec in enumerate(secs):
        if j in sec_block:
            prev = sec_block[j]
            continue
        nxt = next((sec_block[k] for k in range(j + 1, len(secs)) if k in sec_block), None)
        out_b.append({"block": f"vn{j}", "class": "no-print-heading", "vn": sec["title"],
                      "section": {k: sec[k] for k in ("part", "type", "number", "sid")},
                      "after_block": prev, "before_block": nxt,
                      "pages": [blocks[prev]["rows"][0][0].split("-")[1] if prev is not None else None,
                                blocks[nxt]["rows"][0][0].split("-")[1] if nxt is not None else None]})
        tally["no-print-heading"] += 1
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "blocks.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out_b), encoding="utf-8")
    (OUT / "lines.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out_l), encoding="utf-8")

    n_status = sum(1 for i in order if st[i]["status"] == "heading")
    in_blocks = {i for b in blocks for r in b["rows"] for i in r}
    print(f"examined: {len(order)} line-status lines; {n_status} status heading, {len(absorbed)} capital lines joined to them"
          f" ({len(absorbed & {i for b in blocks for r in b['rows'] for i in r})} kept in blocks);"
          f" {len(rows)} rows ({sum(len(r) == 2 for r in rows)} joined across the gutter); {len(runs)} runs; {len(blocks)} blocks;"
          f" {len(secs)} VN sections; {len(pairs)} paired")
    print(f"heading lines in blocks: {len(in_blocks)} (status heading not in a block: {n_status - len(in_blocks & {i for i in order if st[i]['status'] == 'heading'})})")
    print(f"readers: opus read {sum(1 for b in out_b if b.get('opus') and isinstance(b['block'], int))} blocks,"
          f" calamari (conf >= {CAL_MIN}) {sum(1 for b in out_b if b.get('cal') and isinstance(b['block'], int))}")
    print("class            blocks  lines")
    for k in ("match", "vn-differs", "readers-differ", "no-vn-section", "no-print-heading", "running-head"):
        print(f"  {k:16s} {tally[k]:5d}  {line_tally[k]:5d}")
    kinds = collections.Counter()
    for r in out_b:
        if r["class"] == "vn-differs":
            ks = set(k for v in r["kinds"].values() for k in v) | ({r["why"]} if r.get("why") else set())
            kinds["+".join(sorted(ks))] += 1
    print("vn-differs by kind:", dict(kinds))
    ca = collections.Counter(k for r in out_b for k in r.get("case_ae", []))
    print("case / ae (VN against the print, apart from the class):", dict(ca))
    tl = [r for r in out_l if r["part"] == "title" and r["class"] in ("match", "vn-differs")]
    print(f"per-line VN text: {sum(1 for r in tl if r['vn_line'])} of {len(tl)} title lines in match/vn-differs blocks"
          f" ({sum(1 for r in tl if r['vn_line'] == '')} empty);"
          f" {sum(1 for r in out_l if r['part'] == 'label' and r['class'] in ('match', 'vn-differs'))} label lines (VN has no words: label_ok)")
    print(f"wrote {OUT / 'blocks.jsonl'}, {OUT / 'lines.jsonl'}")


# ---------- crops ----------

def crops(want):
    from PIL import Image
    box = {}
    for l in open(S / "cmp-kraken/lines.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r["tome"] == "t1":
            box[r["id"]] = r["lbox"]
    blocks = [json.loads(l) for l in open(OUT / "blocks.jsonl", encoding="utf-8")]
    chosen = [b for b in blocks if b["block"] in want and b["class"] != "match"][:15]
    (OUT / "crops").mkdir(parents=True, exist_ok=True)
    pdf = next(S.parent.glob("*-1-ArtisLogicae.pdf"))
    for b in chosen:
        bx = [box[i] for i in b["ids"] if i in box]
        if not bx:
            continue
        p = b["page"]
        img = Image.open(page_image(pdf, p, S / "john-q/pages"))
        x0, y0 = min(x[0] for x in bx) - 20, min(x[1] for x in bx) - 15
        x1, y1 = max(x[2] for x in bx) + 20, max(x[3] for x in bx) + 15
        f = OUT / "crops" / f"b{b['block']:04d}-p{p:04d}-{b['class']}.png"
        img.crop((max(0, x0), max(0, y0), x1, y1)).save(f)
        print(f, "|", b.get("vn"), "|", b.get("kraken"), "|", b.get("opus"), "|", b.get("cal"))


# ---------- selftest ----------

def selftest():
    fails, n = [], 0

    def check(name, got, want):
        nonlocal n
        n += 1
        if got != want:
            fails.append(f"{name}: got {got!r}, want {want!r}")

    # labels
    check("label roman", parse_label("QUÆSTIO XXIV."), ("quaestio", 24))
    check("label ordinal", parse_label("ARTICULUS PRIMUS."), ("articulus", 1))
    check("label split word", parse_label("LIBER PRIMUS"), ("liber", 1))
    check("misread ordinal is no label", parse_label("ARTICULUS PRIMIUS."), None)
    check("title is no label", parse_label("LIBER PRÆDICAMENTORUM"), None)
    # a title over three lines, hyphenated
    rows = ["UTRUM RECTO ORDINE DOC-", "TRINÆ INCIPIAT DIALECTICA", "A TERMINO"]
    vn = "UTRUM RECTO ORDINE DOCTRINAE INCIPIAT DIALECTICA A TERMINO"
    check("split block joins", norm(join_rows(rows)) == norm(vn), True)
    check("split block per line", per_line(vn, rows), ["UTRUM RECTO ORDINE DOC-", "TRINAE INCIPIAT DIALECTICA", "A TERMINO"])
    check("split block class", classify(vn, {"kraken": join_rows(rows), "opus": join_rows(rows), "cal": None})[0], "match")
    # failing cases: a letter VN lacks, a period VN lacks, readers apart
    check("letter differs", classify(vn.replace("DOCTRINAE", "DOCTRINA"), {"kraken": join_rows(rows), "opus": join_rows(rows)})[0], "vn-differs")
    c, d = classify("DE NOMINE", {"kraken": "DE NOMINE.", "opus": "DE NOMINE."})
    check("final period", (c, d["kinds"]["kraken"]), ("vn-differs", ["final-punct"]))
    check("readers apart", classify("DE VERBO", {"kraken": "DE VERBO", "opus": "DE VERBA"})[0], "readers-differ")
    check("one reader against VN", classify("DE VERBO", {"kraken": "DE VERBA", "opus": None})[1].get("n_readers"), 1)
    check("case is apart", (classify("Praefatio", {"kraken": "PRÆFATIO"})[0], case_ae("Praefatio", "PRÆFATIO")), ("match", ["case", "ae"]))
    check("quotes one mark", classify("SALI «ESSE»", {"kraken": "SALI „ESSE”"})[0], "match")
    # label/title pair, against the right and the wrong section number
    blk = {"label": ("caput", 2), "title_text": "DEFINITIO ET DIVISIO SIGNI"}
    s2 = {"type": "caput", "number": 2, "title": "DEFINITIO ET DIVISIO SIGNI", "sub": []}
    s3 = dict(s2, number=3)
    sq = dict(s2, type="quaestio")
    check("label pair pairs", pair_score(blk, s2)[0] is not None, True)
    check("label number scores lower", pair_score(blk, s3)[0] < pair_score(blk, s2)[0], True)
    check("label type cannot pair", pair_score(blk, sq), (None, None))
    check("label alone pairs by type", pair_score({"label": ("appendix", None), "title_text": ""},
                                                  dict(s2, type="appendix"))[0] is not None, True)
    check("label alone, other type", pair_score({"label": ("appendix", None), "title_text": ""}, s2), (None, None))
    check("label wrong number", classify(s2["title"], {"kraken": blk["title_text"]}, label_ok=False)[0], "vn-differs")
    # sequence: blocks A X B against sections A B C, and a repeated title takes its own place
    mk = lambda t, lab=None: {"label": lab, "title_text": t}
    sec = lambda t, ty="caput", no=1: {"type": ty, "number": no, "title": t, "sub": []}
    bl = [mk("DE TERMINO"), mk("PRIMA PARS ARTIS LOGICAE"), mk("DE NOMINE"), mk("DE TERMINO")]
    ss = [sec("DE TERMINO"), sec("DE NOMINE"), sec("DE VERBO"), sec("DE TERMINO")]
    a = align(bl, ss)
    check("sequence", {k: v[0] for k, v in a.items()}, {0: 0, 2: 1, 3: 3})
    # subtitle VN keeps in its text
    s = {"type": "liber", "number": 4, "title": "SEQUUNTUR QUAESTIONES", "sub": ["ET DIVIDITUR IN OCTO"]}
    check("title+text", pair_score(mk("SEQUUNTUR QUÆSTIONES ET DIVIDITUR IN OCTO"), s)[1][0], "title+text")
    # the seam: a letter both halves of a cut line read
    check("seam variant", "AD ILLUSTRANDUM DIFFICULTATES" in seam_variants(["AD ILLUSTRANDU", "UM DIFFICULTATES"]), True)
    check("seam keeps a real double", pick("SEQUUNTUR", seam_variants(["SEQU", "UNTUR"])), "SEQU UNTUR")
    check("seam cannot hide a letter", norm(pick("DE TERMINO", seam_variants(["DE TER", "NINO"]))) == norm("DE TERMINO"), False)
    # rows joined at the gutter; runs skip number lines
    box = {"t1-p0049-L-00": [336, 593, 545, 638], "t1-p0049-R-00": [545, 592, 776, 637],
           "t1-p0049-L-01": [59, 700, 545, 730], "t1-p0049-R-01": [580, 700, 1000, 730]}
    rows = make_rows(list(box), box, lambda i: True)
    check("gutter join", rows, [["t1-p0049-L-00", "t1-p0049-R-00"], ["t1-p0049-L-01"], ["t1-p0049-R-01"]])
    check("caps line", (caps_line("UTRUM SIT BONA"), caps_line("DUO SUPPONENDA SUNT: Primum"), caps_line("15")), (True, False, False))
    P = lambda p, n: f"t1-p{p:04d}-L-{n:02d}"
    rr = [[P(1, 0)], [P(1, 1)], [P(1, 2)], [P(1, 3)], [P(2, 0)], [P(3, 0)]]
    hd = {P(1, 0), P(1, 2), P(2, 0), P(3, 0)}
    check("runs skip a number line, break at a body line and at a page",
          runs_of(rr, lambda r: r[0] in hd, lambda r: r[0] == P(1, 1)), [[[P(1, 0)], [P(1, 2)]], [[P(2, 0)]], [[P(3, 0)]]])
    bb = blocks_of([["l1"], ["t1"], ["t2"], ["l2"], ["t3"]], lambda r: [{"l1": "CAPUT II.", "l2": "ARTICULUS III."}.get(r[0], "DE X")])
    check("blocks at labels", [(b["label"], len(b["title_rows"])) for b in bb], [(("caput", 2), 2), (("articulus", 3), 1)])
    print(f"selftest: {n} checks, {len(fails)} failed")
    for f in fails:
        print("  FAIL", f)
    return not fails


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    if "--crops" in sys.argv:
        crops({int(x) for x in sys.argv[sys.argv.index("--crops") + 1].split(",")})
    else:
        main()
