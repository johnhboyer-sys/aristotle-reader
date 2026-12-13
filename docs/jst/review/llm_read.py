"""Test: does a cold reader of whole Reiser columns need Opus 5.5, or will Sonnet 5.5 do?

    uv run -q --with anthropic --with pillow python docs/jst/review/llm_read.py images
    ... llm_read.py submit --one     one ordinary Sonnet request on the first column (proves the shape)
    ... llm_read.py submit           one batch: 20 test columns x (Opus 5.5, Sonnet 5.5)
    ... llm_read.py fetch            poll until the batch ends; raw results to results.jsonl
    ... llm_read.py score            the four measures, disagree.tsv, and line crops

Each column is cut from the page image (the union of its line boxes, padded), a white strip
is added at its left, and a red number is drawn in the strip level with each line box, so
the model keys its reading to our line ids.  A cold read: the model never sees kraken's,
Calamari's, or VN's text.  Everything goes to WORK/llm-read-test/ (gitignored).

Production (Opus 5.5 alone; output to WORK/llm-read/t1/):

    ... llm_read.py prod-images 252-882   images and index.jsonl, page by page (resumable)
    ... llm_read.py prod-submit 252-882   batches of at most BATCH_BYTES; every batch id is written to
                                          batches.jsonl the moment it is made; a unit already in a batch
                                          is never sent again; refuses to pass the spend cap
    ... llm_read.py prod-fetch            poll every unfetched batch; results/<batch>.jsonl
    ... llm_read.py prod-flags            read.jsonl, flags.jsonl, and tokens and cost

Per page: the two body columns as in the test (cut at the gutter), and one "furniture" image
of the running heads and footnotes, cut whole across the page: Tesseract splits those printed
lines at the gutter, so an L box and an R box at the same height are one printed line and get
one number (its row lists both ids).  A heading split at the gutter (L box reaching the gutter,
R box starting at it) goes there too; any other heading stays in its column.

    ... llm_read.py selftest              the cases from Codex's review (2026-12-12), each written to fail first

Known limits (Codex review 2026-12-12, docs/jst/audit/code-review-codex-2026-12-12-llmread.md):
- 4: a column crop stops at the gutter; a box whose ink runs past it is cut.  prod-images now
  prints such boxes; it does not widen the crop.
- 10: the $35 cap rests on an estimate (27 output tokens a row, +20%); actual output can run
  past it once batches are in flight, and spent() counts a results file as complete if it exists.
- 3 (part): a kraken box takes at most one "+" line; a second "+" over the same ink is numbered
  on its own (none in the t1 252-882 read).
- 7: batches made before 2026-12-12 evening carry no number-to-id maps, so nothing checks them;
  the audit (WORK/llm-read/t1/audit/) found their index records written before submission and
  never rewritten.
- 9: the test path (submit, not prod-submit) still writes batch.json only after create.
- prod_flags maps results through the index as it stands; the pages whose F rows the old pairing
  keyed wrongly (t1 pdf pp. 549, 680, 696, 708, 742) are listed in audit/miskeyed.json, not flagged.
Still open after the re-review (docs/jst/audit/code-review-codex-2026-12-12-llmread2.md), for a
future run; none occurs in the audited t1 252-882 read:
- 1: the pairing search still ranks boxes that fail the gutter test, and two gutter-reaching boxes
  40 px apart can pair.  New 2: a promoted body box can pair with a running head instead of its note.
- 3: a "+" can alias to one half of a paired F row and inherit the whole row's text.
- New 3: a note returned to its column can still show in the F band (same ink in two requests).
- 5: no joined-line check; blanks against a digits-only kraken reading are not flagged.
- New 4: the pending ledger record carries no map hashes, so a manual recovery cannot check them.
"""
import base64, collections, difflib, json, math, re, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "docs/jst/corrections"), str(ROOT / "docs/jst/compare"), str(ROOT / "docs/jst/review")]
import build_ledger as B  # noqa: E402
import compare_vn_ocr as C  # noqa: E402
import tome_align as T  # noqa: E402

W = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/work"
PDF = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/Poinsot[1631-32]-1-ArtisLogicae.pdf"
OUT = W / "llm-read-test"
TESTS = [(113, "L"), (194, "L"), (204, "R"), (249, "L"), (46, "R"), (153, "R"), (161, "L"), (164, "R"), (177, "R"),
         (183, "R"), (184, "L"), (184, "R"), (192, "L"), (196, "L"), (199, "L"), (199, "R"), (200, "L"), (207, "L"),
         (218, "R"), (47, "R")]
MODELS = {"opus": "claude-opus-5-5", "sonnet": "claude-sonnet-5-5"}
PRICE = {"opus": (2.0, 10.0), "sonnet": (1.0, 5.0)}      # batch, $ per million tokens in / out
MAX_EDGE, MAX_TOK = 2576, 4784
PAD, STRIP = 10, 44        # px at page scale: padding round the column, white strip for the numbers

SYSTEM = """You transcribe printed lines of seventeenth-century scholastic Latin from a scan: John of St. Thomas, Cursus Philosophicus, in Reiser's Marietti edition (roman and italic type, two columns a page). The image is one column. In the white strip at its left edge we have added red numbers; each red number stands level with one printed line. Transcribe the printed line beside each red number, as printed.

Read what the ink shows, letter by letter, not what the sentence ought to say: your reading will settle disagreements between other transcriptions, so do not correct and do not guess. Look closely at æ versus ae versus œ (this edition prints all three), double letters (ii, ff, ll, mm), m versus n, c versus e, u versus n, l versus 1, and verb endings (-et/-at, -it/-et, -tur/-ntur, -imus/-iemus).

Rules (diplomatic: as printed, not normalised):
- æ and œ exactly as printed; never ae for a printed æ, never æ for a printed ae, never æ for a printed œ.
- Keep a line-end hyphen as "-". Keep a word fragment at line start as printed. Do not join a word broken across lines.
- Footnote reference marks printed as superscripts: Unicode superscript digits (¹ ² ³ ⁴ ⁵ ⁶ ⁷ ⁸ ⁹ ⁰), attached as printed.
- Guillemets « », „ ”, accents (à è é ò ù ë ...), capitals, and punctuation exactly as printed. Italics and small capitals: plain letters (small capitals as capitals). Separate words by single spaces.
- Do not correct misprints, spelling, or grammar: if the printer set a wrong letter, transcribe the wrong letter.
- Broken or faintly inked type is not a misprint: read it as the letter the printer set.
- Reiser's line numbers (5, 10, 15 ..., set apart at the line's edge toward the gutter) are not text: leave them out. A fragment of the neighbouring column at the image edge: leave it out. Citation and division numbers inside the text are text: keep them.
- Running heads, headings, and footnotes are text: transcribe them when a red number stands beside them.

Output: one entry per red number, every number from 1 to the last, in order: {"n": the red number, "text": the printed line}. One printed line per entry: never put two printed lines in one entry, never split one line over two entries. If a red number stands beside no printed text, give "" for it. A printed line with no red number beside it: leave it out."""

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["lines"],
          "properties": {"lines": {"type": "array", "items": {
              "type": "object", "additionalProperties": False, "required": ["n", "text"],
              "properties": {"n": {"type": "integer"}, "text": {"type": "string"}}}}}}


def ck(page, col):
    return f"p{page:04d}-{col}"


def pc(lid):
    m = re.match(r"t1-p(\d+)-([LRF])", lid)
    return int(m[1]), m[2]


def jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def yov(a, b):
    """Vertical overlap of two boxes over the shorter one's height."""
    o = min(a[3], b[3]) - max(a[1], b[1])
    return max(o, 0) / max(min(a[3] - a[1], b[3] - b[1]), 1)


def xov(a, b):
    """Horizontal overlap of two boxes over the narrower one's width."""
    o = min(a[2], b[2]) - max(a[0], b[0])
    return max(o, 0) / max(min(a[2] - a[0], b[2] - b[0]), 1)


