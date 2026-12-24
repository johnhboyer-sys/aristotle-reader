"""Check the second-reading outputs (copy of production/fable/validate.py; cuts/ here are of the repaired text).

  python3 -I production/second/natphil/validate.py <stem-pK> <model>     # one file: out/<stem-pK>-<model>.json
  python3 -I production/second/natphil/validate.py --all                  # every file in out/, plus a coverage count

A file passes when it is {"units": [...]}, every unit has g, lit, loose, sup (lists), every Greek
token of that part is in exactly one unit, no other token appears, and every English number is in
range. Prints OK or each problem; exits non-zero on any failure.
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).parent


def check(stem_p, model):
    stem, k = re.fullmatch(r"(.+)-p(\d+)", stem_p).groups()
    cut = json.loads((HERE / "cuts" / f"{stem}.json").read_text())
    want = cut["parts"][int(k) - 1]; nw = len(cut["words"])
    f = HERE / "out" / f"{stem_p}-{model}.json"
    try:
        units = json.loads(f.read_text())["units"]
    except Exception as e:
        return [f"unreadable: {e}"]
    probs, seen = [], []
    for x in units:
        if not all(isinstance(x.get(L), list) for L in ("g", "lit", "loose", "sup")):
            probs.append(f"unit lacks a g/lit/loose/sup list: {str(x)[:80]}"); continue
        seen += x["g"]
        bad = [w for L in ("lit", "loose", "sup") for w in x[L] if not (isinstance(w, int) and 0 <= w < nw)]
        if bad: probs.append(f"English numbers out of range in {x['g']}: {bad}")
    ws = set(want)
    if set(seen) - ws: probs.append(f"tokens not in this part: {sorted(set(seen) - ws)[:8]}")
    if ws - set(seen): probs.append(f"tokens missing: {sorted(ws - set(seen))[:8]} ({len(ws - set(seen))})")
    if len(seen) != len(set(seen)): probs.append(f"{len(seen) - len(set(seen))} tokens repeated")
    return probs


if __name__ != "__main__": pass
elif sys.argv[1] == "--all":
    fails = 0; files = sorted((HERE / "out").glob("*.json"))
    for f in files:
        stem_p, model = f.stem.rsplit("-", 1)
        p = check(stem_p, model)
        if p: fails += 1; print(f.name, "FAIL:", "; ".join(p))
    want = len(list((HERE / "prompts").glob("*.txt")))
    for m in ("opus", "fable"):
        print(f"{m}: {sum(f.stem.endswith('-' + m) for f in files)} of {want} prompts")
    print("FAILURES:", fails); sys.exit(1 if fails else 0)
else:
    p = check(sys.argv[1], sys.argv[2])
    print("OK" if not p else "FAIL: " + "; ".join(p)); sys.exit(1 if p else 0)
