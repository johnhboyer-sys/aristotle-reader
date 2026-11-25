"""Merge two aligners' outputs under the production rule (John, 2026-11-23): a Greek unit's
Literal English is the words both Opus and Codex give it; Loose and Supplied come from Opus;
units are Opus's.

  python3 -I production/merge.py <cut.json> <out.json> --opus <part files...> --codex <part files...>

Checks every Greek token is in exactly one unit per model (parts concatenated) and every
English number is in range; exits non-zero otherwise.
"""
import json, sys, argparse

ap = argparse.ArgumentParser()
ap.add_argument("cut"); ap.add_argument("out")
ap.add_argument("--opus", nargs="+", required=True); ap.add_argument("--codex", nargs="+", required=True)
a = ap.parse_args()
d = json.load(open(a.cut)); ids = [g for g, _ in d["greek"]]; idset = set(ids); nw = len(d["words"])


def load(files, who):
    units, seen = [], []
    for f in files:
        for x in json.load(open(f))["units"]:
            g = [k for k in x["g"]]
            bad = [k for k in g if k not in idset]
            assert not bad, f"{who} {f}: unknown tokens {bad}"
            for L in ("lit", "loose", "sup"):
                assert all(0 <= w < nw for w in x.get(L, [])), f"{who} {f}: English number out of range in {g}"
            units.append({"g": g, "lit": set(x["lit"]), "loose": set(x["loose"]), "sup": set(x.get("sup", []))})
            seen += g
    missing = idset - set(seen); dup = len(seen) - len(set(seen))
    assert not missing and not dup, f"{who}: {len(missing)} tokens missing, {dup} repeated"
    return units


opus, codex = load(a.opus, "opus"), load(a.codex, "codex")
clit = {}
for x in codex:
    for k in x["g"]: clit[k] = x["lit"]
merged, dropped = [], 0
for x in opus:
    both = x["lit"] & set().union(*(clit[k] for k in x["g"]))
    dropped += len(x["lit"] - both)
    sup = x["sup"] - both; loose = x["loose"] - both - sup
    merged.append({"g": sorted(x["g"], key=ids.index), "lit": sorted(both), "loose": sorted(loose), "sup": sorted(sup)})
merged.sort(key=lambda u: ids.index(u["g"][0]))
json.dump({"rule": "lit = Opus ∩ Codex; loose, sup, units from Opus", "units": merged,
           "dropped_literal_words": dropped}, open(a.out, "w"), ensure_ascii=False, indent=0)
print(f"{a.out}: {len(merged)} units; {dropped} Opus Literal words dropped for want of Codex agreement")
