"""Draw ground-truth candidate lines for kraken: lines where VN and Tesseract agree letter for letter.

Usage: python draw_gt.py LINES.jsonl PART_SPANS.json SAMPLE_PAGES.json OUT_DIR [--per-tome 500] [--batches 3] [--seed 20261207]

Body pages only (inside a VN part's span), at least 4 words, not on the error-rate sample pages,
at most 5 lines from a page. Writes OUT_DIR/batch-N.jsonl, each a third from each tome; the
letters agree, so what John checks is æ, punctuation, note marks, and errors both readers share.
"""
import argparse, json, random, re, sys, unicodedata
from collections import defaultdict
from pathlib import Path


def fold(s):
    s = unicodedata.normalize("NFD", s.lower().replace("æ", "ae").replace("œ", "oe"))
    return re.sub(r"[^a-z]", "", s).replace("j", "i").replace("v", "u")


def main():
    ap = argparse.ArgumentParser()
    for x in ("lines", "spans", "sample", "out"): ap.add_argument(x)
    ap.add_argument("--per-tome", type=int, default=500); ap.add_argument("--batches", type=int, default=3)
    ap.add_argument("--seed", type=int, default=20261207)
    ap.add_argument("--ae", action="store_true", help="instead: lines with ae/æ where Tesseract's only differences are slips it is known for (æ read as z, g, c...), so Opus decides; Tesseract never agrees on æ, so the plain draw has none")
    ap.add_argument("--skip", nargs="*", default=[], help="batch files whose lines are not drawn again")
    ap.add_argument("--name", default="batch")
    a = ap.parse_args()
    spans = json.loads(Path(a.spans).read_text()).values()
    skip = set(json.loads(Path(a.sample).read_text())["pages"]) | {f"{t}:200" for t in ("t1", "t2", "t3")}
    taken = {json.loads(l)["id"] for f in a.skip for l in open(f)}
    pool = defaultdict(lambda: defaultdict(list))   # tome -> page -> lines
    for l in open(a.lines):
        r = json.loads(l)
        t, p = r["tome"], r["page"]
        if f"{t}:{p}" in skip or not any(t == s[0] and s[1] < p < s[2] for s in spans):
            continue
        ocr = " ".join(w for w, _ in r["ocr"]); vn = " ".join(w for w, _ in r["vn"])
        if r["id"] in taken or r["n_diff"] or len(r["ocr"]) < 4 or not fold(ocr):
            continue
        if (a.ae and "ae" in vn.lower() and fold(ocr) != fold(vn)) or (not a.ae and fold(ocr) == fold(vn)):
            pool[t][p].append(r)
    rng = random.Random(a.seed)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    batches = [[] for _ in range(a.batches)]
    for t in sorted(pool):
        pages = sorted(pool[t]); rng.shuffle(pages)
        got = []
        for p in pages:   # one page at a time, up to 5 lines each, until the tome's quota is met
            got += rng.sample(pool[t][p], min(5, len(pool[t][p])))
            if len(got) >= a.per_tome:
                break
        got = got[:a.per_tome]
        if len(got) < a.per_tome:
            sys.exit(f"{t}: only {len(got)} candidate lines")
        for i, r in enumerate(got):
            batches[i % a.batches].append(r)
        print(t, sum(map(len, pool[t].values())), "candidates on", len(pool[t]), "pages; drew", len(got))
    for i, b in enumerate(batches, 1):
        (out / f"{a.name}-{i}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in b))
        print(f"{a.name}-{i}: {len(b)} lines on {len({(r['tome'], r['page']) for r in b})} pages")


if __name__ == "__main__":
    main()
