"""Merge each production cut from whatever aligners have finished (2026-11-25).

  python3 -I production/merge3.py ['<cut glob>']     # default 'en-*'; writes production/merged3/<cut>.json

Literal = the English words at least two aligners give a unit: with Opus, Codex and Grok that is
2 of 3 (I.5: 92/3/5 against Opus ∩ Codex 90/2/9); with only two of them it is their
intersection (I.5: Opus ∩ Codex 90/2/9, Opus ∩ Grok 89/3/9). Loose, Supplied and units come from
Opus, as in merge.py. A cut is merged only when every part has Opus and at least one other
aligner; the output records which aligners each part had. Rerun as more outputs arrive.
"""
import glob, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "merged3"; OUT.mkdir(exist_ok=True)
MODELS = {"opus": "claude-opus-5-5", "codex": "codex", "grok": "grok"}


def load(f, ids, nw):
    units = json.loads(f.read_text())["units"]
    seen = [k for u in units for k in u["g"]]
    assert set(seen) == ids and len(seen) == len(ids), f"{f.name}: tokens missing or repeated"
    for u in units:
        assert all(0 <= w < nw for L in ("lit", "loose", "sup") for w in u.get(L, [])), f"{f.name}: English number out of range"
    return units


summary = []
for cut in sorted(glob.glob(str(HERE / "cuts" / f"{sys.argv[1] if len(sys.argv) > 1 else 'en-*'}.json"))):
    name = Path(cut).stem
    d = json.loads(Path(cut).read_text()); order = [g for g, _ in d["greek"]]; nw = len(d["words"])
    parts, had, ok = [], [], True
    for k, part in enumerate(d["parts"], 1):
        ids = set(part) if isinstance(part[0], str) else {g for g, _ in part}
        got = {m: HERE / "out" / f"{name}-p{k}-{suf}.json" for m, suf in MODELS.items()}
        got = {m: f for m, f in got.items() if f.exists()}
        if "opus" not in got or len(got) < 2: ok = False; break
        runs = {m: load(f, ids, nw) for m, f in got.items()}
        lit = {m: {k2: set(u["lit"]) for u in us for k2 in u["g"]} for m, us in runs.items() if m != "opus"}
        need = 2
        for u in runs["opus"]:
            others = [set().union(*(lit[m].get(k2, set()) for k2 in u["g"])) for m in lit]
            votes = [set(u["lit"])] + others
            L = {w for w in set().union(*votes) if sum(w in v for v in votes) >= need}
            sup = set(u.get("sup", [])) - L; loose = set(u["loose"]) - L - sup
            parts.append({"g": u["g"], "lit": sorted(L), "loose": sorted(loose), "sup": sorted(sup)})
        had.append(sorted(got))
    if not ok:
        continue
    parts.sort(key=lambda u: order.index(u["g"][0]))
    json.dump({"rule": "lit = words at least two of the available aligners give; loose, sup, units from Opus",
               "aligners_by_part": had, "units": parts}, open(OUT / f"{name}.json", "w"), ensure_ascii=False, indent=0)
    summary.append((name, had))

three = sum(all(len(h) == 3 for h in had) for _, had in summary)
print(f"{len(summary)} cuts merged ({three} with all three aligners on every part) into {OUT.name}/")
