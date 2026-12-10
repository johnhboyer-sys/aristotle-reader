"""Sort Opus's column-wide readings of the lines no reader had seen whole (inkbox_crops.py)
against VN.

    python3 -I docs/jst/sweeps/inkbox_sort.py

same:       Opus's line is VN's line (VN's conventions aside: ae for æ, oe for œ, stars,
            note marks).
placement:  Opus's letters run unbroken in VN's text across this line and its neighbours
            (the comparison put VN's edge words on the next or last line, or split a
            hyphenated word at Tesseract's short cut): VN has the print's text.
card:       anything else, for John (sweeps/inkbox-cards.json).
"""
import collections, glob, json, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
W = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/work"


def conv(s):
    s = unicodedata.normalize("NFC", s).replace("æ", "ae").replace("Æ", "Ae").replace("œ", "oe").replace("Œ", "Oe")
    return " ".join(re.sub(r"[*†¹²³⁴⁵⁶⁷⁸⁹⁰]", "", s).split())


def run(s):   # letters and digits in a row: spaces, hyphens, and marks gone
    return re.sub(r"[^a-z0-9]", "", conv(s).lower())


def main():
    op = {}
    for f in glob.glob(str(W / "opus-read/inkbox/chunk-*.jsonl")):
        for l in open(f, encoding="utf-8"):
            r = json.loads(l); op[r["id"]] = r
    by = {}
    for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8"):
        r = json.loads(l); by[r["id"]] = r
    vn = lambda i: " ".join(w for w, _ in by[i]["vn"]) if i in by else ""
    def nb(i, d):
        t, p, c, n = i.rsplit("-", 3)
        return f"{t}-{p}-{c}-{int(n) + d:02d}"
    tally, cards = collections.Counter(), []
    for i, r in sorted(op.items()):
        o = r["text"]
        if conv(o) == conv(vn(i)):
            tally["same"] += 1; continue
        around = " ".join(vn(nb(i, d)) for d in (-2, -1, 0, 1, 2))
        if run(o) and run(o) in run(around):
            tally["placement"] += 1; continue
        tally["card"] += 1; cards.append(i)
    if not op:
        raise SystemExit("no Opus readings: examined nothing")
    (W / "sweeps/inkbox-cards.json").write_text(json.dumps(cards))
    print(dict(tally), "->", W / "sweeps/inkbox-cards.json")


if __name__ == "__main__":
    main()
