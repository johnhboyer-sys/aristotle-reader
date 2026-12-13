"""Tome 1 body lines that differ from VN and sit on no review page and in no rulings file (12-13 audit).

    python3 docs/jst/review/t1_gaps.py list OUTDIR

writes OUTDIR/cards.jsonl (rows for opus_cards.py annotate), OUTDIR/dropped.jsonl (lines with no VN
words, for dropped_cards.py), OUTDIR/quick.jsonl (ids for
quick_check.py build), and OUTDIR/left.jsonl (lines left off, each with its reason).  The sort only
chooses the page (rule of 12-12):

- card: kraken differs from VN; or kraken differs only in punctuation and Opus differs from VN under
  cal_judge.strict (case and punctuation kept); or kraken read nothing and Opus read text.
- quick check: kraken differs only in punctuation and Opus reads as VN under strict (kraken's specks);
  kraken read nothing and Opus read nothing (rules, gutter numbers).
- left off: lines our text has no words for that are not body text: footnote lines (the notes track),
  the printer's signature line, the colophon (pdf p. 882), the index of pp. 33-34 and the Isagoge
  summaries of pp. 419-421 (VN has neither; a question for John already, HANDOFF-JST.md).
"""
import glob, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cal_judge as C  # noqa: E402

S = C.S
NOTE = re.compile(r"^\s*(\d\)|[¹²³⁴⁵⁶⁷⁸⁹]|Lu:)|\b(Pa|Le|Vi) [IVXL]+\.|\(\d+ [ab] \d+\)")
SIGN = re.compile(r"Cursus Ph|THOMA,|Tipogra|Finito di stamp|Casa Edi")


def covered():
    on = set()
    for q in glob.glob(f"{S}/john-q/*/queue.json"):
        for e in json.load(open(q)).get("entries") or []:
            if isinstance(e, dict):
                on.add(e["id"])
    for f in glob.glob("docs/jst/rulings/*.json"):
        try:
            d = json.load(open(f))
        except ValueError:
            continue
        if isinstance(d, dict):
            on |= set(d)
    for f in glob.glob("docs/jst/rulings/*.jsonl"):
        for l in open(f):
            r = json.loads(l)
            on |= set(r.get("ids") or [r.get("id") or r.get("line")])
    return on


def lst(out):
    st = [json.loads(l) for l in open(f"{S}/line-status-t1.jsonl")]
    op = {}
    for l in open(f"{S}/llm-read/t1/read.jsonl"):
        r = json.loads(l)
        for i in r.get("ids") or [r["id"]]:
            op[i] = r["text"]
    cal = {}
    for f in ("t1.jsonl", "t1-252.jsonl"):
        for l in open(f"{S}/read-cal/{f}"):
            r = json.loads(l)
            cal[r["id"]] = r["text"]
    bad = {i for r in json.load(open(f"{S}/llm-read/t1/audit/miskeyed.json"))["rows"] for i in r["ids"]}
    on = covered()
    boxed = {}   # the line build's records: a line with none cannot be cropped; its own VN words decide the card kind
    for l in open(f"{S}/cmp-kraken/lines.jsonl"):
        r = json.loads(l)
        if r["tome"] == "t1":
            boxed[r["id"]] = bool(r["vn"])
    Path(out).mkdir(parents=True, exist_ok=True)
    cards, quick, left, dropped = [], [], [], []
    for s in st:
        i, ours, kr = s["id"], s["ours"], s["print"]
        if s["status"] not in ("differ", "punct", "empty") or i in on:
            continue
        o = "" if i in bad else op.get(i, "")
        p = C.page_of(i)
        why = None
        if not ours.strip():
            if p in (33, 34, 419, 420, 421):
                why = "VN has no text for these pages (index, Isagoge summaries)"
            elif p == 882 or SIGN.search(kr) or SIGN.search(o):
                why = "printer's signature line or colophon"
            elif NOTE.search(kr) or NOTE.search(o) or (p == 708 and i.startswith("t1-p0708-R-") and 36 <= int(i[11:13]) <= 47):
                why = "footnote line (notes track)"   # p. 708 R 36-47: the "Lu:" note (HANDOFF-JST 12-11)
            elif False:
                why = "footnote line (notes track)"
        if not why and i not in boxed:
            why = "no line box in the line build (full-width page line)"
        if why:
            left.append({"id": i, "why": why, "kraken": kr, "opus": o})
            continue
        row = {"id": i, "opus": o, "cal": cal.get(i, ""), "cal_agrees": C.fold(cal.get(i, "")) == C.fold(ours)}
        if not ours.strip() and not o.strip():   # nothing in VN, nothing in Opus: rules, gutter numbers, specks
            quick.append({"id": i})
        elif not ours.strip() and not boxed[i]:   # no VN words on the line: a dropped-line card (dropped_cards.py), not a line card
            row["note"] = "VN has no words on this printed line"
            dropped.append(row)
        elif s["status"] == "differ" or not ours.strip():
            row["note"] = "kraken differs from VN" + ("; Opus reads as VN" if C.fold(o) == C.fold(ours) else "; Opus differs too")
            cards.append(row)
        elif s["status"] == "punct":
            if i in op and i not in bad and C.strict(o) == C.strict(ours):
                quick.append({"id": i})
            else:
                row["note"] = "kraken differs from VN in punctuation only; Opus differs from VN too"
                cards.append(row)
        else:   # empty: kraken read nothing
            if o.strip():
                row["note"] = "kraken read nothing; Opus reads text"
                cards.append(row)
            else:
                quick.append({"id": i})
    for name, rows in (("cards", cards), ("quick", quick), ("left", left), ("dropped", dropped)):
        with open(f"{out}/{name}.jsonl", "w") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{out}: cards {len(cards)}, dropped-line cards {len(dropped)}, quick checks {len(quick)}, left off {len(left)}")
    import collections
    print(dict(collections.Counter(r["why"] for r in left)))


if __name__ == "__main__":
    {"list": lambda: lst(sys.argv[2])}[sys.argv[1]]()
