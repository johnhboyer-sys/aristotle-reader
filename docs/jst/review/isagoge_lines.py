"""The Isagoge chapter summaries (t1 pdf pp. 419-421 L), which VN lacks: John 12-13, "Isagoge summaries belong in."

    python3 docs/jst/review/isagoge_lines.py OUTDIR

Every printed line there with no VN words, as the readers give it: Opus's reading (llm-read) is the row's
text; the tag names the lines where kraken (cmp-kraken) or Calamari (read-cal) read otherwise, under
cal_judge.strict, and gives their readings. Writes for quick_check.py build:
OUTDIR/ids.jsonl, text.jsonl (--text), status.jsonl (--status-file), lines.jsonl (--lines: the read-ft2
line box, else cmp-kraken's: kraken's heading lines, ids +hN). A ruling of "right" means the print
reads as the row; these are additions to VN, and no ledger step reads them yet.
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cal_judge as C   # noqa: E402
import t1_gaps as G     # noqa: E402

S = C.S
PAGES = ("t1-p0419-", "t1-p0420-", "t1-p0421-L-")


def main(out):
    ours = {}
    for l in open(f"{S}/line-status-t1.jsonl"):
        r = json.loads(l)
        ours[r["id"]] = r["ours"]
    op, kr, cal, box = {}, {}, {}, {}
    for l in open(f"{S}/llm-read/t1/read.jsonl"):
        r = json.loads(l)
        for i in r.get("ids") or [r["id"]]:
            if i.startswith(PAGES):
                op[i] = r["text"]
    for l in open(f"{S}/read-cal/t1-252.jsonl"):
        r = json.loads(l)
        if r["id"].startswith(PAGES):
            cal[r["id"]] = r["text"]
    for l in open(f"{S}/cmp-kraken/lines.jsonl"):
        r = json.loads(l)
        if r["id"].startswith(PAGES):
            kr[r["id"]] = " ".join(w for w, _ in r["ocr"])
            box[r["id"]] = r
    ft2 = {}
    for l in open(f"{S}/read-ft2/t1.jsonl"):
        r = json.loads(l)
        if r["id"].startswith(PAGES):
            ft2[r["id"]] = r
    # -hNN (Opus, Calamari): running heads, and the title set across both columns, which kraken gives whole
    # as +hN lines; -nNN: the footnote, which the notes track holds. Lines already on a page stay there.
    on = G.covered()
    ids = sorted(i for i in set(op) | set(kr) | set(cal)
                 if not ours.get(i, "").strip() and not re.search(r"-[hn]\d\d$", i) and i not in on
                 and i not in ("t1-p0419-L-36", "t1-p0419-L-37"))   # the page's footnote (notes track: t1-p0419-R-n00)
    Path(out).mkdir(parents=True, exist_ok=True)
    files = {k: open(f"{out}/{k}.jsonl", "w") for k in ("ids", "text", "status", "lines")}
    n = agree = 0
    for i in ids:
        src = ft2.get(i) or box.get(i)
        if not src:
            print("no box:", i)
            continue
        t, p, c, ln = i[:2], int(i[4:8]), i[9], int(i[11:13]) - ("+h" in i)   # kraken's +hN heading stands above line NN
        text = op.get(i) or kr.get(i) or cal.get(i)
        other = [f"{name} reads: {v or '(nothing)'}" for name, v in (("kraken", kr.get(i)), ("Calamari", cal.get(i)))
                 if C.strict(v or "") != C.strict(text)]
        if not op.get(i):
            # a heading kraken reads as +hN: Opus and Calamari read it as -hNN lines, one per column (Grok 12-13, 4)
            heads = lambda d: " / ".join(v for k, v in sorted(d.items()) if re.match(rf"{i[:9]}[LR]-h\d\d$", k)) or "(nothing)"
            other = [f"Opus reads the page's heading lines as: {heads(op)}", f"Calamari: {heads(cal)}",
                     "the text is kraken's"]
        agree += not other
        tag = "Isagoge summary (VN lacks it)" + ("; " + "; ".join(other) if other else ": all three readers agree")
        files["ids"].write(json.dumps({"id": i}) + "\n")
        files["text"].write(json.dumps({"id": i, "text": text, "bin": tag}, ensure_ascii=False) + "\n")
        files["status"].write(json.dumps({"id": i, "status": "add", "ours": "", "print": kr.get(i, "")}, ensure_ascii=False) + "\n")
        lb = src["lbox"]
        files["lines"].write(json.dumps({"id": i, "tome": t, "page": p, "col": c, "line": ln, "lbox": lb,
                                         "ocr": [[w, lb] for w in text.split()], "vn": []}, ensure_ascii=False) + "\n")
        n += 1
    print(f"{out}: {n} lines, {agree} where all three readers agree, {n - agree} tagged with the other readings")


if __name__ == "__main__":
    main(sys.argv[1])
