"""Settle kraken-versus-VN disagreements with a cold Opus read of each line.

Usage: python adjudicate_vn.py FLAGS.jsonl READ_DIR OUT_DIR

FLAGS.jsonl: the disagreements sent to Opus, one per line of compare_vn_ocr.py --kraken's
flags.jsonl plus "id" (the line) and "verdict" ("kraken = calamari" or "all differ").
READ_DIR: Opus's chunk-*.jsonl ({"id","text","unsure"}). A disagreement is decided by which
reading Opus's line holds (folded: lowercase, no accents, æ→ae, j→i, v→u, letters only):

- vn-wrong: Opus's line holds the engines' reading, as whole words, and not VN's, where
  kraken and Calamari agree (substitutions, and omissions: words the print has and VN
  lacks), or where Opus and kraken agree and Calamari reads a third way (Calamari's
  œ blind spot). Opus never saw our training labels, so its agreement is independent.
- vn-right: Opus's line holds VN's reading and not the engines'.
- john: anything else, always additions (vn-only: VN's words are put on lines by
  alignment, so a word missing here may stand on the next line), flags whose words Opus
  marked unsure, and lines whose box is over 1.6 times the median line height
  (Tesseract merged two printed lines, and Opus had to guess which was meant).

- split: the engines' span is the line-start or line-end piece of VN's hyphenated word
  ("bilem," for "divisibilem,", "fundata" for "refundata"): VN put the whole word on this
  line, which is no error.

A line ending in a hyphen is read with the next line joined, when Opus read that too.
Flags whose VN text carries markup (**, headings) go to john: their alignment is unsure.
Writes OUT_DIR/vn-wrong.jsonl, vn-right.jsonl, john.jsonl (each flag with "opus" added)
and prints the counts.
"""
import json, re, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "compare"))
import compare_vn_ocr as C  # noqa: E402

SUBST = {"both-words", "vn-nonword", "neither", "ocr-nonword"}


def words(text):
    return [w for w in (C.fold(x) for x in text.split()) if w]


def holds(L, span):
    """span's folded words stand in L as a run of whole words"""
    s = words(span)
    return bool(s) and any(L[i:i + len(s)] == s for i in range(len(L) - len(s) + 1))


def next_id(i):
    t, p, c, n = i.split("-")
    return f"{t}-{p}-{c}-{int(n) + 1:02d}"


def main():
    flags, rdir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    opus = {}
    for f in rdir.glob("chunk-*.jsonl"):
        for l in open(f, encoding="utf-8"):
            if l.strip():
                r = json.loads(l); opus[r["id"]] = r
    out.mkdir(parents=True, exist_ok=True)
    bins = {k: open(out / f"{k}.jsonl", "w", encoding="utf-8") for k in ("vn-wrong", "vn-right", "john", "split")}
    c, missing = Counter(), 0
    F = [json.loads(l) for l in open(flags, encoding="utf-8")]
    hs = sorted(f["lbox"][3] - f["lbox"][1] for f in F)
    tall = 1.6 * hs[len(hs) // 2]
    for f in F:
        r = opus.get(f["id"])
        if r is None:
            missing += 1; continue
        text = r["text"].rstrip()
        nxt = opus.get(next_id(f["id"]))
        if text.endswith("-") and nxt:
            text = text[:-1] + nxt["text"].lstrip()
        L = words(text)
        has_v, has_o = holds(L, f["vn"]), holds(L, f["ocr"])
        unsure = {w for x in r.get("unsure", []) for w in words(x)}
        fv, fo, raw = "".join(words(f["vn"])), "".join(words(f["ocr"])), words(r["text"])
        head = raw[:1] == [fo] and fv.endswith(fo)                       # line starts mid-word
        tail = r["text"].rstrip().endswith("-") and raw[-1:] == [fo] and fv.startswith(fo)
        if fo and fv != fo and (head or tail):
            k = "split"
        elif "**" in f["vn"] or "#" in f["vn"]:
            k = "john"
        elif unsure & set(words(f["vn"]) + words(f["ocr"])) or unsure and not (has_v or has_o):
            k = "john"
        elif f["class"] == "vn-only" or f["lbox"][3] - f["lbox"][1] > tall:
            k = "john"
        elif has_o and not has_v:
            k = "vn-wrong"   # kraken = calamari, or Opus = kraken with Calamari a third way
        elif has_v and not has_o and f["class"] != "ocr-only":
            k = "vn-right"
        else:
            k = "john"
        c[(k, f["class"])] += 1
        bins[k].write(json.dumps(dict(f, opus=r["text"]), ensure_ascii=False) + "\n")
    for k in bins.values():
        k.close()
    tot = Counter()
    for (k, cl), n in sorted(c.items()):
        tot[k] += n; print(f"{n:6}  {k:9} {cl}")
    print(dict(tot), f"(no Opus read yet: {missing})")


if __name__ == "__main__":
    main()
