"""Check an aligner output against its chunk, and stamp it if it passes.

  python3 -I validate.py <work>-<col> <translation> <model>
    reads pending/<work>-<col>-<translation>-<model>.json ({"units": [...]}),
    or out/ if there is no pending file

Checks: every Greek token of the chunk in exactly one unit, no unknown ids,
every word number in range. On success it rewrites the file with a header
(chunk, translation, model, prompt, words_sha256) and prints OK; on failure it
prints each problem and leaves the file as it was. A passing pending file is
written to out/ and removed from pending/ (gitignored), so only checked
outputs reach git.
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
cid, trans, model = sys.argv[1:4]
name = f"{cid}-{trans}-{model}.json"
pend = HERE / "pending" / name
f = pend if pend.exists() else HERE / "out" / name
idx = {c["id"]: c for c in json.loads((HERE / "cuts" / "index.json").read_text())["chunks"]}
ch = json.loads((HERE / "cuts" / f"{cid}.json").read_text())
nwords = len(ch["english"][trans]["words"])
want = [g for g, _ in ch["greek"]]
probs = []
try:
    d = json.loads(f.read_text())
    units = d["units"]
except Exception as e:
    print("FAIL: cannot read", f.name, e); sys.exit(1)
seen = {}
for i, u in enumerate(units):
    if not isinstance(u, dict) or not {"g", "lit", "loose"} <= set(u):
        probs.append(f"unit {i}: needs g, lit, loose"); continue
    if not u["g"]:
        probs.append(f"unit {i}: empty g")
    for g in u["g"]:
        if g not in set(want): probs.append(f"unit {i}: unknown token id {g}")
        elif g in seen: probs.append(f"token {g} in units {seen[g]} and {i}")
        else: seen[g] = i
    for k in ("lit", "loose"):
        bad = [w for w in u[k] if not isinstance(w, int) or not 0 <= w < nwords]
        if bad: probs.append(f"unit {i}: {k} word numbers out of range 0..{nwords-1}: {bad}")
missing = [g for g in want if g not in seen]
if missing:
    probs.append(f"{len(missing)} tokens in no unit: {' '.join(missing[:40])}{' …' if len(missing) > 40 else ''}")
if probs:
    print("FAIL", f.name); print("\n".join(probs[:60])); sys.exit(1)
order = {g: i for i, g in enumerate(want)}
units.sort(key=lambda u: min(order[g] for g in u["g"]))
out = {"chunk": cid, "translation": trans, "model": model, "prompt": "v4 + column-edge note (organon/gen_prompts.py)",
       "words_sha256": idx[cid]["words_sha256"][trans], "via": d.get("via", "subagent"), "units": units}
(HERE / "out" / name).write_text(json.dumps(out, ensure_ascii=False))
if f == pend: pend.unlink()
f = HERE / "out" / name
linked = sum(1 for u in units if u["lit"] or u["loose"])
print(f"OK {f.name}: {len(units)} units, {len(want)} tokens, {linked} units linked, {nwords} English words")
