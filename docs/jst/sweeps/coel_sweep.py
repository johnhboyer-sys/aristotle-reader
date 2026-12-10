"""VN's cael- where the print has cœl- (cœlum, cœli, cœlo, cœlestis): the ink check's
verdicts on it, settled with Opus's cold reading.

    python3 -I docs/jst/sweeps/coel_sweep.py

Reiser prints both cœlum and cælum; VN writes caelum for both. John ruled caelum for the
print's cœlum a VN error (cards, and the spot-checked three-reader rows), as he ruled VN's
e for the print's œ (12-08). A word here is a VN error when three things agree:
  the ink check scored VN's word (æ for VN's ae) below 0.5 on the line,
  kraken's line has the word with œ for VN's ae,
  Opus, reading the line image cold, has the word with œ and not marked unsure.
Lines John has ruled, and lines with any machine verdict already, are left out (their
rows exist or John decides them). Writes docs/jst/rulings/machine-vn-wrong-6.jsonl and
prints every count, so a run that examined nothing says so.
"""
import collections, glob, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
W = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/work"
R = ROOT / "docs/jst/rulings"
STOPS = ".,;:?!»«()[]⁰¹²³⁴⁵⁶⁷⁸⁹†"
BASIS = "machine: ink check, kraken and Opus read cœl- where VN has cael- (John's rule: caelum for the print's cœlum is a VN error)"


def bare(w):
    return w.strip(STOPS).lower()


def oe_form(w):
    """VN's word with its first ae/æ as œ, or None if it has none."""
    for a in ("æ", "ae"):
        if a in w:
            return w.replace(a, "œ", 1)
    return None


def selftest():
    assert oe_form("caelum") == "cœlum" and oe_form("cælo") == "cœlo" and oe_form("motu") is None


def main():
    selftest()
    reads = {}
    for f in sorted(glob.glob(str(W / "opus-read/*/*.jsonl"))) + sorted(glob.glob(str(W / "opus-read/*/*/*.jsonl"))):
        for l in open(f):
            try:
                r = json.loads(l)
                reads[r["id"]] = r      # later folders win; each line was read once or more, all cold
            except (ValueError, KeyError):
                pass
    skip = set()
    for f in R.glob("*.json"):
        skip |= set(json.loads(f.read_text()))
    for f in R.glob("machine-*.jsonl"):
        if f.name != "machine-vn-wrong-6.jsonl":
            skip |= {json.loads(l)["id"] for l in open(f)}
    first = {}     # each line's first VN word, to join a line-end half (caele-) with the rest
    for l in open(W / "cmp-kraken/lines.jsonl"):
        x = json.loads(l)
        if x["vn"]:
            first[x["id"]] = x["vn"][0][0]
    C, rows = collections.Counter(), []
    for f in sorted(glob.glob(str(W / "align-out/align/*/t*.jsonl"))):
        for l in open(f):
            if "œ" not in l:
                continue
            r = json.loads(l)
            kw = {bare(w) for w in r["kraken"].split()}
            for w in r.get("words") or []:
                v = bare(w["w"]); o = oe_form(v)
                if not o or w["score"] >= 0.5 or o not in kw or not o.startswith("cœl"):
                    continue
                C["found"] += 1
                if r["id"] in skip:
                    C["line ruled or already has a machine verdict"] += 1; continue
                op = reads.get(r["id"])
                if not op:
                    C["no Opus reading"] += 1; continue
                ow = {bare(x) for x in op["text"].split()}
                if o in ow and o not in {bare(x) for x in op.get("unsure", [])}:
                    C["VN wrong: kraken, ink and Opus agree"] += 1
                    vn = w["w"].strip(STOPS).replace("æ", "ae")
                    if vn.endswith("-"):
                        t, p, c, n = r["id"].split("-")
                        nxt = first.get(f"{t}-{p}-{c}-{int(n) + 1:02d}")
                        if not nxt:
                            C["line-end half with no next line: left alone"] += 1; continue
                        vn = vn[:-1] + nxt.strip(STOPS)
                        C["  of them a line-end half, joined to the next line"] += 1
                    pr = oe_form(vn)
                    rows.append({"id": r["id"], "class": "coel", "vn": vn, "print": pr, "opus_line": op["text"],
                                 "basis": BASIS, "verdict": "machine: ink check score below 0.5; kraken and Opus read œ"})
                else:
                    C["Opus has no cœl- word here: left alone"] += 1
    if not C["found"]:
        raise SystemExit("no cœl- words found: examined nothing")
    (R / "machine-vn-wrong-6.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows))
    for k, v in C.most_common():
        print(f"  {v:5d} {k}")
    print(len(rows), "verdicts -> docs/jst/rulings/machine-vn-wrong-6.jsonl")


if __name__ == "__main__":
    main()
