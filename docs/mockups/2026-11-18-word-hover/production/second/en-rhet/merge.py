"""Merge the Opus and Fable readings as production/merge.py does, and say how they compare.

  python3 -I merge.py            # every chapter both models have finished; writes merged/<stem>.json, stats.json

Literal is what both give a unit; Loose, Supplied and the units come from Opus. Opus is out/ here for the chapters in
changed.json, and the older output (ethics/out, fable/out) for the rest. Per translation:
  dropped      Opus Literal words Fable does not give the unit, and their share of Opus's Literal words
  no English   Greek words whose unit has no English of any kind, in the merge (and in each reading alone)
  agreement    share of Opus's units where Fable gives the same Literal words (units with a Literal word in either),
               share where all three lists are the same, and share of Greek words joined into the same unit
"""
import collections, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; PROD = HERE.parents[1]
CH = json.loads((HERE / "changed.json").read_text())["changed"]
NAMES = {("EN", "ross"): "Ross", ("EN", "english"): "Rackham", ("EN", "peters"): "Peters", ("Rh", "ross"): "Roberts", ("Rh", "english"): "Freese"}


def opus_file(stem, k):
    d = HERE if stem in CH else PROD / ("ethics" if re.match(r"EN\d", stem) else "fable")
    return d / "out" / f"{stem}-p{k}-opus.json"


def load(files, cut):
    ids = {g for g, _ in cut["greek"]}; nw = len(cut["words"]); out, seen = [], []
    for f in files:
        for x in json.loads(f.read_text())["units"]:
            assert set(x["g"]) <= ids and all(0 <= w < nw for L in ("lit", "loose", "sup") for w in x[L]), f
            lit = set(x["lit"]); sup = set(x["sup"]) - lit
            out.append({"g": x["g"], "lit": lit, "loose": set(x["loose"]) - lit - sup, "sup": sup}); seen += x["g"]
    assert len(seen) == len(set(seen)) and set(seen) == ids, f"{files[0].name}: tokens missing or repeated"
    return [u for u in out if u["g"]]


def merge(opus, fable, order):
    at = {k: u for u in fable for k in u["g"]}; merged, dropped = [], 0
    for x in opus:
        both = x["lit"] & set().union(*(at[k]["lit"] for k in x["g"])); dropped += len(x["lit"] - both)
        sup = x["sup"] - both
        merged.append({"g": sorted(x["g"], key=order.get), "lit": sorted(both), "loose": sorted(x["loose"] - both - sup), "sup": sorted(sup)})
    return sorted(merged, key=lambda u: order[u["g"][0]]), dropped


def empty(units): return sum(len(u["g"]) for u in units if not (u["lit"] or u["loose"] or u["sup"]))


def main():
    (HERE / "merged").mkdir(exist_ok=True); S = collections.defaultdict(collections.Counter); left = collections.Counter()
    for f in sorted((HERE / "cuts").glob("*.json")):
        stem = f.stem; cut = json.loads(f.read_text()); n = range(1, len(cut["parts"]) + 1); t = NAMES[stem[:2], stem.rsplit("-", 1)[1]]
        of, ff = [opus_file(stem, k) for k in n], [HERE / "out" / f"{stem}-p{k}-fable.json" for k in n]
        if not all(x.exists() for x in of + ff): left[t] += 1; continue
        order = {g: i for i, (g, _) in enumerate(cut["greek"])}; O, F = load(of, cut), load(ff, cut)
        M, dropped = merge(O, F, order)
        (HERE / "merged" / f"{stem}.json").write_text(json.dumps({"rule": "lit = Opus ∩ Fable; loose, sup, units from Opus", "units": M, "dropped_literal_words": dropped}, ensure_ascii=False, indent=0))
        at = {k: u for u in F for k in u["g"]}; s = S[t]; s["chapters"] += 1; s["greek"] += len(order); s["units"] += len(O)
        s["opus_lit"] += sum(len(u["lit"]) for u in O); s["dropped"] += dropped; s["fable_lit"] += sum(len(u["lit"]) for u in F)
        s["empty_merged"] += empty(M); s["empty_opus"] += empty(O); s["empty_fable"] += empty(F)
        s["lost_all"] += sum(len(m["g"]) for m, o in zip(M, sorted(O, key=lambda u: min(order[g] for g in u["g"]))) if o["lit"] and not m["lit"])
        for u in O:
            v = [at[k] for k in u["g"]]; p = {L: set().union(*(x[L] for x in v)) for L in ("lit", "loose", "sup")}
            if u["lit"] or p["lit"]: s["lit_units"] += 1; s["lit_same"] += u["lit"] == p["lit"]
            s["all_same"] += all(u[L] == p[L] - (p["lit"] if L != "lit" else set()) - (p["sup"] if L == "loose" else set()) for L in p)
            s["unit_same"] += len(u["g"]) if set(v[0]["g"]) == set(u["g"]) else 0
    (HERE / "stats.json").write_text(json.dumps(S, indent=1))
    pc = lambda a, b: f"{a:,} ({100 * a / b:.1f}%)" if b else "–"
    for t in NAMES.values():
        s = S.get(t)
        if not s: print(f"{t}: nothing merged"); continue
        print(f"{t}: {s['chapters']} chapters merged, {left[t]} not ready; {s['greek']:,} Greek words\n"
              f"  Literal words dropped {pc(s['dropped'], s['opus_lit'])}; Greek words left with no Literal by it {s['lost_all']:,}\n"
              f"  Greek words with no English: merged {pc(s['empty_merged'], s['greek'])}, Opus {pc(s['empty_opus'], s['greek'])}, Fable {pc(s['empty_fable'], s['greek'])}\n"
              f"  same Literal {pc(s['lit_same'], s['lit_units'])} of units; all three lists {pc(s['all_same'], s['units'])}; same unit {pc(s['unit_same'], s['greek'])} of Greek words")


if __name__ == "__main__": main()
