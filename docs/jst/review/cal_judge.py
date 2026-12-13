"""Fable judges the t1 lines where only Calamari disagrees (pdf pp. 252-882).

A line is in the set when kraken = VN (line-status "same"), the Opus read
folds equal to VN, and the Calamari read folds different. Fable sees a crop
of the line (red bar in the margin) and two readings, A and B, in random
order, and says which matches the ink. The pilot (judge-pilot/, 100 lines,
seed 1212) used the same crop and brief.

Fable only sorts. Lines it gives to Calamari, or calls both/neither/unclear,
go to John as cards; every other line goes on a quick-check page. No line
closes without John's eye (rule of 12-12).

  build [CAL LO HI]  write items.jsonl, crops/, and batches/batch-NN.md (default: Calamari
                   read-cal/t1-252.jsonl, pdf pp. 252-882; pp. 6-251 use read-cal/t1.jsonl)

JUDGE_DIR names the work folder (default judge-cal; pp. 6-251 use judge-cal-6, judged by
Opus through the API: cal_judge_api.py).
  tally            count verdicts per batch; list missing and malformed items
  sort B1-B2       split the judged lines of batches B1..B2 into cards.jsonl,
                   quick.jsonl, and ce.jsonl under sort-B1-B2/ (every line lands
                   in exactly one of them)
  card-lines CARDS OUT   the line build's records for the cards' pages, with VN's
                   words filled from line-status where the build has none
                   (p. 565 R 25), so line_review build takes every card
  annotate QDIR    after line_review build: Calamari as row 1, Fable's ink as row 3,
                   Fable's verdict and reason as the card's note

A line is a card when Fable gives it to Calamari or says both, neither, or
unclear; or when Fable's transcription of the ink differs from VN's line in
anything but spaces, accents, u/v, i/j, æ/ae, and note marks (case, ae
against oe, and punctuation count). `maj`, the reading Fable saw, is kraken's
line; it folds equal to VN's but may differ from it in case or note number,
so the second test is against VN's own line.

c/e (John, 2026-12-12: "for cases of c/e confusion, check it to see which is
correct latin"): a card whose every difference from VN is a c in the ink where
VN has e (or the reverse), where VN's word is Latin (Whitaker's Words) or
occurs elsewhere in VN's t1 and the ink's word is neither, keeps VN's reading.
It goes to ce.jsonl, shown on its own quick-check page, not to a card.
"""
import collections, glob, json, os, random, re, subprocess, sys, tempfile, unicodedata

S = "sources/john-of-st-thomas-vetera-novis/scan/work"
OUT = os.environ.get("JUDGE_DIR") or f"{S}/judge-cal"
BATCH = 100


def fold(w):
    w = unicodedata.normalize("NFD", (w or "").lower().replace("æ", "ae").replace("œ", "oe"))
    w = "".join(c for c in w if not unicodedata.combining(c)).replace("j", "i").replace("v", "u")
    return re.sub(r"[^a-z0-9]", "", w)


def page_of(i):
    return int(i.split("-")[1][1:])


