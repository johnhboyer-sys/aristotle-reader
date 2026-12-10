"""Put a flag on its printed line and set kraken's reading beside VN's.

    python3 -I docs/jst/sweeps/place_flags.py FLAGS.jsonl... --out OUT.jsonl

A flag carries a "quote" (words copied from VN) and a "word" (the suspect word
or words inside it), as the grammar sweep and the sweeps in this folder write
them. The quote is found in VN's word stream as compare_vn_ocr placed it on the
print (cmp-kraken/lines.jsonl; a word split at a line's end is joined), and each
VN word is paired with the kraken word in the same box. Classes:
  kraken-differs   kraken reads the suspect word otherwise: the print may differ from VN
  kraken-agrees    kraken reads what VN has: the print likely has it (the author's or printer's)
  span-differs     the suspect word agrees but another word in the quote does not
  unread           no kraken word stands in the suspect word's box
  unplaced         the quote is found 0 or 2+ times (count given)
Every flag gets one class; the report counts them.
"""
import argparse, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "compare"))
from compare_vn_ocr import fold

LINES = Path("sources/john-of-st-thomas-vetera-novis/scan/work/cmp-kraken/lines.jsonl")


def stream():
    toks = []   # [fold, vn raw, [line ids], kraken raw or None]
    for l in open(LINES, encoding="utf-8"):
        r = json.loads(l)
        kb = {tuple(b): w for w, b in r["ocr"] if b}
        for w, b in r["vn"]:
            k = kb.get(tuple(b)) if b else None
            if toks and toks[-1][1].endswith("-") and not toks[-1][4]:
                t = toks[-1]          # the second half of a word split at the line's end
                t[0] += fold(w); t[1] = t[1][:-1] + w; t[2].append(r["id"])
                t[3] = None if t[3] is None or k is None else t[3].rstrip("-") + k
                t[4] = True
                continue
            f = fold(w)
            if f:
                toks.append([f, w, [r["id"]], k, False])
    return toks


def place(flag, toks, index):
    q = [f for f in (fold(w) for w in flag["quote"].split()) if f]
    sus = [f for f in (fold(w) for w in flag["word"].split()) if f]
    if not q:
        return {"class": "unplaced", "found": 0}
    hits = [i for i in index.get(q[0], []) if [t[0] for t in toks[i:i + len(q)]] == q]
    if len(hits) != 1:
        return {"class": "unplaced", "found": len(hits)}
    span = toks[hits[0]:hits[0] + len(q)]
    at = next((k for k in range(len(q)) if q[k:k + len(sus)] == sus), None) if sus else None
    diffs = [(t[1], t[3]) for t in span if t[3] is not None and fold(t[3]) != t[0]]
    out = {"lines": sorted({i for t in span for i in t[2]}),
           "vn": " ".join(t[1] for t in span),
           "kraken": " ".join(t[3] if t[3] is not None else "∅" for t in span), "diffs": diffs}
    if at is None:
        out["class"] = "span-differs" if diffs else "kraken-agrees"
        return out
    words = span[at:at + len(sus)]
    out["lines_word"] = sorted({i for t in words for i in t[2]})
    if any(t[3] is None for t in words):
        out["class"] = "unread"
    elif any(fold(t[3]) != t[0] for t in words):
        out["class"] = "kraken-differs"
    else:
        out["class"] = "span-differs" if diffs else "kraken-agrees"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("flags", nargs="+"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    toks = stream()
    index = defaultdict(list)
    for i, t in enumerate(toks):
        index[t[0]].append(i)
    n, tally = 0, Counter()
    with open(a.out, "w", encoding="utf-8") as f:
        for path in a.flags:
            for l in open(path, encoding="utf-8"):
                fl = json.loads(l)
                p = place(fl, toks, index)
                tally[p["class"]] += 1; n += 1
                f.write(json.dumps({**fl, "src": Path(path).name, **p}, ensure_ascii=False) + "\n")
    if not n:
        raise SystemExit("no flags read: examined nothing")
    print(f"{len(toks)} VN words in the stream; {n} flags:", dict(tally), "->", a.out)


if __name__ == "__main__":
    main()