def column_lines():
    """Per test column, its line boxes in reading order (top to bottom): every box kraken read
    (read-ft2: running heads, body, footnotes), with Calamari's reading, and VN's words from the
    line build (lines.jsonl) by id, or, for a box the line build renamed (a "+" line), by
    overlap; then any line-build line no kraken box covers.  -> {col: [line dict]}"""
    want = set(TESTS)
    ft2 = [r for r in jsonl(W / "read-ft2/t1.jsonl") if pc(r["id"]) in want]
    cal = {r["id"]: r["text"] for r in jsonl(W / "read-cal/t1.jsonl") if pc(r["id"]) in want}
    lj = collections.defaultdict(dict)
    with open(W / "cmp-kraken/lines.jsonl", encoding="utf-8") as f:
        for l in f:
            if '"tome": "t1"' in l[:80]:
                r = json.loads(l)
                if (r["page"], r["col"]) in want:
                    lj[(r["page"], r["col"])][r["id"]] = r
    out = {}
    for page, col in TESTS:
        rows = [r for r in ft2 if pc(r["id"]) == (page, col)]
        ids = {r["id"] for r in rows}
        mine, used, lines = lj[(page, col)], set(), []
        for r in rows:
            m = mine.get(r["id"])
            if not m:
                cands = [(yov(r["lbox"], x["lbox"]), x["id"]) for x in mine.values() if x["id"] not in used | ids]
                best = max(cands, default=(0, None))
                m = mine[best[1]] if best[0] > 0.5 else None
            if m:
                used.add(m["id"])
            lines.append({"id": r["id"], "lbox": r["lbox"], "kraken": r["text"], "cal": cal.get(r["id"]),
                          "vn": " ".join(w for w, _ in m["vn"]) if m else None, "vn_id": m["id"] if m else None})
        for x in mine.values():
            if x["id"] not in used | ids:
                lines.append({"id": x["id"], "lbox": x["lbox"], "kraken": " ".join(w for w, _ in x["ocr"]), "cal": None,
                              "vn": " ".join(w for w, _ in x["vn"]), "vn_id": x["id"]})
        lines.sort(key=lambda d: (d["lbox"][1] + d["lbox"][3]) / 2)
        out[ck(page, col)] = lines
    return out


def page_img(page):
    from PIL import Image
    dest = OUT / "pages" / f"p{page:04d}.png"
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", str(PDF), f"{td}/i"], check=True)
            big = sorted(Path(td).glob("i-*.png"), key=lambda p: p.stat().st_size)[-1]
            Image.open(big).convert("L").save(dest)
    return Image.open(dest)


def fits(w, h):
    return (math.ceil(w / 28) * 28 <= MAX_EDGE and math.ceil(h / 28) * 28 <= MAX_EDGE
            and math.ceil(w / 28) * math.ceil(h / 28) <= MAX_TOK)


def images():
    from PIL import Image, ImageDraw, ImageFont
    cols = column_lines()
    GUTTER = {s["page"]: s["gutter"] for s in json.load(open(W / "out/t1/split.json")) if "gutter" in s}
    (OUT / "img").mkdir(parents=True, exist_ok=True)
    index = {}
    for page, col in TESTS:
        key = ck(page, col)
        lines = cols[key]
        im = page_img(page)
        bx = [l["lbox"] for l in lines]
        x0, y0 = max(min(b[0] for b in bx) - PAD, 0), max(min(b[1] for b in bx) - PAD, 0)
        x1, y1 = min(max(b[2] for b in bx) + PAD, im.width), min(max(b[3] for b in bx) + PAD, im.height)
        # the gutter side: cut at split.json's gutter, so the other column's line ends stay out
        # (kraken's boxes are widened about 10 px past the ink); a box whose ink crosses it is reported
        g = GUTTER[page]
        if col == "L":
            x1 = g
            late = [l["id"] for l in lines if l["lbox"][2] - 10 > g]
        else:
            x0 = g
            late = [l["id"] for l in lines if l["lbox"][0] + 10 < g]
        if late:
            print(f"  {key}: boxes past the gutter: {late}")
        crop = im.crop((x0, y0, x1, y1))
        w, h = crop.width + STRIP, crop.height
        lo, hi = 1.0, 4.0
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if fits(round(w * mid), round(h * mid)) else (lo, mid)
        s = lo
        W2, H2, strip = round(w * s), round(h * s), round(STRIP * s)
        canvas = Image.new("RGB", (W2, H2), "white")
        canvas.paste(crop.resize((W2 - strip, H2), Image.LANCZOS).convert("RGB"), (strip, 0))
        d = ImageDraw.Draw(canvas)
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", round(15 * s))
        rows = []
        for n, l in enumerate(lines, 1):
            cy = ((l["lbox"][1] + l["lbox"][3]) / 2 - y0) * s
            d.text((strip - round(6 * s), cy), str(n), fill=(220, 0, 0), font=font, anchor="rm")
            rows.append({"n": n, "id": l["id"]})
        p = OUT / "img" / f"{key}.png"
        canvas.save(p)
        tok = math.ceil(W2 / 28) * math.ceil(H2 / 28)
        index[key] = {"img": str(p), "size": [W2, H2], "scale": round(s, 4), "tokens": tok, "lines": rows,
                      "crop": [x0, y0, x1, y1]}
        print(f"{key}: {len(rows)} lines, {W2}x{H2}, {tok} visual tokens")
    (OUT / "index.json").write_text(json.dumps(index, indent=1))


def params(model, key, index):
    data = base64.standard_b64encode(Path(index[key]["img"]).read_bytes()).decode()
    n = len(index[key]["lines"])
    return {"model": model, "max_tokens": 16000, "system": SYSTEM,
            "output_config": {"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}},
            "messages": [{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": data}},
                {"type": "text", "text": f"This column has red numbers 1 to {n}. Transcribe the printed line beside each."}]}]}


