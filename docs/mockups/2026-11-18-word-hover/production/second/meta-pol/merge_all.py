"""Merge the Opus and Fable readings of every finished chapter with production/merge.py, and count what came of it.

  python3 -I merge_all.py            # writes merged/<chapter>.json and stats.json, prints one line a translation

Opus: the new reading in out/ for a chapter in changed.json, else the 2026-12 one in ../../fable/out/.
merge.py calls its second reader "codex"; here that is Fable, and the files' "rule" says so.
"""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; PROD = HERE.parents[1]; OLD = PROD / "fable" / "out"
changed = json.loads((HERE / "changed.json").read_text()); M = HERE / "merged"; M.mkdir(exist_ok=True)
NAME = {"Meta-english": "Metaphysics, Ross", "Pol-english": "Politics, Jowett", "Pol-ross": "Politics, Ellis"}
L = ("lit", "loose", "sup")


def files(stem, n):
    o = HERE / "out" if stem in changed else OLD
    return [o / f"{stem}-p{k}-opus.json" for k in range(1, n + 1)], [HERE / "out" / f"{stem}-p{k}-fable.json" for k in range(1, n + 1)]


def by_token(fs):
    return {g: {l: frozenset(u[l]) for l in L} | {"unit": frozenset(u["g"])} for f in fs for u in json.loads(f.read_text())["units"] for g in u["g"]}


tot, left = {}, []
for c in sorted((HERE / "cuts").glob("*.json")):
    stem = c.stem; cut = json.loads(c.read_text()); of, ff = files(stem, len(cut["parts"]))
    lack = [f.name for f in of + ff if not f.exists()]
    if lack: left.append(stem); continue
    out = M / f"{stem}.json"
    subprocess.run([sys.executable, "-I", str(PROD / "merge.py"), str(c), str(out), "--opus", *map(str, of), "--codex", *map(str, ff)], check=True, capture_output=True)
    m = json.loads(out.read_text()); m["rule"] = "lit = Opus ∩ Fable; loose, sup, units from Opus"
    out.write_text(json.dumps(m, ensure_ascii=False, indent=0))
    t = tot.setdefault(stem.split("-")[0] + "-" + stem.rsplit("-", 1)[1], dict.fromkeys(
        ("chapters", "tokens", "units", "opus_lit", "fable_lit", "dropped", "none_merged", "none_opus", "none_fable", "units_same_lit", "tokens_same_lit",
         "tokens_same_all", "tokens_same_unit", "lit_pairs_both", "lit_pairs_either", "english_words", "english_linked"), 0))
    o, f = by_token(of), by_token(ff); mt = {g: u for u in m["units"] for g in u["g"]}
    ou = [u for x in of for u in json.loads(x.read_text())["units"]]
    t["chapters"] += 1; t["tokens"] += len(o); t["units"] += len(ou); t["dropped"] += m["dropped_literal_words"]
    t["opus_lit"] += sum(len(set(u["lit"])) for u in ou); t["fable_lit"] += sum(len(set(u["lit"])) for x in ff for u in json.loads(x.read_text())["units"])
    t["none_merged"] += sum(not any(u[l] for l in L) for u in mt.values()); t["none_opus"] += sum(not any(u[l] for l in L) for u in o.values()); t["none_fable"] += sum(not any(u[l] for l in L) for u in f.values())
    t["units_same_lit"] += sum(set(u["lit"]) == set().union(*(f[g]["lit"] for g in u["g"])) for u in ou)
    t["tokens_same_lit"] += sum(o[g]["lit"] == f[g]["lit"] for g in o); t["tokens_same_unit"] += sum(o[g]["unit"] == f[g]["unit"] for g in o)
    t["tokens_same_all"] += sum(all(o[g][l] == f[g][l] for l in L) for g in o)
    t["lit_pairs_both"] += sum(len(o[g]["lit"] & f[g]["lit"]) for g in o); t["lit_pairs_either"] += sum(len(o[g]["lit"] | f[g]["lit"]) for g in o)
    t["english_words"] += len(cut["words"]); t["english_linked"] += len({w for u in m["units"] for l in L for w in u[l]})
(HERE / "stats.json").write_text(json.dumps({"translations": {NAME[k]: v for k, v in tot.items()}, "chapters not merged": left}, ensure_ascii=False, indent=1) + "\n")
p = lambda a, b: f"{100 * a / b:.1f}%"
for k, t in tot.items():
    print(f"{NAME[k]}: {t['chapters']} chapters, {t['tokens']} Greek words, {t['units']} units | Opus Literal words dropped {t['dropped']} of {t['opus_lit']} ({p(t['dropped'], t['opus_lit'])})"
          f" | Greek words with no English: merged {t['none_merged']} ({p(t['none_merged'], t['tokens'])}), Opus {p(t['none_opus'], t['tokens'])}, Fable {p(t['none_fable'], t['tokens'])}"
          f" | same Literal: {p(t['units_same_lit'], t['units'])} of units, {p(t['tokens_same_lit'], t['tokens'])} of Greek words; all three lists {p(t['tokens_same_all'], t['tokens'])}; same unit {p(t['tokens_same_unit'], t['tokens'])}"
          f" | Literal links both/either {p(t['lit_pairs_both'], t['lit_pairs_either'])} | English linked {p(t['english_linked'], t['english_words'])}")
print(len(left), "chapters still lack a reading")
