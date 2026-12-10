"""VN's footnotes against kraken's reading of the print's footnote lines.

    python3 -I docs/jst/sweeps/notes_compare.py

The body comparison (compare_vn_ocr) leaves the notes out. VN moved them inline
(^[...]) and renumbered them; kraken read the print's note lines (kind "note"
in read-ft2). Per tome, both note streams are tokenised keeping digits (the
notes are citations: "Pa XX. 601 b.") and aligned; the print's own note
numbers ("1)") are dropped. Output: scan/work/sweeps/notes-diff.jsonl, one row
per local difference (each side at most 4 tokens), with kraken's line ids.
Larger gaps are counted, not listed: they are notes one side placed elsewhere.
"""
import difflib, json, re, unicodedata
from collections import Counter
from pathlib import Path

VN = Path("sources/john-of-st-thomas-vetera-novis")
W = VN / "scan/work"
OUT = W / "sweeps"
PARTS = {"t1": ["prima-pars-artis-logicae", "secunda-pars-artis-logicae"],
         "t2": ["prima-pars-philosophiae-naturalis", "secunda-pars-philosophiae-naturalis"],
         "t3": ["tertia-pars-philosophiae-naturalis"]}


def norm(w):
    w = unicodedata.normalize("NFD", w.lower().replace("æ", "ae").replace("œ", "oe"))
    w = "".join(c for c in w if not unicodedata.combining(c)).replace("j", "i").replace("v", "u")
    return re.sub(r"[^a-z0-9]", "", w)


def vn_notes(tome):
    out = []
    def walk(xs):
        for s in xs:
            t = (s.get("texts") or {}).get("la") or ""
            i = 0
            while (i := t.find("^[", i)) >= 0:
                depth, k = 0, i + 1
                while k < len(t):
                    depth += {"[": 1, "]": -1}.get(t[k], 0)
                    if depth == 0:
                        break
                    k += 1
                # VN opens each note with its own running number ("418."), not printed
                out.append((s["id"], re.sub(r"^\s*\d+\.\s+", "", t[i + 2:k]))); i = k + 1
            walk(s.get("children") or [])
    for part in PARTS[tome]:
        walk(json.load(open(VN / f"cursus-philosophicus-thomisticus-{part}.la-en.json"))["sections"])
    return out


def main():
    rows, tally = [], Counter()
    for tome in PARTS:
        vt = [(norm(w), w, sid) for sid, n in vn_notes(tome) for w in n.split() if norm(w)]
        recs = [json.loads(l) for l in open(W / f"read-ft2/{tome}.jsonl")]
        notes = [r for r in recs if r.get("kind") == "note"]
        kt = []
        for r in notes:
            ws = r["text"].split()
            if ws and re.fullmatch(r"[\dIl]{1,2}\)", ws[0]):
                ws = ws[1:]
            kt += [(norm(w), w, r["id"]) for w in ws if norm(w)]
        tally[f"{tome} vn tokens"] = len(vt); tally[f"{tome} kraken tokens"] = len(kt)
        if not vt or not kt:
            raise SystemExit(f"{tome}: nothing to compare ({len(vt)} VN, {len(kt)} kraken tokens)")
        sm = difflib.SequenceMatcher(None, [x[0] for x in vt], [x[0] for x in kt], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                tally[f"{tome} equal"] += i2 - i1; continue
            if i2 - i1 > 4 or j2 - j1 > 4:
                tally[f"{tome} large gap"] += 1; continue
            tally[f"{tome} {tag}"] += 1
            rows.append({"tome": tome, "tag": tag, "vn": " ".join(x[1] for x in vt[i1:i2]),
                         "kraken": " ".join(x[1] for x in kt[j1:j2]),
                         "section": vt[min(i1, len(vt) - 1)][2],
                         "lines": sorted({x[2] for x in kt[max(0, j1 - 1):max(j2, j1 + 1)]}),
                         "vn_ctx": " ".join(x[1] for x in vt[max(0, i1 - 4):i2 + 4]),
                         "kr_ctx": " ".join(x[1] for x in kt[max(0, j1 - 4):j2 + 4])})
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "notes-diff.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    for k, v in sorted(tally.items()):
        print(k, v)
    print(len(rows), "local differences ->", OUT / "notes-diff.jsonl")


if __name__ == "__main__":
    main()
