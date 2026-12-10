"""Sort the words align_check.py scored low (below 0.5) into what is new and what is known.

    python3 -I docs/jst/sweeps/align_triage.py   (reads scan/work/align-out/align/*/t*.jsonl)

Classes, first match wins:
  no letters            digits and marks only (note numbers, stops): not judged here
  ruled line            the line has a ruling by John
  flagged line          the line carries a kraken comparison flag (shown or hidden)
  kraken has the word   kraken's line has VN's word, case and ae/æ aside: mostly the
                        print's small capitals against VN's "Dico" (the alignment is
                        case-sensitive); VN's convention, not an error
  split-word half       first or last word, and kraken's edge word is a part of it:
                        the line builder put the wrong half of a hyphenated word there
  kraken line differs   most of kraken's words are not VN's: a bad box or a misplaced line
  candidate             the rest: kraken reads the print otherwise, on a line no one has
                        flagged -> scan/work/align-out/new-candidates.json
Also counts lines the alignment could not score. Prints every count, so a run that
examined nothing says so.
"""
import collections, glob, json, re, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import split_placed as SP  # noqa: E402

ROOT = HERE.parents[2]
W = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/work"


def core(s):
    s = unicodedata.normalize("NFD", s.lower().replace("æ", "ae").replace("œ", "oe"))
    return re.sub(r"[^a-z]", "", s.encode("ascii", "ignore").decode())


def classify(r, j, w, ruled, flagged):
    c = core(w["w"])
    kws = [core(x) for x in r["kraken"].split()]
    n = len(r["words"])
    if not c:
        return "no letters"
    if r["id"] in ruled:
        return "ruled line"
    if r["id"] in flagged:
        return "flagged line"
    if c in kws:
        return "kraken has the word"
    if kws and ((j == 0 and kws[0] and (c.endswith(kws[0]) or kws[0].endswith(c)))
                or (j == n - 1 and kws[-1] and (c.startswith(kws[-1]) or kws[-1].startswith(c)))):
        return "split-word half"
    vn = {core(v["w"]) for v in r["words"]}
    if sum(1 for x in kws if len(x) > 2 and x not in vn) >= max(2, len(kws) // 2):
        return "kraken line differs"
    return "candidate"


def selftest():
    r = {"id": "x", "kraken": "DICO PRIMO: Substantia", "words": [{"w": "Dico"}, {"w": "primo:"}, {"w": "Substantia"}]}
    assert classify(r, 0, r["words"][0], set(), set()) == "kraken has the word"
    r = {"id": "x", "kraken": "fectiorem redderet speciem,", "words": [{"w": "fectionem"}, {"w": "redderet"}, {"w": "speciem,"}]}
    assert classify(r, 0, r["words"][0], set(), set()) == "candidate"
    r = {"id": "x", "kraken": "nem. Similiter etiam", "words": [{"w": "ionem."}, {"w": "Similiter"}, {"w": "etiam"}]}
    assert classify(r, 0, r["words"][0], set(), set()) == "split-word half"


def main():
    selftest()
    flagged = SP.flagged_lines()
    ruled = set()
    for f in (ROOT / "docs/jst/rulings").glob("*.json"):
        if f.name.startswith(("vn-", "spot-", "probe-")):
            ruled |= set(json.loads(f.read_text()))
    files = glob.glob(str(W / "align-out/align/*/t*.jsonl"))
    if not files:
        raise SystemExit("no align_check output: examined nothing")
    C = collections.Counter(); keep = []; lines = words = 0
    for f in files:
        for l in open(f):
            r = json.loads(l); lines += 1
            if not r["words"]:
                C["line not scored"] += 1; continue
            words += len(r["words"])
            for j, w in enumerate(r["words"]):
                if w["score"] is None or w["score"] >= 0.5:
                    continue
                k = classify(r, j, w, ruled, flagged); C[k] += 1
                if k == "candidate":
                    keep.append({"id": r["id"], "vn": w["w"], "score": w["score"], "x": w["x"], "kraken": r["kraken"]})
    (W / "align-out/new-candidates.json").write_text(json.dumps(keep, ensure_ascii=False, indent=0))
    print(f"{lines} lines, {words} words examined; low words by class:")
    for k, v in C.most_common():
        print(f"  {v:6d} {k}")
    print(len(keep), "candidates on", len({x['id'] for x in keep}), "lines -> align-out/new-candidates.json")


if __name__ == "__main__":
    main()
