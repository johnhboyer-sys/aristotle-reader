"""Turn John's rulings into writes for the I.3 review page's database, and simulate them.

  python3 -I rulings/apply.py <snapshot> <last card, exclusive> [<first card to write>]
  e.g. python3 -I rulings/apply.py john-snap-4 s13-2
       python3 -I rulings/apply.py john-snap-6 end s13-2   # all cards checked, s13-2 on written

Reads rulings/db/rulings (his taps), rulings/items.json (each card's Claude and
Codex rows). Writes:
  rulings/writes/<collection>__<doc>.json   one file per document to write
  rulings/writes/plan.json                  [{collection, doc_id, file, exists}]
  <snapshot>-applied/                       the snapshot with the writes laid over it
It refuses if two chosen rows touch the same token, or a split leaves a member behind.
"""
import json, sys, shutil, runpy, io, contextlib
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent; T3 = HERE.parent
SNAP, CUT = sys.argv[1], sys.argv[2]
START = sys.argv[3] if len(sys.argv) > 3 else None
d = json.loads((T3 / "i3.json").read_text()); form = dict(d["greek"]); order = [g for g, _ in d["greek"]]
pos = {g: i for i, g in enumerate(order)}
sys.path.insert(0, str(HERE.resolve().parents[1])); from snapshot import coll
rul = {k: v["choice"] for k, v in coll(HERE / "db", "rulings").items()}
items = json.loads((HERE / "items.json").read_text())["items"]
ids = [i["id"] for i in items]
cards = items[:len(ids) if CUT == "end" else ids.index(CUT)]
first = ids.index(START) if START else 0
assert all(c["id"] in rul for c in cards), "an unruled card lies before the cut"

sys.argv = ["x", "--all", f"--db={SNAP}"]
with contextlib.redirect_stdout(io.StringIO()):
    R = runpy.run_path(str(T3 / "score_i3.py"))
cur_unit = {k: u for u in R["units"] for k in u}

rows, owner = [], {}
for c in cards:
    pick = {"take": c["rows"], "codex": c["codex"], "keep": []}[rul[c["id"]]]
    for r in pick:
        for t in r["toks"]:
            assert t not in owner, f"{t} is in {owner[t]} and {c['id']}"
            owner[t] = c["id"]
        if ids.index(c["id"]) >= first: rows.append((c["id"], r))

at = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
corr = coll(T3 / SNAP, "corrections")
unit = coll(T3 / SNAP, "units")
writes = {}
for cid, r in rows:
    toks = sorted(r["toks"], key=pos.get); p = r["prop"]
    for t in toks:
        writes[("corrections", t)] = {"lit": p["lit"], "loose": p["loose"], "sup": p["sup"], "word": form[t], "unit": "+".join(toks), "at": at}
    for t in toks:
        old = tuple(cur_unit.get(t, (t,)))
        if old != tuple(toks):
            left = [m for m in old if m not in toks]
            assert all(m in owner for m in left), f"{cid}: splitting {old} leaves {[m for m in left if m not in owner]} with no ruling"
            writes[("units", t)] = {"u": toks, "at": at}

out = HERE / "writes"; shutil.rmtree(out, ignore_errors=True); out.mkdir()
plan = []
for (c, k), v in sorted(writes.items(), key=lambda x: (x[0][0], pos[x[0][1]])):
    f = out / f"{c}__{k}.json"; f.write_text(json.dumps(v, ensure_ascii=False))
    plan.append({"collection": c, "doc_id": k, "file": str(f), "exists": k in (corr if c == "corrections" else unit)})
(out / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1))

sim = T3 / f"{SNAP}-applied"; shutil.rmtree(sim, ignore_errors=True)
shutil.copytree(T3 / SNAP, sim)
for (c, k), v in writes.items():
    (sim / c / f"{k}.json").write_text(json.dumps(v, ensure_ascii=False))

# check: in the simulated reading, each chosen row's unit reads exactly as the row says
sys.argv = ["x", "--all", f"--db={sim.name}"]
with contextlib.redirect_stdout(io.StringIO()):
    S = runpy.run_path(str(T3 / "score_i3.py"))
su = {k: u for u in S["units"] for k in u}
bad = 0
for cid, r in rows:
    u = tuple(sorted(r["toks"], key=pos.get)); p = r["prop"]
    got = (su[u[0]] == u, sorted(S["G_lit"][u]), sorted(S["G_lo"][u] - S["G_sup"][u]), sorted(S["G_sup"][u]))
    want = (True, p["lit"], p["loose"], p["sup"])
    if got != want: bad += 1; print("MISMATCH", cid, u, got, want)
print(f"{len(rows)} rows from {len(cards)} cards → {len(plan)} documents "
      f"({sum(x['exists'] for x in plan)} existing, {sum(not x['exists'] for x in plan)} new); mismatches: {bad}")
