"""Put each word of a quick-check line under its ink: add "wx" to a queue's entries.

    python3 docs/jst/review/word_x.py QUEUE.json [...]

wx[k] = [left, right] of the line's k-th word, as fractions of the crop's width.
The word's ink comes from kraken's word boxes (cmp-kraken/lines.jsonl), matched to our
words by spelling; words kraken split or joined share its span by length; a word kraken
lacks takes the gap between its neighbours.  The crop box is ink_box's, as quick_check
builds it, so the fractions fall on the same pixels.  A line with no kraken record gets none.
"""
import difflib, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import line_review as LR
import line_sort as LS
from PIL import Image

S = Path("sources/john-of-st-thomas-vetera-novis/scan/work")
SCAN = Path("sources/john-of-st-thomas-vetera-novis/scan")


def spread(words, x0, x1):
    """x0..x1 shared among words by their length (a space's worth between)."""
    n = [len(w) + 1 for w in words]
    tot, at, out = sum(n), x0, []
    for k in n:
        w = (x1 - x0) * k / tot
        out.append([at, at + w * (k - 1) / k if k > 1 else at + w])
        at += w
    return out


def word_x(text, rec):
    toks, ocr = text.split(), rec.get("ocr") or []
    if not toks or not ocr:
        return None
    xs = [None] * len(toks)
    sm = difflib.SequenceMatcher(None, [LS.key(t) for t in toks], [LS.key(w) for w, _ in ocr], autojunk=False)
    for tag, a0, a1, b0, b1 in sm.get_opcodes():
        if tag == "equal" or (tag == "replace" and a1 - a0 == b1 - b0):
            for k in range(a1 - a0):
                b = ocr[b0 + k][1]
                xs[a0 + k] = [b[0], b[2]]
        elif tag == "replace":
            xs[a0:a1] = spread(toks[a0:a1], ocr[b0][1][0], ocr[b1 - 1][1][2])
    k = 0
    while k < len(xs):   # runs kraken lacks: the gap between the neighbours' ink
        if xs[k] is None:
            j = k
            while j < len(xs) and xs[j] is None:
                j += 1
            lo = xs[k - 1][1] + 8 if k else rec["lbox"][0]
            hi = xs[j][0] - 8 if j < len(xs) else rec["lbox"][2]
            if hi - lo < 10 * (j - k):   # no room: squeeze in beside the neighbours
                lo, hi = min(lo, hi), max(lo, hi) + 10 * (j - k)
            xs[k:j] = spread(toks[k:j], lo, hi)
            k = j
        k += 1
    return xs


def main(paths):
    want = set()
    qs = [(Path(p), json.loads(Path(p).read_text(encoding="utf-8"))) for p in paths]
    parts = lambda q: [p for e in q["entries"] for p in [e] + e.get("before", []) + e.get("after", [])]
    for _, q in qs:
        want |= {p["id"] for p in parts(q)}
    pages = {i[:8] for i in want}   # column edges come from every line on the page, as quick_check's
    recs, allr = {}, []
    with open(S / "cmp-kraken/lines.jsonl", encoding="utf-8") as f:
        for l in f:
            if l[8:16] in pages:
                r = json.loads(l)
                allr.append(r)
                if r["id"] in want:
                    recs[r["id"]] = r
    cols = LR.column_edges(allr)
    pdfs = {f"t{p.name.split(']-')[1][0]}": p for p in SCAN.glob("*.pdf") if "]-" in p.name}
    cache = S / "john-q/pages"   # quick_check's own
    for path, q in qs:
        n = 0
        for p in parts(q):
            rec, c = recs.get(p["id"]), p.get("crop")
            if not rec or not c:
                p.pop("wx", None)
                continue
            img = Image.open(LR.page_image(pdfs[rec["tome"]], rec["page"], cache))
            box = LR.ink_box({**rec, "base": p["text"]}, cols, img.width, img.height, 6)
            if [box[2] - box[0], box[3] - box[1]] != c:
                raise SystemExit(f"{p['id']}: crop {c} is not ink_box's {box}; not placed")
            xs = word_x(p["text"], rec)
            if xs is None:
                p.pop("wx", None)
                continue
            w = box[2] - box[0]
            p["wx"] = [[round(max(0, a - box[0]) / w, 4), round(min(w, b - box[0]) / w, 4)] for a, b in xs]
            n += 1
        path.write_text(json.dumps(q, ensure_ascii=False, indent=0), encoding="utf-8")
        print(f"{path}: {n} lines placed of {len(parts(q))}")


if __name__ == "__main__":
    main(sys.argv[1:])
