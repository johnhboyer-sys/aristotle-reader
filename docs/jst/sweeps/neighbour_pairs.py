"""A word that its neighbours say should be its one-letter look-alike: a finder.

    python3 -I docs/jst/sweeps/neighbour_pairs.py [--min-ratio 20 --min-context 3]
    python3 -I docs/jst/sweeps/neighbour_pairs.py --selftest

"praecipue indicandum est" where JST writes "iudicandum est" a dozen times:
both are Latin, so no lexicon catches it. For each word w and each word v one
edit away (a letter changed, added, or dropped) that is at least --min-ratio
times commoner in VN, an occurrence of w is flagged when the word before or
after it stands next to v at least --min-context times in VN and never next to
w elsewhere. Words of fewer than 4 letters are skipped (too many neighbours).
The report counts occurrences examined and flagged.
"""
import argparse, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from marks_sweep import paragraphs, strip_notes, fold, OUT

ALPHA = "abcdefghijklmnopqrstuvwxyz"


def edits1(w):
    s = [(w[:i], w[i:]) for i in range(len(w) + 1)]
    return ({a + b[1:] for a, b in s if b} | {a + c + b[1:] for a, b in s if b for c in ALPHA}
            | {a + c + b for a, b in s for c in ALPHA}) - {w}


def run(paras, min_ratio, min_context):
    seqs = []
    for ref, p in paras:
        ws = [(fold(w), w) for w in re.sub(r"\*+|^#+ ", "", strip_notes(p), flags=re.M).split()]
        seqs.append((ref, [x for x in ws if x[0]]))
    freq = Counter(f for _, s in seqs for f, _ in s)
    left, right = Counter(), Counter()       # (prev, w), (w, next)
    for _, s in seqs:
        for i in range(len(s) - 1):
            left[(s[i][0], s[i + 1][0])] += 1
    right = left
    nb = {}
    for w, n in freq.items():
        if len(w) >= 4:
            vs = [v for v in edits1(w) if freq.get(v, 0) >= max(min_ratio * n, min_context)]
            if vs:
                nb[w] = vs
    hits, examined = [], 0
    for ref, s in seqs:
        for i, (w, raw) in enumerate(s):
            if w not in nb:
                continue
            examined += 1
            prev = s[i - 1][0] if i else None
            nxt = s[i + 1][0] if i + 1 < len(s) else None
            for v in nb[w]:
                ev = []
                if prev and left[(prev, v)] >= min_context and left[(prev, w)] <= 1:
                    ev.append(f"{prev} {v} ×{left[(prev, v)]}")
                if nxt and right[(v, nxt)] >= min_context and right[(w, nxt)] <= 1:
                    ev.append(f"{v} {nxt} ×{right[(v, nxt)]}")
                if ev:
                    hits.append({"ref": ref, "kind": "neighbour", "word": raw, "proposed": v,
                                 "evidence": ev, "freq": [freq[w], freq[v]],
                                 "quote": " ".join(r for _, r in s[max(0, i - 4):i + 5])})
                    break
    return hits, examined, len(nb)


def selftest():
    good = [("x", "praecipue iudicandum est de re")] * 30 + [("y", "ita indicandum est hoc")]
    paras = good + [("z", "praecipue indicandum est de termino")]
    hits, n, _ = run(paras, 10, 3)
    assert [h["ref"] for h in hits] == ["z"], hits
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-ratio", type=int, default=20); ap.add_argument("--min-context", type=int, default=3)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    hits, examined, nw = run(list(paragraphs()), a.min_ratio, a.min_context)
    if not examined:
        raise SystemExit("examined nothing")
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "neighbour.jsonl", "w") as f:
        for h in hits:
            f.write(json.dumps(h, ensure_ascii=False) + "\n")
    print(f"{nw} word types have a much commoner look-alike; {examined} occurrences examined; "
          f"{len(hits)} flagged -> {OUT / 'neighbour.jsonl'}")


if __name__ == "__main__":
    main()
