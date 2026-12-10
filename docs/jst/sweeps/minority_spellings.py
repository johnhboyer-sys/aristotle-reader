"""A spelling VN uses once or twice where it uses a variant of the same word dozens of times.

    python3 -I docs/jst/sweeps/minority_spellings.py [--ratio 20 --max 3]
    python3 -I docs/jst/sweeps/minority_spellings.py --selftest

"tanquam" 1 against "tamquam" 1207 (research note latin-grammar-sources.md, check 1;
Beeson §9 on the period's interchanges). One swap of a known variant pair (ae/e,
oe/e, ci/ti, j/i, n/m before q, a doubled or single consonant, y/i, h) turns
the rare form into the common one; the common form must occur --ratio times as
often and the rare one at most --max times. Each occurrence of the rare form is
flagged; place_flags.py then says whether the print has it (a misprint or the
edition's spelling) or VN changed it.
"""
import argparse, json, re, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from marks_sweep import paragraphs, strip_notes, OUT

SWAPS = [("ae", "e"), ("oe", "e"), ("ci", "ti"), ("j", "i"), ("nq", "mq"), ("y", "i"), ("h", "")]
SWAPS += [(c + c, c) for c in "bcdfglmnprst"]
SWAPS += [(b, a) for a, b in SWAPS]


def low(w):
    return re.sub(r"[^a-zæœ]", "", w.lower()).replace("æ", "ae").replace("œ", "oe")


def variants(w):
    out = set()
    for a, b in SWAPS:
        for m in re.finditer(re.escape(a), w):
            v = w[:m.start()] + b + w[m.end():]
            if v and v != w:
                out.add(v)
    return out


def run(paras, ratio, most):
    seqs = [(ref, re.sub(r"\*+|^#+ ", "", strip_notes(p), flags=re.M).split()) for ref, p in paras]
    freq = Counter(low(w) for _, ws in seqs for w in ws if low(w))
    rare = {}
    for w, n in freq.items():
        if n <= most and len(w) >= 3:
            best = max(variants(w), key=lambda v: freq.get(v, 0), default=None)
            if best and freq.get(best, 0) >= ratio * n:
                rare[w] = best
    hits = []
    for ref, ws in seqs:
        for i, raw in enumerate(ws):
            w = low(raw)
            if w in rare:
                hits.append({"ref": ref, "kind": "minority-spelling", "word": raw, "proposed": rare[w],
                             "freq": [freq[w], freq[rare[w]]], "quote": " ".join(ws[max(0, i - 4):i + 5])})
    return hits, sum(freq.values()), len(rare)


def selftest():
    paras = [("a", "tamquam res")] * 30 + [("b", "tanquam res")]
    hits, _, _ = run(paras, 20, 3)
    assert [h["ref"] for h in hits] == ["b"] and hits[0]["proposed"] == "tamquam", hits
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ratio", type=int, default=20); ap.add_argument("--max", type=int, default=3)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    hits, n, nr = run(list(paragraphs()), a.ratio, a.max)
    if not n:
        raise SystemExit("examined nothing")
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "minority.jsonl", "w") as f:
        for h in hits:
            f.write(json.dumps(h, ensure_ascii=False) + "\n")
    print(f"{n} words examined; {nr} rare spellings with a common variant; {len(hits)} occurrences -> {OUT / 'minority.jsonl'}")


if __name__ == "__main__":
    main()
