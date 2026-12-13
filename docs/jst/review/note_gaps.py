"""Tome 1 footnote lines on no review page and in no rulings file (12-13 audit): 1,288 of 1,423.

    python3 docs/jst/review/note_gaps.py list OUTDIR
    python3 docs/jst/review/note_gaps.py card-lines OUTDIR/cards.jsonl OUTDIR/card-lines.jsonl
    (line_review.py build --lines OUTDIR/card-lines.jsonl --ids OUTDIR/cards.jsonl ..., then:)
    python3 docs/jst/review/note_gaps.py annotate QDIR OUTDIR/cards.jsonl

The note lines are the notes track's build (scan/work/notes-ink/lines.jsonl: VN's note words placed
on each printed note line, with the print's note number). The sort only chooses the page (rule of
12-12): a card when kraken or Opus differs from VN's row under cal_judge.strict (case and punctuation
kept; spaces, accents, u/v, i/j, æ/ae, and note marks aside); every other line a quick check
(OUTDIR/quick.jsonl, with OUTDIR/status.jsonl in line-status form for quick_check.py --status-file).
The citation sweep's flags (scan/work/sweeps/citations/flags.jsonl) go in the card's note.

Rulings of these pages go in docs/jst/rulings/notes-adj-pNN.json (not vn-adj-: the ledger would read
those as body lines); docs/jst/corrections/note_rulings.py turns them into note verdicts.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cal_judge as C   # noqa: E402
import t1_gaps as G     # noqa: E402

S = C.S


def readers():
    op = {}
    for l in open(f"{S}/llm-read/t1/read.jsonl"):
        r = json.loads(l)
        for i in r.get("ids") or [r["id"]]:
            op[i] = r["text"]
    bad = {i for r in json.load(open(f"{S}/llm-read/t1/audit/miskeyed.json"))["rows"] for i in r["ids"]}
    cal = {}
    for f in ("t1.jsonl", "t1-252.jsonl"):
        for l in open(f"{S}/read-cal/{f}"):
            r = json.loads(l)
            cal[r["id"]] = r["text"]
    flags = {}
    for l in open(f"{S}/sweeps/citations/flags.jsonl"):
        r = json.loads(l)
        if r.get("id"):
            flags.setdefault(r["id"], []).append(f"citation sweep: {r['kind']} ({r.get('found', '')} | usual: {r.get('normal', '')})")
    return op, bad, cal, flags


def lst(out):
    op, bad, cal, flags = readers()
    on = G.covered()
    Path(out).mkdir(parents=True, exist_ok=True)
    cards, quick, status, seen = [], [], [], 0
    for l in open(f"{S}/notes-ink/lines.jsonl"):
        r = json.loads(l)
        i = r["id"]
        if r["tome"] != "t1":
            continue
        seen += 1
        if i in on:
            continue
        vn = " ".join(w for w, _ in r["vn"])
        kr = " ".join(w for w, _ in r["ocr"])
        o = "" if i in bad else op.get(i, "")
        status.append({"id": i, "status": "note", "ours": vn, "print": kr})
        if C.strict(kr) == C.strict(vn) and i not in bad and C.strict(o) == C.strict(vn) and i not in flags:
            quick.append({"id": i})
        else:
            cards.append({"id": i, "opus": o, "cal": cal.get(i, ""), "flags": flags.get(i, [])})
    for name, rows in (("cards", cards), ("quick", quick), ("status", status)):
        with open(f"{out}/{name}.jsonl", "w") as fh:
            for x in rows:
                fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    print(f"{out}: {seen} t1 note lines; {seen - len(status)} already on a page; cards {len(cards)}, quick checks {len(quick)}")


def card_lines(cards, out):
    """The note build's records for the cards' pages, in the line build's form line_review.py takes:
    word boxes (the note build has none) set to the line's box, `n_diff` from the strict test."""
    ids = {json.loads(l)["id"] for l in open(cards)}
    recs = [json.loads(l) for l in open(f"{S}/notes-ink/lines.jsonl")]
    pages = {(r["tome"], r["page"]) for r in recs if r["id"] in ids}
    with open(out, "w") as fh:
        for r in recs:
            if (r["tome"], r["page"]) in pages:
                r["ocr"] = [[w, r["lbox"]] for w, _ in r["ocr"]]
                r["n_diff"] = int(C.strict(" ".join(w for w, _ in r["ocr"])) != C.strict(" ".join(w for w, _ in r["vn"])))
                r.setdefault("kind", "note")
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(out, len(pages), "pages")


def annotate(qdir, cards):
    rows = {(r := json.loads(l))["id"]: r for l in open(cards)}
    qp = f"{qdir}/queue.json"
    q = json.load(open(qp))
    for e in q["entries"]:
        r = rows[e["id"]]
        e["ocr"] = [[w, None] for w in r["opus"].split()]
        e["alt_name"] = "Opus"
        e["alt2"], e["alt2_name"] = r["cal"].split(), "Calamari"
        e["note"] = "; ".join(["footnote line: kraken or Opus differs from VN's note"] + r["flags"])
    json.dump(q, open(qp, "w"), ensure_ascii=False, indent=0)
    print(qdir, len(q["entries"]), "cards annotated")


if __name__ == "__main__":
    {"list": lambda: lst(sys.argv[2]), "card-lines": lambda: card_lines(sys.argv[2], sys.argv[3]), "annotate": lambda: annotate(sys.argv[2], sys.argv[3])}[sys.argv[1]]()
