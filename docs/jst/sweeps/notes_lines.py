"""Footnotes for the ink check: VN's note words placed on the print's note lines.

    python3 -I docs/jst/sweeps/notes_lines.py

VN moved the notes inline (^[...]) and renumbered them; kraken read the print's note
lines (kind "note" in read-ft2). Per tome, VN's note stream (notes_compare.vn_notes,
VN's running number dropped) is aligned with kraken's note lines by the comparison's
own placement (compare_vn_ocr.opcodes and place_vn: unique 4-grams, then difflib, words
keyed by notes_compare.norm, which keeps digits; a word
split at a line's end is split in VN too). The print's note number opening a line
("1)") is not VN's text: it is given to the line from kraken's reading, not under test.
Writes scan/work/notes-ink/lines.jsonl (as cmp-kraken's, plus vn_pos: each VN word's
[section, note, word] place, None for the print's note number and a split word's halves) and align-lines.jsonl
({id, lbox, text, vn}, the input of align_check.py; boxes run the column's width and PAD_X
past it),
lines with VN words only.
"""
import collections, json, re, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "docs/jst/compare"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare_vn_ocr as C  # noqa: E402
from notes_compare import vn_notes, norm  # noqa: E402

VN = ROOT / "sources/john-of-st-thomas-vetera-novis"
W = VN / "scan/work"
OUT = W / "notes-ink"
PAD_X = 10   # px each side, as the bad-box re-read (run 3)
class Word(str):
    """A VN note word that knows where it stands: [section id, note's place among the
    section's notes, word's place in the note's text split on spaces] (the ledger's edit).
    place_vn's halves of a split word are new strings and lose it."""
    pos = None


NUM = re.compile(r"[\dIl]{1,2}\)|[es]\)")   # kraken reads a note's "6)" as "e)", "5)" as "s)"


def main():
    import os
    os.chdir(ROOT)   # notes_compare's paths are relative to the repo
    OUT.mkdir(exist_ok=True)
    lines_out, tally = {}, collections.Counter()
    # each column's edges on its page, from its body lines (line_review.column_edges). Reiser
    # sets the notes across the page, under a rule the page's width; Tesseract split them at
    # the gutter like the body, so its left half stops there (kraken read "(Pa XVII." where the
    # line goes on "59 a et b).", t1 p. 499). A left-half note line's box runs from the left
    # column's edge to the right column's, joined with a right half at its height if Tesseract
    # read one; a right half alone keeps its column's width.
    xs = collections.defaultdict(list)
    for r in map(json.loads, open(W / "cmp-kraken/lines.jsonl", encoding="utf-8")):
        xs[(r["tome"], r["page"], r["col"])].append(r["lbox"])
    edges = {k: (statistics.median(b[0] for b in v), statistics.median(b[2] for b in v)) for k, v in xs.items() if len(v) >= 5}
    for tome in ("t1", "t2", "t3"):
        vn, n_in = [], collections.Counter()
        for sid, text in vn_notes(tome):
            ni = n_in[sid]; n_in[sid] += 1
            for wi, raw in enumerate(text.split()):
                f = norm(raw)                       # letters and digits: the notes are citations
                raw = Word(raw); raw.pos = [sid, ni, wi]
                if f:
                    vn.append((f, raw, None, sid, []))
                elif vn:
                    vn[-1][4].append(raw)          # lone marks: after the word before
        notes = [r for r in map(json.loads, open(W / f"read-ft2/{tome}.jsonl")) if r.get("kind") == "note"]
        by_page = collections.defaultdict(list)
        for r in notes:
            by_page[r["id"].rsplit("-", 2)[0]].append(r)
        notes = []
        for pid, rs in by_page.items():
            L = [dict(r, span="page") for r in rs if r["id"].split("-")[2] == "L"]
            for r in (r for r in rs if r["id"].split("-")[2] == "R"):
                b, h = r["lbox"], r["lbox"][3] - r["lbox"][1]
                mate = next((l for l in L if min(l["lbox"][3], b[3]) - max(l["lbox"][1], b[1]) > 0.5 * h), None)
                if mate:
                    mate["text"] += " " + r["text"]; mate["joined"] = r["id"]
                    mate["lbox"] = [min(mate["lbox"][0], b[0]), min(mate["lbox"][1], b[1]), max(mate["lbox"][2], b[2]), max(mate["lbox"][3], b[3])]
                    tally["right halves joined to their left half"] += 1
                else:
                    L.append(dict(r, span="col"))
            notes += L
        toks = []
        for r in notes:
            t, p, col, n = r["id"].split("-")
            ws = r["text"].split()
            lines_out[r["id"]] = {"id": r["id"], "tome": t, "page": int(p[1:]), "col": col, "line": int(n[1:]),
                                  "lbox": r["lbox"], "span": r["span"], "joined": r.get("joined"), "ocr": [[w, None] for w in ws], "vn": [],
                                  "num": ws[0] if ws and NUM.fullmatch(ws[0]) else None}
            body = ws[1:] if lines_out[r["id"]]["num"] else ws
            for wi, raw in enumerate(body):
                toks.append({"raw": raw, "lk": r["id"], "wbox": None, "eol": wi == len(body) - 1})
        ocr, i = [], 0
        while i < len(toks):   # join words hyphenated at line ends, as compare_vn_ocr.ocr_tokens
            t = toks[i]
            if t["eol"] and t["raw"][-1:] in "-¬" and t["raw"][-2:-1].isalpha() and i + 1 < len(toks):
                nxt = toks[i + 1]
                t = dict(t, raw=t["raw"][:-1] + nxt["raw"], joined=True, first=t["raw"],
                         second={"lk": nxt["lk"], "wbox": None})
                i += 1
            f = norm(t["raw"])
            if f:
                t["f"] = f
                ocr.append(t)
            i += 1
        C.place_vn(vn, ocr, C.opcodes([x[0] for x in vn], [t["f"] for t in ocr]), lines_out)
        tally[f"{tome} note lines"] = len(notes)
        tally[f"{tome} VN note words"] = len(vn)
    with open(OUT / "lines.jsonl", "w", encoding="utf-8") as fl, open(OUT / "align-lines.jsonl", "w", encoding="utf-8") as fa:
        for lk, l in lines_out.items():
            if not l["vn"]:
                tally["note lines with no VN words"] += 1
                continue
            l["vn_pos"] = [getattr(w, "pos", None) for w, _ in l["vn"]]
            if l["num"]:
                l["vn"].insert(0, [l["num"], None]); l["vn_pos"].insert(0, None)
            tally["note lines with VN words"] += 1
            fl.write(json.dumps(l, ensure_ascii=False) + "\n")
            b = l["lbox"]
            e = edges.get((l["tome"], l["page"], l["col"]))
            if l["span"] == "page":
                eL, eR = edges.get((l["tome"], l["page"], "L")), edges.get((l["tome"], l["page"], "R"))
                e = (eL[0], eR[1]) if eL and eR else None
            x0, x1 = (min(b[0], int(e[0])), max(b[2], int(e[1]))) if e else (b[0], b[2])
            tally[f"note boxes widened to the {l['span']}" if e else "note boxes as Tesseract drew them (no edges)"] += 1
            fa.write(json.dumps({"id": lk, "lbox": [max(0, x0 - PAD_X), b[1], x1 + PAD_X, b[3]], "text": " ".join(w for w, _ in l["ocr"]),
                                 "vn": [w for w, _ in l["vn"]]}, ensure_ascii=False) + "\n")
    for k, v in sorted(tally.items()):
        print(k, v)


if __name__ == "__main__":
    main()