def build(cal_file=f"{S}/read-cal/t1-252.jsonl", lo=252, hi=882):
    from PIL import Image, ImageDraw
    st = {(r := json.loads(l))["id"]: r for l in open(f"{S}/line-status-t1.jsonl")}
    cal = {(r := json.loads(l))["id"]: r for l in open(cal_file)}
    box = {(r := json.loads(l))["id"]: r["lbox"] for l in open(f"{S}/read-ft2/t1.jsonl")}
    op = {}
    for l in open(f"{S}/llm-read/t1/read.jsonl"):
        r = json.loads(l)
        for i in r.get("ids") or [r["id"]]:
            op[i] = r["text"]
    ids = []
    for i, r in st.items():
        if not lo <= page_of(i) <= hi or r["status"] != "same" or i not in cal or i not in op:
            continue
        v = fold(r["ours"])
        if fold(op[i]) == v and fold(cal[i]["text"]) != v:
            ids.append(i)
    ids.sort(key=lambda i: (page_of(i), i.split("-")[2], i.split("-")[3]))   # "05+u1", "n04": sort as text (Grok 12-13, 11)
    if not ids:
        sys.exit("no lines in that page range: nothing written")   # Grok 12-13, 12
    missing_box = [i for i in ids if i not in box]
    if missing_box:
        sys.exit(f"no kraken box for {len(missing_box)} ids, e.g. {missing_box[:3]}")
    if os.path.exists(f"{OUT}/items.jsonl"):
        sys.exit(f"refusing: {OUT}/items.jsonl exists (judged work would lose its numbering)")
    os.makedirs(f"{OUT}/crops", exist_ok=True)
    os.makedirs(f"{OUT}/batches", exist_ok=True)
    os.makedirs(f"{OUT}/verdicts", exist_ok=True)
    rng = random.Random(1213)
    pdf = glob.glob("sources/john-of-st-thomas-vetera-novis/scan/*-1-*.pdf")
    assert len(pdf) == 1, pdf
    pdf = pdf[0]
    cur, im = None, None
    items = []
    for n, i in enumerate(ids, 1):
        p = page_of(i)
        if p != cur:
            with tempfile.TemporaryDirectory() as td:
                subprocess.run(["pdfimages", "-f", str(p), "-l", str(p), "-png", pdf, f"{td}/i"], check=True)
                im = Image.open(max(glob.glob(f"{td}/i-*.png"), key=os.path.getsize)).convert("RGB")
                im.load()
            cur = p
        maj, c = st[i]["print"], cal[i]["text"]
        maj_first = rng.random() < 0.5
        A, B = (maj, c) if maj_first else (c, maj)
        x0, y0, x1, y1 = box[i]
        h = y1 - y0
        top0 = max(0, y0 - int(1.3 * h))
        cr = im.crop((max(0, x0 - 40), top0, min(im.width, x1 + 25), min(im.height, y1 + int(1.3 * h)))).copy()
        top = y0 - top0
        ImageDraw.Draw(cr).rectangle((2, top, 10, top + h), fill=(220, 0, 0))
        cr = cr.resize((cr.width * 2, cr.height * 2), Image.LANCZOS)
        crop = os.path.abspath(f"{OUT}/crops/{n:04d}.png")
        cr.save(crop)
        items.append({"n": n, "id": i, "maj": maj, "cal": c, "agree": cal[i].get("agree"),
                      "A": A, "B": B, "A_is": "maj" if maj_first else "cal", "crop": crop,
                      "batch": (n - 1) // BATCH + 1})
    with open(f"{OUT}/items.jsonl", "w") as fh:
        for it in items:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")
    for b, grp in groupby_batch(items).items():
        with open(f"{OUT}/batches/batch-{b:02d}.md", "w") as fh:
            for it in grp:
                fh.write(f"{it['n']:04d}\t{it['crop']}\tA: {it['A']}\tB: {it['B']}\n")
    print(len(items), "items in", len(groupby_batch(items)), "batches; pages", page_of(ids[0]), "-", page_of(ids[-1]))


def groupby_batch(items):
    g = collections.defaultdict(list)
    for it in items:
        g[it["batch"]].append(it)
    return dict(sorted(g.items()))


def sided(it, verdict):
    """'maj' or 'cal' for an A/B verdict; the verdict itself otherwise."""
    if verdict == "A":
        return it["A_is"]
    if verdict == "B":
        return "cal" if it["A_is"] == "maj" else "maj"
    return verdict


def tally():
    items = [json.loads(l) for l in open(f"{OUT}/items.jsonl")]
    for b, grp in groupby_batch(items).items():
        fn = f"{OUT}/verdicts/batch-{b:02d}.jsonl"
        if not os.path.exists(fn):
            continue
        want = {it["n"] for it in grp}
        got, bad = {}, 0
        for l in open(fn):
            try:
                v = json.loads(l)
                assert v["n"] in want and v["verdict"] in ("A", "B", "both", "neither", "unclear")
                got[v["n"]] = v
            except Exception:
                bad += 1
        by = {it["n"]: it for it in grp}
        side = collections.Counter()
        for n, v in got.items():
            side[sided(by[n], v["verdict"])] += 1
        miss = sorted(want - set(got))
        print(f"batch {b:02d}: {len(got)}/{len(want)}  {dict(side)}  malformed {bad}"
              + (f"  missing {miss[:10]}{'...' if len(miss) > 10 else ''}" if miss else ""))


def strict(t):
    """Case and punctuation kept; accents, u/v, i/j, spaces, and note marks dropped (VN marks
    every note with a dagger, so it has no number to check); ae and oe written out, so
    VN's caelum against the print's coelum still differs."""
    t = re.sub(r"Æ(?=[a-zæœ])", "Ae", re.sub(r"Œ(?=[a-zæœ])", "Oe", t or ""))   # Æquivoca, as VN's Aequivoca
    t = t.replace("æ", "ae").replace("Æ", "AE").replace("œ", "oe").replace("Œ", "OE")
    t = unicodedata.normalize("NFD", t)
    t = "".join(c for c in t if not unicodedata.combining(c)).translate(str.maketrans("jJvV", "iIuU"))
    return re.sub(r"[\s†¹²³⁴⁵⁶⁷⁸⁹⁰*]", "", t)


def why_card(it, v, ours):
    """`maj` is kraken's line (line-status `print`), which folds equal to VN's; the case
    and spelling test is against VN's own line, `ours`."""
    s = sided(it, v["verdict"])
    if s in ("both", "neither") and strict(v["ink"]) == strict(ours):
        return None   # both readers off only in what VN does not carry (note numbers, case of a misread); VN matches the ink
    if s != "maj":
        return s
    if strict(v["ink"]) != strict(ours):
        return "ink differs from VN"
    return None


_LEX = None


def ce_only(vn_line, ink, vn_count):
    """[(VN word, ink word)] when every difference is c against e and Latin settles each for VN; else None."""
    global _LEX
    sys.path.insert(0, f"{S}/ww")
    import wwlex
    _LEX = _LEX or wwlex.Lex()
    split = lambda t: [w for w in re.split(r"[\s,.;:()«»„”\"?!†¹²³⁴⁵⁶⁷⁸⁹⁰\-]+", t) if w]
    vn, ik = split(vn_line), split(ink)
    if len(vn) != len(ik):
        return None
    out = []
    for a, b in zip(vn, ik):
        na, nb = wwlex.norm(a), wwlex.norm(b)
        if na == nb:
            continue
        if len(na) != len(nb) or not all(x == y or {x, y} == {"c", "e"} for x, y in zip(na, nb)):
            return None
        if not (_LEX.ok(a) or vn_count[na]) or _LEX.ok(b) or vn_count[nb]:
            return None
        out.append((a, b))
    return out or None


def sort(rng):
    b1, b2 = map(int, rng.split("-"))
    items = {(i := json.loads(l))["n"]: i for l in open(f"{OUT}/items.jsonl")}
    want = {n for n, i in items.items() if b1 <= i["batch"] <= b2}
    got = {}
    for b in range(b1, b2 + 1):
        for l in open(f"{OUT}/verdicts/batch-{b:02d}.jsonl"):
            v = json.loads(l)
            n = v.get("n")
            if n not in items or items[n]["batch"] != b:
                sys.exit(f"batch {b}: row for item {n}, which is not in this batch")
            if n in got:
                sys.exit(f"batch {b}: item {n} has two verdicts")
            if v.get("verdict") not in ("A", "B", "both", "neither", "unclear") or not all(
                    isinstance(v.get(k), str) for k in ("ink", "reason")):
                sys.exit(f"batch {b}: item {n} has a malformed verdict: {v}")
            got[n] = v
    if set(got) != want:
        sys.exit(f"batches {rng}: {len(want - set(got))} lines without a verdict, {len(set(got) - want)} strays")
    ours = {(s := json.loads(l))["id"]: s["ours"] for l in open(f"{S}/line-status-t1.jsonl")}
    sys.path.insert(0, f"{S}/ww")
    import wwlex
    vn_count = collections.Counter(wwlex.norm(w) for o in ours.values() for w in o.split())
    d = f"{OUT}/sort-{b1:02d}-{b2:02d}"
    os.makedirs(d, exist_ok=True)
    c = collections.Counter()
    with open(f"{d}/cards.jsonl.tmp", "w") as fc, open(f"{d}/quick.jsonl.tmp", "w") as fq, \
            open(f"{d}/ce.jsonl.tmp", "w") as fe:
        for n in sorted(want):
            it, v = items[n], got[n]
            w = why_card(it, v, ours[it["id"]])
            row = {"id": it["id"], "n": n, "why": w, "verdict": v["verdict"], "ink": v["ink"],
                   "reason": v["reason"], "maj": it["maj"], "cal": it["cal"]}
            ce = ce_only(ours[it["id"]], v["ink"], vn_count) if w else None
            if ce:
                row["ce"] = ce
                fe.write(json.dumps(row, ensure_ascii=False) + "\n")
                c["c/e, VN by Latin"] += 1
                continue
            (fc if w else fq).write(json.dumps(row, ensure_ascii=False) + "\n")
            c[w or "quick"] += 1
    for f in ("cards", "quick", "ce"):
        os.replace(f"{d}/{f}.jsonl.tmp", f"{d}/{f}.jsonl")
    print(d, dict(c))


def card_lines(cards, out):
    ids = {json.loads(l)["id"] for l in open(cards)}
    ours = {(s := json.loads(l))["id"]: s["ours"] for l in open(f"{S}/line-status-t1.jsonl")}
    recs = [json.loads(l) for l in open(f"{S}/cmp-kraken/lines.jsonl")]
    pages = {(r["tome"], r["page"]) for r in recs if r["id"] in ids}
    filled = 0
    with open(out, "w") as fh:
        for r in recs:
            if (r["tome"], r["page"]) not in pages:
                continue
            if r["id"] in ids and not r["vn"]:
                r["vn"] = [[w, None] for w in ours[r["id"]].split()]
                filled += 1
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(out, len(pages), "pages;", filled, "cards given VN's words")


def annotate(qdir, cards):
    rows = {(r := json.loads(l))["id"]: r for l in open(cards)}
    qp = f"{qdir}/queue.json"
    q = json.load(open(qp))
    st = {(s := json.loads(l))["id"]: s for l in open(f"{S}/line-status-t1.jsonl")}
    for e in q["entries"]:
        r = rows[e["id"]]
        if strict(e["base"]) != strict(st[e["id"]]["ours"]):   # line_review's diplomatic() can take a misread's form
            e["base"] = st[e["id"]]["ours"]                     # (p. 252 L 11, p. 647 R 15): the text row must be VN's
        e["ocr"] = [[w, None] for w in r["cal"].split()]
        e["alt_name"] = "Calamari"
        e["alt2"], e["alt2_name"] = r["ink"].split(), "Fable"
        e["note"] = f"Fable: {r['verdict']} ({r['why']}). {r['reason']}"
    json.dump(q, open(qp, "w"), ensure_ascii=False, indent=0)
    print(qdir, len(q["entries"]), "cards annotated")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sort":
        sort(sys.argv[2])
    elif cmd == "card-lines":
        card_lines(sys.argv[2], sys.argv[3])
    elif cmd == "annotate":
        annotate(sys.argv[2], sys.argv[3])
    else:
        {"build": lambda: build(sys.argv[2], int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 2 else build(),
         "tally": tally}[cmd]()
