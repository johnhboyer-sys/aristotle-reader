"""Cards for the t1 lines (pdf pp. 252-882, and 6-251) where kraken reads as VN but Opus does not.

    python3 docs/jst/review/opus_cards.py ids OUT.jsonl [LO HI]   (pdf pages; default 252 882)
    (then cal_judge.py card-lines, line_review.py build --ids, and:)
    python3 docs/jst/review/opus_cards.py annotate QDIR OUT.jsonl

A line is in the set when line-status says "same" (kraken = VN), the Opus read folds
different from VN, and the line is not one of the rows the old furniture pairing keyed
to the wrong line (llm-read/t1/audit/miskeyed.json): their Opus text belongs elsewhere.
Calamari may agree with VN or not; the card shows it either way.  Every line goes to
John (rule of 12-12); nothing here decides a reading.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cal_judge as C  # noqa: E402

S = C.S


def ids(out, lo=252, hi=882):
    st = [json.loads(l) for l in open(f"{S}/line-status-t1.jsonl")]
    cal = {(r := json.loads(l))["id"]: r["text"] for f in ("t1.jsonl", "t1-252.jsonl") for l in open(f"{S}/read-cal/{f}")}   # pp. 6-251, 252-882
    op = {}
    for l in open(f"{S}/llm-read/t1/read.jsonl"):
        r = json.loads(l)
        for i in r.get("ids") or [r["id"]]:
            op[i] = r["text"]
    bad = {i for r in json.load(open(f"{S}/llm-read/t1/audit/miskeyed.json"))["rows"] for i in r["ids"]}
    rows, skipped = [], 0
    for s in st:
        i = s["id"]
        if not lo <= C.page_of(i) <= hi or s["status"] != "same" or i not in op:
            continue
        if C.fold(op[i]) == C.fold(s["ours"]):
            continue
        if i in bad:
            skipped += 1
            continue
        rows.append({"id": i, "opus": op[i], "cal": cal.get(i, ""),
                     "cal_agrees": C.fold(cal.get(i, "")) == C.fold(s["ours"])})
    with open(out, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(out, len(rows), "lines;", sum(not r["cal_agrees"] for r in rows), "where Calamari differs too;",
          skipped, "skipped as miskeyed")


def annotate(qdir, cards):
    rows = {(r := json.loads(l))["id"]: r for l in open(cards)}
    st = {(s := json.loads(l))["id"]: s for l in open(f"{S}/line-status-t1.jsonl")}
    qp = f"{qdir}/queue.json"
    q = json.load(open(qp))
    for e in q["entries"]:
        r = rows[e["id"]]
        if C.strict(e["base"]) != C.strict(st[e["id"]]["ours"]):
            e["base"] = st[e["id"]]["ours"]
        e["ocr"] = [[w, None] for w in r["opus"].split()]
        e["alt_name"] = "Opus"
        e["alt2"], e["alt2_name"] = r["cal"].split(), "Calamari"
        e["note"] = r.get("note") or "kraken reads as VN; Opus differs" + ("; Calamari agrees with VN" if r["cal_agrees"] else "; Calamari differs too")
    json.dump(q, open(qp, "w"), ensure_ascii=False, indent=0)
    print(qdir, len(q["entries"]), "cards annotated")


if __name__ == "__main__":
    {"ids": lambda: ids(sys.argv[2], *map(int, sys.argv[3:5])), "annotate": lambda: annotate(sys.argv[2], sys.argv[3])}[sys.argv[1]]()