def submit(one):
    import anthropic
    client = anthropic.Anthropic()
    index = json.loads((OUT / "index.json").read_text())
    if one:
        key = ck(*TESTS[0])
        msg = client.messages.create(**params(MODELS["sonnet"], key, index))
        rec = {"custom_id": f"sonnet-{key}", "message": msg.to_dict()}
        (OUT / "test-request.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
        print("stop_reason", msg.stop_reason, "usage", msg.usage.to_dict())
        if msg.stop_reason == "end_turn":
            got = json.loads(next(b.text for b in msg.content if b.type == "text"))["lines"]
            print(len(got), "lines of", len(index[key]["lines"]))
            for g in got[:5]:
                print(g)
        return
    if (OUT / "batch.json").exists():
        sys.exit("a batch was already submitted (batch.json); refusing a second")
    reqs = [{"custom_id": f"{m}-{ck(p, c)}", "params": params(MODELS[m], ck(p, c), index)} for p, c in TESTS for m in MODELS]
    assert len(reqs) == 40
    b = client.messages.batches.create(requests=reqs)
    (OUT / "batch.json").write_text(json.dumps({"id": b.id, "submitted": time.strftime("%Y-%m-%d %H:%M:%S")}))
    print("batch", b.id, b.processing_status)


def fetch():
    import anthropic
    client = anthropic.Anthropic()
    bid = json.loads((OUT / "batch.json").read_text())["id"]
    while True:
        b = client.messages.batches.retrieve(bid)
        print(time.strftime("%H:%M:%S"), b.processing_status, b.request_counts.to_dict(), flush=True)
        if b.processing_status == "ended":
            break
        time.sleep(60)
    with open(OUT / "results.jsonl", "w", encoding="utf-8") as f:
        for r in client.messages.batches.results(bid):
            f.write(json.dumps(r.to_dict(), ensure_ascii=False) + "\n"); f.flush()
    print("wrote", OUT / "results.jsonl")


# --- scoring ---

def k(w):
    """line_status.py's word key: VN's conventions (æ as ae, no note numbers), letters and digits only."""
    return B.key(re.sub(r"[^\w]", "", B.vnconv(w)))


def gutter(text, col):
    """A reader's words with Reiser's margin numbers taken out, as the line build takes them
    from kraken (compare_vn_ocr.strip_gutter_numbers, then tome_align's citation put-back)."""
    raw = (text or "").split()
    ws = [w for w, _ in C.strip_gutter_numbers([(w, None) for w in raw], col)]
    return T.unfuse(T.edge_numbers(col, ws, raw))


def keys(text, col, strip=True):
    ws = gutter(text, col) if strip else (text or "").split()
    return [x for x in map(k, ws) if x]


def tok(w):
    """A word for the rulings: VN's conventions, case and marks (* † ^[ ]) off, outer punctuation
    off, inner kept (so "non-homo" is not "nonhomo")."""
    w = B.key(B.vnconv(w)).translate({ord(c): None for c in "*†^[]"})
    return re.sub(r"^[^\w]+|[^\w]+$", "", w)


def joined(texts):
    """Lines run together, a line-end hyphen joining its word to the next line's first."""
    out = []
    for t in texts:
        ws = (t or "").split()
        if out and ws and out[-1].endswith("-") and len(out[-1]) > 1:
            out[-1] = out[-1][:-1] + ws.pop(0)
        out += ws
    return [x for x in map(tok, out) if x]


def has(seq, sub):
    return any(seq[i:i + len(sub)] == sub for i in range(len(seq) - len(sub) + 1)) if sub else False


LOC = re.compile(r"^t1 (?:p\. \S+ )?\(?pdf p\. (\d+)\)?, (left|right) column, (footnote )?lines? (\d+)(?:–(\d+))?$")


def rulings(cols):
    """John's rulings in the test columns, each with the ids of its lines.  print_location's
    "line N" is the line build's line N-1 on that column (build_ledger.loc_str); "footnote
    line N" is footnote id -nNN with NN = N-1."""
    want = set(TESTS)
    by_line = {}
    with open(W / "cmp-kraken/lines.jsonl", encoding="utf-8") as f:
        for l in f:
            if '"tome": "t1"' in l[:80]:
                r = json.loads(l)
                if (r["page"], r["col"]) in want and isinstance(r["line"], int):
                    by_line[(r["page"], r["col"], r["line"])] = r["id"]
    out = []
    for r in json.load(open(ROOT / "docs/jst/corrections/vn-corrections.json")):
        m = LOC.match(r["print_location"]) if r["basis"].startswith("John") else None
        if not m or (int(m[1]), m[2][0].upper()) not in want:
            continue
        page, col, a = int(m[1]), m[2][0].upper(), int(m[4])
        b = int(m[5]) if m[5] else a
        ids = [f"t1-p{page:04d}-{col}-n{i - 1:02d}" if m[3] else by_line[(page, col, i - 1)] for i in range(a, b + 1)]
        out.append({**r, "page": page, "col": col, "ids": ids})
    return out


def model_reads():
    """{(model, col): {n: text}} from results.jsonl, and per request its usage and stop."""
    reads, meta = {}, {}
    for r in jsonl(OUT / "results.jsonl"):
        m, key = r["custom_id"].split("-", 1)
        res = r["result"]
        if res["type"] != "succeeded":
            meta[(m, key)] = {"type": res["type"]}
            continue
        msg = res["message"]
        meta[(m, key)] = {"type": "succeeded", "stop": msg["stop_reason"], "usage": msg["usage"]}
        if msg["stop_reason"] != "end_turn":
            continue
        text = next(b["text"] for b in msg["content"] if b["type"] == "text")
        got = json.loads(text)["lines"]
        d = collections.defaultdict(list)
        for g in got:
            d[g["n"]].append(g["text"])
        reads[(m, key)] = dict(d)
    return reads, meta


def crop_line(lid, lbox, page):
    from PIL import Image
    p = OUT / "crops" / f"{lid}.png"
    if not p.exists():
        p.parent.mkdir(exist_ok=True)
        im = page_img(page)
        c = im.crop((max(lbox[0] - 8, 0), max(lbox[1] - 4, 0), min(lbox[2] + 8, im.width), min(lbox[3] + 4, im.height)))
        c.resize((c.width * 2, c.height * 2), Image.LANCZOS).save(p)
    return p


def score():
    cols = column_lines()
    index = json.loads((OUT / "index.json").read_text())
    reads, meta = model_reads()
    rul = rulings(cols)
    line = {}            # id -> (col key, n, line dict)
    for key, lines in cols.items():
        for n, l in enumerate(lines, 1):
            assert index[key]["lines"][n - 1]["id"] == l["id"], (key, n)
            line[l["id"]] = (key, n, l)
    text = lambda m, lid: "\n".join(reads.get((m, line[lid][0]), {}).get(line[lid][1], [])) if lid in line else ""
    S = {}
    dis = collections.OrderedDict()   # id -> set of reasons
    for m in MODELS:
        s = S[m] = collections.Counter()
        # 1. lines where VN, kraken, and Calamari agree
        for key, lines in cols.items():
            if (m, key) not in reads:
                s["columns failed"] += 1
                continue
            col = key[-1]
            for l in lines:
                v = keys(l["vn"], col, strip=False) if l["vn"] else []
                kr, ca = keys(l["kraken"], col), keys(l["cal"], col)
                if v and v == kr == ca:
                    s["1 agreed lines"] += 1
                    if keys(text(m, l["id"]), col) == v:
                        s["1 model agrees"] += 1
                    else:
                        dis.setdefault(l["id"], set()).add(f"1-{m}")
        # 2. John's rulings
        for r in rul:
            key = ck(r["page"], r["col"])
            if (m, key) not in reads:
                continue
            ids = [i for i in r["ids"] if i in line]
            if len(ids) < len(r["ids"]):
                s["2 ruling line not in index"] += 1
                continue
            ns = [line[i][1] for i in ids]
            win = [l["id"] for l in cols[key] if min(ns) - 2 <= line[l["id"]][1] <= max(ns) + 2]
            got = joined([text(m, i) for i in win])
            f, p = joined([r["find"]]), joined([r["replace"]])
            sm = difflib.SequenceMatcher(None, f, p, autojunk=False)
            ops = [o for o in sm.get_opcodes() if o[0] != "equal"]
            fs0, ps0 = f[ops[0][1]:ops[-1][2]], p[ops[0][3]:ops[-1][4]]     # the changed words alone
            fs, ps = f[max(ops[0][1] - 1, 0):ops[-1][2] + 1], p[max(ops[0][3] - 1, 0):ops[-1][4] + 1]   # with a word each side
            near = lambda sub: max((difflib.SequenceMatcher(None, got[i:i + len(sub)], sub, autojunk=False).ratio()
                                    for i in range(max(len(got) - len(sub) + 1, 1))), default=0)
            if has(got, ps):
                v = "print"
            elif has(got, fs):
                v = "VN"
            elif fs0 and ps0 and has(got, ps0) != has(got, fs0):   # context the print sets otherwise (a note's number)
                v = "print" if has(got, ps0) else "VN"
            elif not fs0 and (has(got, p[ops[0][3]:ops[-1][4] + 1]) or has(got, p[max(ops[0][3] - 1, 0):ops[-1][4]])):
                v = "print"                                          # an insertion, context on one side only
            elif len(ps0) >= 4 and near(ps) >= 0.9:                 # a long passage VN lacks, one word misread
                v = "print"
            else:
                v = "neither"
            s["2 rulings"] += 1
            s[f"2 reads {v}"] += 1
            r.setdefault("verdict", {})[m] = v
            if v != "print":
                for i in ids:
                    dis.setdefault(i, set()).add(f"2-{m}-{v}")
        # 3. line keys: missing, extra, run together
        for key, lines in cols.items():
            got = reads.get((m, key))
            if got is None:
                continue
            col, N = key[-1], len(lines)
            s["3 lines"] += N
            s["3 missing"] += sum(1 for n in range(1, N + 1) if n not in got)
            s["3 extra"] += sum(1 for n in got if not 1 <= n <= N)
            s["3 duplicate"] += sum(len(v) - 1 for v in got.values())
            for n, l in enumerate(lines, 1):
                mk = " ".join(keys(text(m, l["id"]), col))
                ref = " ".join(keys(l["kraken"], col))
                if not mk or mk == ref or n == N:
                    continue
                nxt = " ".join(keys(lines[n]["kraken"], col))
                r1 = difflib.SequenceMatcher(None, mk, ref, autojunk=False).ratio()
                r2 = difflib.SequenceMatcher(None, mk, (ref + " " + nxt).strip(), autojunk=False).ratio()
                if nxt and r2 > 0.85 and r2 > r1 + 0.15:
                    s["3 run together"] += 1
                    dis.setdefault(l["id"], set()).add(f"3-{m}-run")
    # where the two models read a line differently (word keys)
    both = 0
    for key, lines in cols.items():
        if ("opus", key) not in reads or ("sonnet", key) not in reads:
            continue
        for l in lines:
            a, b = keys(text("opus", l["id"]), key[-1]), keys(text("sonnet", l["id"]), key[-1])
            both += 1
            if a != b:
                dis.setdefault(l["id"], set()).add("opus-vs-sonnet")
                S["opus"]["opus/sonnet differ (keys)"] += 1
            if text("opus", l["id"]).split() != text("sonnet", l["id"]).split():
                S["opus"]["opus/sonnet differ (exact)"] += 1
    # 4. tokens and cost
    for (m, key), x in meta.items():
        s = S[m]
        s[f"requests {x['type']}"] += 1
        if "usage" in x:
            u = x["usage"]
            s["4 input"] += u["input_tokens"] + (u.get("cache_creation_input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0)
            s["4 output"] += u["output_tokens"]
            s[f"stop {x['stop']}"] += 1
    summary = {}
    for m in MODELS:
        s = S[m]
        cost = s["4 input"] * PRICE[m][0] / 1e6 + s["4 output"] * PRICE[m][1] / 1e6
        n = s["requests succeeded"] or 1
        summary[m] = {**dict(sorted(s.items())), "4 cost $": round(cost, 4), "4 per column $": round(cost / n, 5),
                      "4 per column in": round(s["4 input"] / n), "4 per column out": round(s["4 output"] / n),
                      "4 projected 1260 columns $": round(cost / n * 1260, 2)}
    summary["rulings"] = [{"loc": r["print_location"], "find": r["find"], "replace": r["replace"], "ids": r["ids"],
                           **r.get("verdict", {})} for r in rul]
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    for m in MODELS:
        print(m, json.dumps(summary[m], ensure_ascii=False, indent=1))
    clean = lambda t: (t or "").replace("\t", " ").replace("\n", " / ")
    with open(OUT / "disagree.tsv", "w", encoding="utf-8") as f:
        f.write("id\twhy\tvn\tkraken\tcalamari\topus\tsonnet\tcrop\n")
        for lid, why in dis.items():
            key, n, l = line[lid]
            p = crop_line(lid, l["lbox"], int(key[1:5]))
            f.write("\t".join([lid, ",".join(sorted(why)), clean(l["vn"]), clean(l["kraken"]), clean(l["cal"]),
                               clean(text("opus", lid)), clean(text("sonnet", lid)), str(p)]) + "\n")
    print(len(dis), "lines in", OUT / "disagree.tsv")


# --- production: Opus 5.5 over a run of pages ---

PROD = W / "llm-read/t1"
PROD_MODEL = "claude-opus-5-5"
BATCH_BYTES = 180_000_000     # the API's cap is 256 MB a batch
CAP = 41.0                    # dollars, all production batches together: $35 for pp. 252-882 (spent $27.72), raised by John 12-12 for pp. 6-251 (about $11)
SYSTEM_PROD = SYSTEM.replace(
    "The image is one column. In the white strip",
    "The image is one column of a page, or strips cut across the whole width of a page (its running head, "
    "its footnotes), set one under another. In the white strip")
assert SYSTEM_PROD != SYSTEM
RED = 255                     # palette index of the numbers; grey levels take 0..254


def page_range(s):
    """"252-882", "261,292,358", or "261"; each page once."""
    if "-" in s:
        a, b = s.split("-")
        return range(int(a), int(b) + 1)
    return sorted({int(x) for x in s.split(",")})


def page_gray(page):
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", str(PDF), f"{td}/i"], check=True)
        big = sorted(Path(td).glob("i-*.png"), key=lambda p: p.stat().st_size)[-1]
        im = Image.open(big).convert("L"); im.load()
    return im


def page_units(page, ft2, lj, gutter):
    """A page's units: {"key", "bands": [(x0,y0,x1,y1)], "rows": [{"ids", "band", "cy"}]}.
    Also returns the "+" lines matched to a kraken box ({+id: kraken id})."""
    def col(r):
        return r["id"].split("-")[2]
    h00 = lambda r: r["id"].endswith("-h00")
    furn = [r for r in ft2 if r["kind"] == "note" or h00(r)]
    heads = [r for r in ft2 if r["kind"] == "head" and not h00(r)]
    for a in heads:          # a heading split at the gutter
        if col(a) == "L" and a["lbox"][2] >= gutter - 20:
            for b in heads:
                if col(b) == "R" and b["lbox"][0] <= gutter + 20 and yov(a["lbox"], b["lbox"]) > 0.3 and b not in furn:
                    furn += [a, b]
                    break
    reach = lambda r: r["lbox"][2] >= gutter - 20 if col(r) == "L" else r["lbox"][0] <= gutter + 20
    cy = lambda r: (r["lbox"][1] + r["lbox"][3]) / 2

    def best(a, pool):
        """The box in pool, other column, most level with a (more than 30%); ties to the nearer centre."""
        c = [(yov(a["lbox"], b["lbox"]), -abs(cy(a) - cy(b)), b["id"]) for b in pool if col(b) != col(a)]
        m = max(c, default=(0, 0, None))
        return m[2] if m[0] > 0.3 else None
    # a footnote line kraken called body (t1 pdf p. 358 L-45): a body box reaching the gutter that is
    # the best level match of a note on the other side reaching it too, and has that note as its
    # best: one note moves at most one body box (Codex 2026-12-12, finding 2; t1 pdf pp. 696, 708)
    notes = [b for b in furn if b["kind"] == "note" and reach(b)]
    bodies = [r for r in ft2 if r["kind"] == "body" and reach(r)]
    for a in bodies:
        n = best(a, notes)
        if n and best(next(b for b in notes if b["id"] == n), [x for x in furn if reach(x)] + bodies) == a["id"]:
            furn.append(a)
    # furniture rows: an L box and an R box are one printed line when both meet the gutter and each is
    # the other's best level match (finding 1; t1 pdf pp. 549, 680).  Two such boxes that do not meet
    # it are two printed lines side by side (p. 742): the right one goes back to its column.
    byid = {r["id"]: r for r in furn}
    mates, back = {}, set()
    for a in furn:
        m = best(a, furn)
        if m and best(byid[m], furn) == a["id"]:
            if reach(a) and reach(byid[m]):
                mates[a["id"]] = m
            elif col(a) == "R":
                back.add(a["id"])
    furn = [r for r in furn if r["id"] not in back]
    fids = {r["id"] for r in furn}
    rows, used = [], set()
    for a in sorted(furn, key=lambda r: r["lbox"][1]):
        if a["id"] in used:
            continue
        group = [a] + ([byid[mates[a["id"]]]] if a["id"] in mates else [])
        used.update(b["id"] for b in group)
        group.sort(key=lambda r: r["lbox"][0])
        bx = [r["lbox"] for r in group]
        rows.append({"ids": [r["id"] for r in group], "box": [min(b[0] for b in bx), min(b[1] for b in bx),
                                                              max(b[2] for b in bx), max(b[3] for b in bx)]})
    units = []
    if rows:
        rows.sort(key=lambda r: (r["box"][1] + r["box"][3]) / 2)
        bands = []
        for r in rows:       # rows less than 40 px apart share a band
            if bands and r["box"][1] - bands[-1]["y1"] < 40:
                bands[-1]["y1"] = max(bands[-1]["y1"], r["box"][3]); bands[-1]["rows"].append(r)
            else:
                bands.append({"y0": r["box"][1], "y1": r["box"][3], "rows": [r]})
        x0 = min(r["box"][0] for r in rows) - PAD
        x1 = max(r["box"][2] for r in rows) + PAD
        units.append({"key": f"p{page:04d}-F", "bands": [(x0, b["y0"] - PAD, x1, b["y1"] + PAD) for b in bands],
                      "rows": [{"ids": r["ids"], "band": i, "cy": (r["box"][1] + r["box"][3]) / 2}
                               for i, b in enumerate(bands) for r in b["rows"]]})
    # body columns, with the line build's "+" lines no kraken box covers
    # A "+" line matches a kraken box it overlaps down and across by more than half (finding 3), and
    # never a body box moved to F (its number there covers both columns' ink)
    plus = {}
    moved = {r["id"] for r in furn if r["kind"] == "body"}
    for c in "LR":
        mine = [r for r in ft2 if col(r) == c and r["id"] not in fids]
        ids = {r["id"] for r in ft2}
        lines = [{"ids": [r["id"]], "box": r["lbox"]} for r in mine]
        taken = set()
        for x in lj:
            if x["col"] != c or x["id"] in ids:
                continue
            cands = [(yov(r["lbox"], x["lbox"]), r["id"]) for r in ft2 if col(r) == c and r["id"] not in taken | moved
                     and xov(r["lbox"], x["lbox"]) > 0.5]
            top = max(cands, default=(0, None))
            if top[0] > 0.5:
                plus[x["id"]] = top[1]; taken.add(top[1])
            else:
                lines.append({"ids": [x["id"]], "box": x["lbox"]})
        if not lines:
            continue
        lines.sort(key=lambda l: (l["box"][1] + l["box"][3]) / 2)
        bx = [l["box"] for l in lines]
        late = [l["ids"][0] for l in lines if (l["box"][2] - 10 > gutter if c == "L" else l["box"][0] + 10 < gutter)]
        if late:      # the crop stops at the gutter (finding 4): these boxes' ink runs past it
            print(f"  p{page:04d}-{c}: boxes past the gutter, cut at it: {late}")
        x0, x1 = (min(b[0] for b in bx) - PAD, gutter) if c == "L" else (gutter, max(b[2] for b in bx) + PAD)
        units.append({"key": f"p{page:04d}-{c}", "bands": [(x0, min(b[1] for b in bx) - PAD, x1, max(b[3] for b in bx) + PAD)],
                      "rows": [{"ids": l["ids"], "band": 0, "cy": (l["box"][1] + l["box"][3]) / 2} for l in lines]})
    return units, plus


def render(im, unit, dest):
    """The unit's bands cut from the page, one under another (20 px of white between), a white
    strip at the left with a red number level with each row; scaled to the API's limits."""
    from PIL import Image, ImageDraw, ImageFont
    crops = [im.crop((max(x0, 0), max(y0, 0), min(x1, im.width), min(y1, im.height))) for x0, y0, x1, y1 in unit["bands"]]
    GAP = 20
    w = max(c.width for c in crops) + STRIP
    h = sum(c.height for c in crops) + GAP * (len(crops) - 1)
    lo, hi = 0.25, 1.56          # no larger than the test's columns (scale 1.55-1.56): the glyph size tested
    if fits(round(w * hi), round(h * hi)):
        lo = hi
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fits(round(w * mid), round(h * mid)) else (lo, mid)
    s = lo
    W2, H2, strip = round(w * s), round(h * s), round(STRIP * s)
    canvas = Image.new("P", (W2, H2), 254)
    canvas.putpalette([v for g in range(255) for v in (g, g, g)] + [220, 0, 0])
    tops, y = [], 0
    for c in crops:
        tops.append(y)
        g = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS).point(lambda v: min(v, 254))
        canvas.paste(Image.frombytes("P", g.size, g.tobytes()), (strip, round(y * s)))   # grey v is palette index v
        y += c.height + GAP
    d = ImageDraw.Draw(canvas)
    d.fontmode = "1"
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", max(round(15 * s), 12))
    out = []
    for n, r in enumerate(unit["rows"], 1):
        b = unit["bands"][r["band"]]
        cy = (tops[r["band"]] + r["cy"] - max(b[1], 0)) * s
        d.text((strip - round(6 * s), cy), str(n), fill=RED, font=font, anchor="rm")
        out.append({"n": n, "ids": r["ids"]})
    canvas.save(dest, optimize=True)
    return {"size": [W2, H2], "tokens": math.ceil(W2 / 28) * math.ceil(H2 / 28), "rows": out}


def prod_images(pages):
    PROD.mkdir(parents=True, exist_ok=True); (PROD / "img").mkdir(exist_ok=True)
    idx_path = PROD / "index.jsonl"
    done = {json.loads(l)["page"] for l in open(idx_path)} if idx_path.exists() else set()
    want = set(pages) - done
    if not want:
        print("all pages already in index.jsonl"); return
    G = {s["page"]: s["gutter"] for s in json.load(open(W / "out/t1/split.json")) if "gutter" in s}
    ft2 = collections.defaultdict(list)
    for r in jsonl(W / "read-ft2/t1.jsonl"):
        p = int(r["id"][4:8])
        if p in want:
            ft2[p].append(r)
    lj = collections.defaultdict(list)
    with open(W / "cmp-kraken/lines.jsonl", encoding="utf-8") as f:
        for l in f:
            if '"tome": "t1"' in l[:80]:
                r = json.loads(l)
                if r["page"] in want:
                    lj[r["page"]].append({"id": r["id"], "col": r["col"], "lbox": r["lbox"]})
    with open(idx_path, "a", encoding="utf-8") as idx:
        for page in sorted(want):
            if not ft2[page] and not lj[page]:
                idx.write(json.dumps({"page": page, "units": [], "plus": {}}) + "\n"); continue
            units, plus = page_units(page, ft2[page], lj[page], G[page])
            im = page_gray(page)
            rec = {"page": page, "units": [], "plus": plus}
            for u in units:
                dest = PROD / "img" / f"{u['key']}.png"
                rec["units"].append({"key": u["key"], "img": str(dest), **render(im, u, dest)})
            idx.write(json.dumps(rec) + "\n"); idx.flush()
            print(page, [(u["key"], len(u["rows"]), u["tokens"]) for u in rec["units"]], flush=True)


def prod_index():
    return {r["page"]: r for r in jsonl(PROD / "index.jsonl")} if (PROD / "index.jsonl").exists() else {}


def prod_check(pages):
    """Every kraken box on the pages numbered exactly once; the "+" lines matched or numbered."""
    idx = prod_index()
    ft2 = {r["id"] for r in jsonl(W / "read-ft2/t1.jsonl") if int(r["id"][4:8]) in pages}
    seen = collections.Counter(i for p in pages if p in idx for u in idx[p]["units"] for r in u["rows"] for i in r["ids"])
    plus_numbered = {i for i in seen if "+" in i}
    plus_matched = {k for p in pages if p in idx for k in idx[p]["plus"]}
    print(f"pages {len(pages)}, indexed {sum(p in idx for p in pages)}; kraken boxes {len(ft2)}; numbered kraken ids "
          f"{len(set(seen) - plus_numbered)}; missing {len(ft2 - set(seen))}; not kraken's and not '+' "
          f"{len(set(seen) - ft2 - plus_numbered)}; numbered twice {sum(v > 1 for v in seen.values())}; "
          f"'+' lines matched to a kraken box {len(plus_matched)}, numbered on their own {len(plus_numbered)}")
    rows = sum(len(u["rows"]) for p in pages if p in idx for u in idx[p]["units"])
    print("units", sum(len(idx[p]["units"]) for p in pages if p in idx), "numbered rows", rows)
    problems = [f"page {p} not in index.jsonl" for p in pages if p not in idx]
    problems += [f"not numbered: {i}" for i in sorted(ft2 - set(seen))]
    problems += [f"numbered {v} times: {i}" for i, v in sorted(seen.items()) if v > 1]
    problems += [f"numbered, neither kraken's nor '+': {i}" for i in sorted(set(seen) - ft2 - plus_numbered)]
    for x in problems[:20]:
        print("  PROBLEM", x)
    return problems


def ledger():
    return jsonl(PROD / "batches.jsonl") if (PROD / "batches.jsonl").exists() else []


def batches():
    """The batches made: ledger records with an id."""
    return [b for b in ledger() if "id" in b]


def pending():
    """Pending records (written just before a create) that no batch record resolves: the create may
    or may not have reached the API (finding 9).  Check the console, then add the batch's record by hand."""
    done = {b.get("pending") for b in batches()}
    return [b for b in ledger() if "id" not in b and b["pending"] not in done]


def rows_hash(unit):
    """The request's number-to-id map, hashed: stored per request at submit (finding 7)."""
    import hashlib
    return hashlib.sha256(json.dumps([[r["n"], r["ids"]] for r in unit["rows"]]).encode()).hexdigest()


def changed_maps(b, units):
    """custom_ids of batch b whose number-to-id map is not the one submitted (batches made before
    2026-12-12 evening carry no maps: audit 5 found their index records unchanged)."""
    return [c for c, h in b.get("maps", {}).items() if c.split("-", 1)[1] not in units or rows_hash(units[c.split("-", 1)[1]]) != h]


def spent():
    """Dollars of production batches fetched so far (batch prices), and the batches not yet fetched."""
    cost, open_ = 0.0, []
    for b in batches():
        f = PROD / "results" / f"{b['id']}.jsonl"
        if not f.exists():
            open_.append(b["id"]); continue
        for r in jsonl(f):
            if r["result"]["type"] == "succeeded":
                u = r["result"]["message"]["usage"]
                cost += (u["input_tokens"] + (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)) * PRICE["opus"][0] / 1e6
                cost += u["output_tokens"] * PRICE["opus"][1] / 1e6
    return cost, open_


def prod_submit(pages, dry=False):
    import anthropic, fcntl, uuid
    pages = sorted(set(pages))
    PROD.mkdir(parents=True, exist_ok=True)
    lock = open(PROD / "submit.lock", "w")
    try:                       # two submitters would read the same ledger (finding 9)
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit("refusing: another prod-submit holds submit.lock")
    if pending():
        sys.exit(f"refusing: a create may have gone through without its record: {[b['pending'] for b in pending()]}")
    if prod_check(pages):      # every requested page indexed, every kraken box numbered once (finding 8)
        sys.exit("refusing: prod_check found problems on the requested pages")
    idx = prod_index()
    sent = {c for b in ledger() for c in b["custom_ids"]}
    units = [(p, u) for p in pages for u in idx[p]["units"]]
    todo = [(p, u) for p, u in units if f"opus-{u['key']}" not in sent]
    print(f"{len(units)} units on the pages, {len(units) - len(todo)} already sent, {len(todo)} to send")
    if not todo:
        return
    # the cost guard: measured rates from the test (text input ~1,300 tokens a request beside the image;
    # output 27 tokens a row), with 20% for safety
    est = sum(((u["tokens"] + 1300) * PRICE["opus"][0] + 27 * len(u["rows"]) * PRICE["opus"][1]) / 1e6 for _, u in todo) * 1.2
    have, open_ = spent()
    print(f"estimate ${est:.2f} for these; fetched so far ${have:.2f}; {len(open_)} batches not yet fetched")
    if open_ or have + est > CAP:
        sys.exit(f"refusing: batches not yet fetched {open_}, or ${have + est:.2f} would pass the ${CAP} cap")
    size, chunks, maps = 0, [[]], {}
    for p, u in todo:
        maps[f"opus-{u['key']}"] = rows_hash(u)
        data = base64.standard_b64encode(Path(u["img"]).read_bytes()).decode()
        req = {"custom_id": f"opus-{u['key']}", "params": {
            "model": PROD_MODEL, "max_tokens": 16000, "system": SYSTEM_PROD,
            "output_config": {"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}},
            "messages": [{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": data}},
                {"type": "text", "text": f"This image has red numbers 1 to {len(u['rows'])}. Transcribe the printed line beside each."}]}]}}
        n = len(json.dumps(req)) + 100
        if size + n > BATCH_BYTES and chunks[-1]:
            chunks.append([]); size = 0
        chunks[-1].append(req); size += n
    print(f"{len(chunks)} batches: " + ", ".join(f"{len(c)} requests / {sum(len(json.dumps(r)) for r in c) / 1e6:.0f} MB" for c in chunks))
    if dry:
        return
    # no retries: a create that times out after the server took it would be sent twice
    client = anthropic.Anthropic(max_retries=0, timeout=3600)
    def log(rec):
        with open(PROD / "batches.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n"); f.flush(); __import__("os").fsync(f.fileno())
    for c in chunks:
        # the pending record goes down first: if the process dies inside create, its units still count
        # as sent and the next run refuses until a person settles it (finding 9)
        cids, token = [r["custom_id"] for r in c], uuid.uuid4().hex
        log({"pending": token, "created": time.strftime("%Y-%m-%d %H:%M:%S"), "custom_ids": cids})
        b = client.messages.batches.create(requests=c)
        log({"id": b.id, "pending": token, "created": time.strftime("%Y-%m-%d %H:%M:%S"), "custom_ids": cids,
             "maps": {k: maps[k] for k in cids}})
        print("batch", b.id, len(c), "requests", b.processing_status, flush=True)


def prod_fetch():
    import anthropic
    client = anthropic.Anthropic()
    (PROD / "results").mkdir(exist_ok=True)
    units = {u["key"]: u for r in prod_index().values() for u in r["units"]}
    for b in batches():
        dest = PROD / "results" / f"{b['id']}.jsonl"
        if dest.exists():
            continue
        if changed_maps(b, units):      # finding 7: the index is not the one these requests were numbered by
            sys.exit(f"refusing {b['id']}: number-to-id map changed since submit for {changed_maps(b, units)[:5]}")
        while True:
            st = client.messages.batches.retrieve(b["id"])
            print(time.strftime("%H:%M:%S"), b["id"], st.processing_status, st.request_counts.to_dict(), flush=True)
            if st.processing_status == "ended":
                break
            time.sleep(60)
        tmp = dest.with_suffix(".part")
        with open(tmp, "w", encoding="utf-8") as f:
            for r in client.messages.batches.results(b["id"]):
                f.write(json.dumps(r.to_dict(), ensure_ascii=False) + "\n")
        tmp.rename(dest)
        print("wrote", dest, flush=True)


def _letters(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", (t or "").lower()).replace("æ", "ae").replace("œ", "oe")
    return re.sub(r"[^a-z]", "", t)


def shifted(text, krows, j):
    """-1 or +1 if text reads like kraken's row above or below much better than its own row (by 0.2,
    and at least 0.6, letters only); else 0.  A swap or a slip by one row (finding 5)."""
    a = _letters(text)
    if len(a) < 6:
        return 0
    r = lambda b: difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() if b else 0.0
    own = r(_letters(krows[j]))
    for d in (-1, 1):
        if 0 <= j + d < len(krows) and len(_letters(krows[j + d])) >= 6:
            nb = r(_letters(krows[j + d]))
            if nb > own + 0.2 and nb >= 0.6:
                return d
    return 0


OK_CHARS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 æœÆŒ"
               "àáâäèéêëìíîïòóôöùúûüÀÁÂÄÈÉÊËÌÍÎÏÒÓÔÖÙÚÛÜ"
               ".,;:?!()[]{}-–—'\"«»„“”‘’‚§*/&+=%†·"
               "⁰¹²³⁴⁵⁶⁷⁸⁹")


def prod_flags():
    idx = prod_index()
    units = {u["key"]: u for r in idx.values() for u in r["units"]}
    kr = {r["id"]: r["text"] for r in jsonl(W / "read-ft2/t1.jsonl")}
    lj_ocr = {}
    plus_ids = {i for u in units.values() for row in u["rows"] for i in row["ids"] if "+" in i}
    if plus_ids:
        with open(W / "cmp-kraken/lines.jsonl", encoding="utf-8") as f:
            for l in f:
                if '+' in l[:60]:
                    r = json.loads(l)
                    if r["id"] in plus_ids:
                        lj_ocr[r["id"]] = " ".join(w for w, _ in r["ocr"])
    aliases = collections.defaultdict(list)      # kraken id -> the "+" lines matched to it (finding 3)
    for r in idx.values():
        for p_, k_ in r["plus"].items():
            aliases[k_].append(p_)
    flags, out = [], []
    tally = collections.Counter()
    tin = tout = 0
    seen = set()
    for b in batches():
        f = PROD / "results" / f"{b['id']}.jsonl"
        if not f.exists():
            tally["batch not fetched"] += 1; continue
        got_ids, changed = set(), set(changed_maps(b, units))
        for r in jsonl(f):
            cid = r["custom_id"]
            if cid not in b["custom_ids"]:   # checked first: a stray must not block its own batch's result
                flags.append({"kind": "custom_id not in its batch", "custom_id": cid, "batch": b["id"]}); continue
            got_ids.add(cid)
            if cid in seen:               # finding 6: a result is read once, from its own batch
                flags.append({"kind": "repeated custom_id", "custom_id": cid, "batch": b["id"]}); continue
            seen.add(cid)
            if cid in changed:            # finding 7
                flags.append({"kind": "index changed since submit", "custom_id": cid, "batch": b["id"]}); continue
            key = cid.split("-", 1)[1]; u = units[key]
            res = r["result"]
            if res["type"] != "succeeded":
                flags.append({"kind": "request " + res["type"], "custom_id": cid}); continue
            msg = res["message"]; us = msg["usage"]
            tin += us["input_tokens"] + (us.get("cache_read_input_tokens") or 0) + (us.get("cache_creation_input_tokens") or 0)
            tout += us["output_tokens"]
            if msg["stop_reason"] != "end_turn":
                flags.append({"kind": "stop " + str(msg["stop_reason"]), "custom_id": cid}); continue
            lines = json.loads(next(x["text"] for x in msg["content"] if x["type"] == "text"))["lines"]
            byn = collections.defaultdict(list)
            for g in lines:
                byn[g["n"]].append(g["text"])
            N = len(u["rows"])
            for n in sorted(byn):
                if not 1 <= n <= N:
                    flags.append({"kind": "extra number", "custom_id": cid, "n": n, "text": byn[n]})
            ktext = lambda ids: " / ".join(kr.get(i, lj_ocr.get(i, "")) for i in ids)
            krows = [ktext(row["ids"]) for row in u["rows"]]
            for j, row in enumerate(u["rows"]):
                n, ids = row["n"], row["ids"]
                base = {"id": ids[0], "custom_id": cid, "n": n}
                if n not in byn:
                    flags.append({"kind": "missing number", **base}); continue
                if len(byn[n]) > 1:       # finding 5: neither value is published
                    flags.append({"kind": "duplicate number", **base, "text": byn[n]}); continue
                text = byn[n][0]
                rec = {"id": ids[0], "text": text, "model": msg["model"], "batch": b["id"], "custom_id": cid}
                if len(ids) > 1:
                    rec["ids"] = ids
                if any(aliases.get(i) for i in ids):
                    rec["aliases"] = [a for i in ids for a in aliases.get(i, [])]
                out.append(rec)
                if not any(c.isalnum() for c in text) and any(c.isalpha() for c in krows[j]):
                    flags.append({"kind": "blank, kraken has text", **base, "text": text, "kraken": krows[j]})
                sh = shifted(text, krows, j)
                if sh:
                    flags.append({"kind": "likely shift", **base, "text": text, "kraken": krows[j],
                                  "reads_like": u["rows"][j + sh]["ids"], "kraken_there": krows[j + sh]})
                odd = sorted({c for c in text if c not in OK_CHARS})
                if odd:
                    flags.append({"kind": "odd character", **base, "text": text,
                                  "chars": [f"U+{ord(c):04X} {__import__('unicodedata').name(c, '?')}" for c in odd]})
                kw = sum(len((kr.get(i) if i in kr else lj_ocr.get(i, "")).split()) for i in ids)
                if len(text.split()) <= kw - 2:
                    flags.append({"kind": "short of kraken by 2+ words", **base, "text": text, "kraken": krows[j]})
        for cid in b["custom_ids"]:
            if cid not in got_ids:
                flags.append({"kind": "no result", "custom_id": cid})
    for fl in flags:
        tally[fl["kind"]] += 1
    (PROD / "read.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out))
    (PROD / "flags.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in flags))
    expected = sum(len(u["rows"]) for b in batches() for cid in b["custom_ids"] for u in [units[cid.split("-", 1)[1]]])
    cost = tin * PRICE["opus"][0] / 1e6 + tout * PRICE["opus"][1] / 1e6
    print(f"rows read {len(out)} of {expected} sent; tokens in {tin}, out {tout}; cost ${cost:.2f}")
    for k_, v in tally.most_common():
        print(f"{v:6d}  {k_}")


# --- selftest (Codex review 2026-12-12; each case written to fail on the code it reviewed) ---

def selftest():
    import types, hashlib
    fails = []

    def ok(name, cond):
        print(("ok   " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    def case(name, fn):
        try:
            ok(name, bool(fn()))
        except BaseException as e:      # a missing function or a refusal the case did not expect
            ok(f"{name} ({type(e).__name__}: {e})", False)

    box = lambda i, kind, b, text="x": {"id": f"t1-p0010-{i}", "kind": kind, "lbox": b, "text": text}
    rows = lambda units, key: [r["ids"] for u in units if u["key"] == key for r in u["rows"]]
    short = lambda ids: [[i[9:] for i in r] for r in ids]

    # 1. an F pair takes each other's best level match, and both meet the gutter
    ft2 = [box("L-n00", "note", [50, 100, 495, 120]), box("R-n00", "note", [505, 112, 950, 132]),
           box("R-n01", "note", [505, 100, 950, 120]), box("L-n01", "note", [50, 122, 495, 142])]
    u, _ = page_units(10, ft2, [], 500)
    case("1 F pairs are mutual best matches", lambda: short(rows(u, "p0010-F")) == [["L-n00", "R-n01"], ["L-n01", "R-n00"]])
    ft2 = [box("L-n00", "note", [50, 100, 300, 120]), box("R-n00", "note", [505, 100, 700, 120]), box("L-00", "body", [50, 10, 495, 30])]
    u, _ = page_units(10, ft2, [], 500)
    case("1 two notes side by side, not at the gutter: no pair; the right one numbered in its column",
         lambda: short(rows(u, "p0010-F")) == [["L-n00"]] and ["t1-p0010-R-n00"] in rows(u, "p0010-R"))
    # 2. one note moves at most one body box, its best level match
    ft2 = [box("R-n00", "note", [505, 101, 950, 121]), box("L-40", "body", [50, 100, 495, 120]),
           box("L-41", "body", [50, 110, 495, 130])]
    u, _ = page_units(10, ft2, [], 500)
    case("2 one note moves one body box into F", lambda: short(rows(u, "p0010-F")) == [["L-40", "R-n00"]]
         and rows(u, "p0010-L") == [["t1-p0010-L-41"]])
    # 3. a "+" box matches only a box it overlaps across as well as down, and never a box moved to F
    ft2 = [box("L-05", "body", [100, 200, 499, 220])]
    lj = [{"id": "t1-p0010-L-05+u1", "col": "L", "lbox": [5, 200, 55, 220]}]
    u, plus = page_units(10, ft2, lj, 500)
    case("3 a '+' box beside a box, not over it, is numbered on its own",
         lambda: plus == {} and ["t1-p0010-L-05+u1"] in rows(u, "p0010-L"))
    ft2 = [box("R-n00", "note", [505, 101, 950, 121]), box("L-40", "body", [50, 100, 495, 120])]
    lj = [{"id": "t1-p0010-L-40+u1", "col": "L", "lbox": [60, 100, 480, 120]}]
    u, plus = page_units(10, ft2, lj, 500)
    case("3 a '+' box is never matched into a body box moved to F", lambda: plus == {})

    # prod_flags, prod_check, prod_submit, prod_fetch on a made-up run
    g = globals()
    saved = {k: g[k] for k in ("PROD", "W")}
    real_anthropic = sys.modules.get("anthropic")
    calls = []

    class Batches:
        def __init__(self, mode): self.mode = mode
        def create(self, requests):
            calls.append(("create", [r["custom_id"] for r in requests]))
            if self.mode == "timeout":
                raise TimeoutError("no answer")
            return types.SimpleNamespace(id=f"msgbatch_new{len(calls)}", processing_status="in_progress")
        def retrieve(self, bid):
            calls.append(("retrieve", bid)); raise AssertionError("retrieve called")
        def results(self, bid):
            calls.append(("results", bid)); raise AssertionError("results called")

    def stub(mode="ok"):
        m = types.ModuleType("anthropic")
        m.Anthropic = lambda **kw: types.SimpleNamespace(messages=types.SimpleNamespace(batches=Batches(mode)))
        sys.modules["anthropic"] = m

    def result(cid, lines):
        msg = {"model": "claude-opus-5-5", "stop_reason": "end_turn", "usage": {"input_tokens": 10, "output_tokens": 10},
               "content": [{"type": "text", "text": json.dumps({"lines": [{"n": n, "text": t} for n, t in lines]})}]}
        return {"custom_id": cid, "result": {"type": "succeeded", "message": msg}}

    def put(p, recs):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")

    try:
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            g["W"], g["PROD"] = td / "work", td / "work/llm-read/t1"
            KR = {"L-00": "alpha beta gamma delta", "L-01": "epsilon zeta eta theta", "L-02": "iota kappa lambda mu",
                  "L-03": "nu xi omicron pi rho", "R-00": "QUOMODO INTELLIGENDA SIT", "R-01": "sigma tau upsilon phi"}
            put(W / "read-ft2/t1.jsonl", [{"id": f"t1-p0010-{k}", "kind": "body", "lbox": [0, 0, 1, 1], "text": v} for k, v in KR.items()]
                + [{"id": f"t1-p0011-{c}-00", "kind": "body", "lbox": [0, 0, 1, 1], "text": "chi psi omega"} for c in "LR"])
            put(W / "cmp-kraken/lines.jsonl", [])
            img = PROD / "img/x.png"; img.parent.mkdir(parents=True); img.write_bytes(b"png")
            unit = lambda key, ids: {"key": key, "img": str(img), "size": [10, 10], "tokens": 100,
                                     "rows": [{"n": n, "ids": [f"t1-{key[:5]}-{i}"]} for n, i in enumerate(ids, 1)]}
            idx = [{"page": 10, "units": [unit("p0010-L", ["L-00", "L-01", "L-02", "L-03"]), unit("p0010-R", ["R-00", "R-01"])],
                    "plus": {"t1-p0010-L-00+u1": "t1-p0010-L-00"}},
                   {"page": 11, "units": [unit("p0011-L", ["L-00"]), unit("p0011-R", ["R-00"])], "plus": {}}]
            put(PROD / "index.jsonl", idx)
            old = json.loads(json.dumps(idx[1]["units"][1])); old["rows"][0]["ids"] = ["t1-p0011-R-99"]
            put(PROD / "batches.jsonl", [
                {"id": "b1", "created": "x", "custom_ids": ["opus-p0010-L", "opus-p0010-R"]},
                {"id": "b2", "created": "x", "custom_ids": ["opus-p0011-R"],
                 "maps": {"opus-p0011-R": hashlib.sha256(json.dumps([[r["n"], r["ids"]] for r in old["rows"]]).encode()).hexdigest()}},
                {"id": "b3", "created": "x", "custom_ids": ["opus-p0011-L"]}])
            put(PROD / "results/b1.jsonl", [
                result("opus-p0010-L", [(1, KR["L-00"]), (2, KR["L-02"]), (3, KR["L-01"]), (4, "nu xi"), (4, KR["L-03"])]),
                result("opus-p0010-R", [(1, ""), (2, KR["R-01"])]),
                result("opus-p0010-L", [(1, KR["L-00"]), (2, KR["L-01"]), (3, KR["L-02"]), (4, KR["L-03"])]),
                result("opus-p0011-L", [(1, "chi psi omega")])])
            put(PROD / "results/b2.jsonl", [result("opus-p0011-R", [(1, "chi psi omega")])])
            put(PROD / "results/b3.jsonl", [result("opus-p0011-L", [(1, "chi psi omega")])])   # the real one, after b1's stray
            import contextlib, io
            with contextlib.redirect_stdout(io.StringIO()):
                prod_flags()
            read = jsonl(PROD / "read.jsonl"); flags = jsonl(PROD / "flags.jsonl")
            kinds = collections.Counter(f["kind"] for f in flags)
            got = collections.Counter(r["id"] for r in read)
            print("     flags:", dict(kinds))
            case("5 a blank where kraken has text is flagged", lambda: any(f.get("id") == "t1-p0010-R-00" and "blank" in f["kind"] for f in flags))
            case("5 a duplicate number is flagged and neither value published",
                 lambda: kinds["duplicate number"] == 1 and "t1-p0010-L-03" not in got)
            case("5 two swapped lines are flagged as a likely shift",
                 lambda: {f.get("id") for f in flags if "shift" in f["kind"]} == {"t1-p0010-L-01", "t1-p0010-L-02"})
            case("6 a repeated custom_id is flagged and its rows written once",
                 lambda: kinds["repeated custom_id"] == 1 and got["t1-p0010-L-00"] == 1)
            case("6 a custom_id not in its batch is flagged, and its own batch's result is still written once",
                 lambda: kinds["custom_id not in its batch"] == 1 and got["t1-p0011-L-00"] == 1 and kinds["repeated custom_id"] == 1)
            case("7 a result whose number-to-id map changed since submit is not written",
                 lambda: kinds["index changed since submit"] == 1 and "t1-p0011-R-00" not in got)
            case("3 the '+' alias rides on its kraken box's record",
                 lambda: [r.get("aliases") for r in read if r["id"] == "t1-p0010-L-00"] == [["t1-p0010-L-00+u1"]])
            # 7. prod_fetch refuses to fetch into a changed map (b2 has no results file yet)
            (PROD / "results/b2.jsonl").unlink()
            stub(); calls.clear()
            case("7 prod_fetch refuses a batch whose map changed, before asking the API",
                 lambda: _exits(prod_fetch) and not calls)
            (PROD / "results/b2.jsonl").write_text(json.dumps(result("opus-p0011-R", [(1, "chi psi omega")])) + "\n")

            # 8. coverage: a requested page absent from the index, or a box numbered twice, stops prod_submit
            put(PROD / "batches.jsonl", [])
            put(W / "read-ft2/t1.jsonl", [{"id": f"t1-p00{p}-L-00", "kind": "body", "lbox": [0, 0, 1, 1], "text": "a"} for p in (20, 21, 22)])
            put(PROD / "index.jsonl", [{"page": p, "units": [unit(f"p00{p}-L", ["L-00"])], "plus": {}} for p in (20, 22)])
            stub(); calls.clear()
            case("8 prod_submit refuses when a requested page is not in the index",
                 lambda: _exits(lambda: prod_submit(range(20, 23))) and not calls)
            put(PROD / "index.jsonl", [{"page": p, "units": [unit(f"p00{p}-L", ["L-00", "L-00"] if p == 21 else ["L-00"])], "plus": {}}
                                       for p in (20, 21, 22)])
            with contextlib.redirect_stdout(io.StringIO()):
                pr = prod_check(range(20, 23))
            case("8 prod_check reports a box numbered twice", lambda: bool(pr))
            put(PROD / "batches.jsonl", []); calls.clear()
            case("8 prod_submit refuses when prod_check finds a problem",
                 lambda: _exits(lambda: prod_submit(range(20, 23))) and not calls)
            # 9. repeated pages; a create that may have gone through leaves a pending record that blocks a rerun
            case("9 page_range drops a repeated page", lambda: list(page_range("20,20,22")) == [20, 22])
            put(PROD / "index.jsonl", [{"page": p, "units": [unit(f"p00{p}-L", ["L-00"])], "plus": {}} for p in (20, 21, 22)])
            put(PROD / "batches.jsonl", []); stub("timeout"); calls.clear()
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    prod_submit(page_range("20,20"))
            except BaseException:
                pass
            led = jsonl(PROD / "batches.jsonl") if (PROD / "batches.jsonl").exists() else []
            case("9 one request per unit even when a page is asked twice", lambda: calls[:1] == [("create", ["opus-p0020-L"])])
            case("9 a pending record is written before create and stays when create fails",
                 lambda: any(r.get("pending") and "id" not in r for r in led))
            stub(); calls.clear()
            case("9 a rerun refuses while a pending record is unresolved",
                 lambda: _exits(lambda: prod_submit(page_range("21"))) and not calls)
            put(PROD / "batches.jsonl", []); stub(); calls.clear()
            with contextlib.redirect_stdout(io.StringIO()):
                prod_submit(page_range("21"))
            led = jsonl(PROD / "batches.jsonl")
            case("9 a successful create resolves its pending record; the batch keeps its maps",
                 lambda: [b["id"] for b in batches()] == ["msgbatch_new1"] and not pending()
                 and set(batches()[0]["maps"]) == {"opus-p0021-L"})
    finally:
        g.update(saved)
        if real_anthropic is None:
            sys.modules.pop("anthropic", None)
        else:
            sys.modules["anthropic"] = real_anthropic
    print(f"{len(fails)} failed" if fails else "all passed")
    sys.exit(1 if fails else 0)


def _exits(fn):
    """True if fn stops with SystemExit (a refusal), with its printing kept quiet."""
    import contextlib, io
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            fn()
    except SystemExit:
        return True
    return False


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "selftest":
        selftest()
    if cmd == "prod-images":
        prod_images(page_range(sys.argv[2])); sys.exit(1 if prod_check(page_range(sys.argv[2])) else 0)
    if cmd == "prod-check":
        sys.exit(1 if prod_check(page_range(sys.argv[2])) else 0)
    if cmd == "prod-submit":
        prod_submit(page_range(sys.argv[2]), dry="--dry" in sys.argv); sys.exit()
    if cmd == "prod-fetch":
        prod_fetch(); sys.exit()
    if cmd == "prod-flags":
        prod_flags(); sys.exit()
    if cmd == "images":
        images()
    elif cmd == "submit":
        submit("--one" in sys.argv)
    elif cmd == "fetch":
        fetch()
    elif cmd == "score":
        score()
    else:
        sys.exit(__doc__)
