"""Footnotes, three readers: VN against Opus's cold reading, kraken as the tie.

    python3 -I docs/jst/sweeps/notes_adjudicate.py

Re-runs notes_compare's alignment with Opus's reading (opus-read/notes*/chunk-*.jsonl)
in place of kraken's on every note line Opus read, then classes each local
difference between VN and Opus by kraken's reading of the same tokens:
  vn-wrong   Opus and kraken agree against VN (two readers of the ink)
  vn-right   impossible here by construction (Opus = VN is no difference); counted
             as the lines where kraken differed and Opus sided with VN
  john       Opus differs from VN and kraken agrees with neither, or Opus is unsure
Writes scan/work/sweeps/notes-adj.jsonl and prints the counts, with how many
note lines Opus read and how many differences fell on lines it did not read.
"""
import difflib, glob, json, re
from collections import Counter
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent))
from notes_compare import vn_notes, norm, PARTS, W, OUT


def readings():
    got = {}
    # sorted: notes/ (12-07, tight boxes) first, so a later column-wide reading replaces it
    for f in sorted(glob.glob(str(W / "opus-read/notes*/chunk-*.jsonl"))):
        for l in open(f):
            r = json.loads(l); got[r["id"]] = r
    return got


def stream(notes, text_of):
    """(norm, raw, line id) per word; a word hyphenated at a line's end is joined
    to the next line's first word, as VN joins it (the id is the first line's)."""
    out, carry = [], None
    for r in notes:
        ws = text_of(r).split()
        if ws and re.fullmatch(r"[\dIl]{1,2}\)", ws[0]):
            ws = ws[1:]
        for k, w in enumerate(ws):
            if carry:
                w, carry = carry[0][:-1] + w, None
            if k == len(ws) - 1 and re.search(r"[A-Za-zæœ]-$", w):
                carry = (w, r["id"]); continue
            if norm(w):
                out.append((norm(w), w, r["id"]))
    return out


def main():
    opus = readings()
    if not opus:
        raise SystemExit("no Opus note readings found")
    rows, tally = [], Counter({"opus lines read": len(opus)})
    for tome in PARTS:
        vt = [(norm(w), w, sid) for sid, n in vn_notes(tome) for w in n.split() if norm(w)]
        notes = [r for r in (json.loads(l) for l in open(W / f"read-ft2/{tome}.jsonl")) if r.get("kind") == "note"]
        best = stream(notes, lambda r: opus[r["id"]]["text"] if r["id"] in opus else r["text"])
        kr = {}
        for r in notes:
            kr[r["id"]] = " ".join(x[0] for x in stream([r], lambda q: q["text"].rstrip("-")))
        sm = difflib.SequenceMatcher(None, [x[0] for x in vt], [x[0] for x in best], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal" or i2 - i1 > 4 or j2 - j1 > 4:
                continue
            ids = sorted({x[2] for x in best[max(0, j1 - 1):max(j2, j1 + 1)]})
            if not all(i in opus for i in ids):
                tally["diff on a line Opus did not read"] += 1; continue
            # each reading with a word of context either side, as kraken would have to show it
            pre, post = best[j1 - 1][0] if j1 else "", best[j2][0] if j2 < len(best) else ""
            o = " ".join(x for x in [pre] + [y[0] for y in best[j1:j2]] + [post] if x)
            v = " ".join(x for x in [pre] + [y[0] for y in vt[i1:i2]] + [post] if x)
            ktext = " ".join(kr[i] for i in ids)
            unsure = any(u for i in ids for u in opus[i].get("unsure", []))
            k_opus = f" {o} " in f" {ktext} "
            k_vn = f" {v} " in f" {ktext} "
            # a word only one side has may sit on a note line read elsewhere (a note runs
            # over a page): only a changed word is decided by machine
            cls = "vn-wrong" if tag == "replace" and k_opus and not k_vn and not unsure else "john"
            tally[cls] += 1
            rows.append({"tome": tome, "class": cls, "tag": tag, "vn": " ".join(x[1] for x in vt[i1:i2]),
                         "opus": " ".join(x[1] for x in best[j1:j2]), "kraken_lines": ktext, "unsure": unsure,
                         "lines": ids, "section": vt[min(i1, len(vt) - 1)][2],
                         "vn_ctx": " ".join(x[1] for x in vt[max(0, i1 - 5):i2 + 5])})
    with open(OUT / "notes-adj.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(dict(tally), "->", OUT / "notes-adj.jsonl")


if __name__ == "__main__":
    main()
