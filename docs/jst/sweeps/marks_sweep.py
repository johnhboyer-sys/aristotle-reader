"""Doubled words and unbalanced marks in VN's Latin: a finder, never a fixer.

    python3 -I docs/jst/sweeps/marks_sweep.py            # report, write scan/work/sweeps/marks.jsonl
    python3 -I docs/jst/sweeps/marks_sweep.py --selftest # planted errors must be found

A word set twice running ("et et") and a bracket or guillemet that never closes
inside its paragraph. The transcribers' notes (^[ ... ]) and Markdown marks are
taken out first. The report states how many paragraphs and words it examined.
"""
import glob, json, re, sys, unicodedata
from pathlib import Path

VN = Path("sources/john-of-st-thomas-vetera-novis")
OUT = VN / "scan/work/sweeps"
PAIRS = [("(", ")"), ("«", "»"), ("[", "]")]


def strip_notes(t):
    out, i = [], 0
    while i < len(t):
        if t.startswith("^[", i):
            depth, k = 0, i + 1
            while k < len(t):
                depth += {"[": 1, "]": -1}.get(t[k], 0)
                if depth == 0:
                    break
                k += 1
            i = k + 1
        else:
            out.append(t[i]); i += 1
    return "".join(out)


def fold(w):
    w = unicodedata.normalize("NFD", w.lower())
    return "".join(c for c in w if c.isalpha())


def paragraphs():
    def walk(xs):
        for s in xs:
            yield s
            yield from walk(s.get("children") or [])
    for f in sorted(glob.glob(str(VN / "*.la-en.json"))):
        for s in walk(json.load(open(f))["sections"]):
            t = (s.get("texts") or {}).get("la") or ""
            for n, p in enumerate(re.split(r"\n\s*\n", t)):
                if p.strip():
                    yield f"{s['id']}.{n}", p.strip()


def check(ref, text):
    t = re.sub(r"\*+|^#+ ", "", strip_notes(text), flags=re.M)
    words = t.split()
    hits = []
    for i in range(1, len(words)):
        a, b = fold(words[i - 1]), fold(words[i])
        # a mark between them ("est, est") is deliberate; only bare repeats count
        if a and a == b and not re.search(r"[,.;:)»]$", words[i - 1]):
            hits.append({"ref": ref, "kind": "doubled", "word": b,
                         "quote": " ".join(words[max(0, i - 5):i + 5])})
    for o, c in PAIRS:
        if t.count(o) != t.count(c):
            k = t.find(o) if t.count(o) > t.count(c) else t.find(c)
            hits.append({"ref": ref, "kind": f"unbalanced {o}{c}", "word": f"{t.count(o)}{o} {t.count(c)}{c}",
                         "quote": t[max(0, k - 50):k + 50]})
    return hits, len(words)


def selftest():
    bad = "Dicendum est et et quod (ut ait S. Thomas, res est « una."
    good = "Dicendum est, est quod (ut ait S. Thomas) res est « una »."
    kinds = sorted(h["kind"] for h in check("x", bad)[0])
    assert kinds == ["doubled", "unbalanced ()", "unbalanced «»"], kinds
    assert check("x", good)[0] == [], check("x", good)[0]
    assert check("x", "verum ^[note (open] est")[0] == []
    print("selftest ok")


def main():
    hits, n_par, n_words = [], 0, 0
    for ref, p in paragraphs():
        h, n = check(ref, p)
        hits += h; n_par += 1; n_words += n
    if not n_par:
        raise SystemExit("no VN paragraphs found: examined nothing")
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "marks.jsonl", "w") as f:
        for h in hits:
            f.write(json.dumps(h, ensure_ascii=False) + "\n")
    from collections import Counter
    print(f"examined {n_par} paragraphs, {n_words} words; {len(hits)} hits:",
          dict(Counter(h["kind"] for h in hits)), "->", OUT / "marks.jsonl")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
