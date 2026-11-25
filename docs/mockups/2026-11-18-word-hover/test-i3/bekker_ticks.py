"""Can word links place Bekker ticks? A free test on existing alignments (2026-11-22).

  python3 -I bekker_ticks.py

For each printed Ostwald tick in I.3 (i3.json) and Ostwald's I.2 (i2o.json), the tick's
Bekker line is predicted from an alignment's word links, three ways:
  first  - the first English word linked to the line's earliest linked Greek token
  min    - the earliest English word linked to any token of the line
  bulk   - John's rule: the start of the largest run of the line's linked English
           (words no more than GAP apart), so a stray early or late link is ignored
Links are Literal + Loose (+ Supplied for v5). Scored as distance in English words
from the printed tick, which sits on a word boundary of the transcription.
Alignments: John's I.3 gold (john-snap-7, built as in score_i3.py), and every
model output on disk for these two chapters.
"""
import json, re, runpy, io, contextlib, sys, statistics
from pathlib import Path

HERE = Path(__file__).parent
GAP = 3


def word_starts(english):
    return [m.start() for m in re.finditer(r"[A-Za-z’'-]+", english)]


def from_output(f, pos):
    r = json.loads((HERE / f).read_text())
    links = {}
    for x in r.get("units") or []:
        ws = set(x["lit"]) | set(x["loose"]) | set(x.get("sup", []))
        for k in x["g"]:
            if k in pos: links[k] = ws
    return links


def predict(links, toks, nwords):
    per = [(k, sorted(w for w in links.get(k, ()) if 0 <= w < nwords)) for k in toks]
    per = [(k, ws) for k, ws in per if ws]
    if not per: return None
    first = per[0][1][0]
    allw = sorted({w for _, ws in per for w in ws})
    runs, cur = [], [allw[0]]
    for w in allw[1:]:
        if w - cur[-1] <= GAP: cur.append(w)
        else: runs.append(cur); cur = [w]
    runs.append(cur)
    bulk = max(runs, key=len)[0]          # max() keeps the earliest of equal runs
    return {"first": first, "min": allw[0], "bulk": bulk}


def score(name, d, aligns):
    starts = word_starts(d["english"])
    nwords = len(starts)
    order = [g for g, _ in d["greek"]]
    lines = {}
    for g in order: lines.setdefault(g.split(".")[0], []).append(g)
    col = order[0][0]
    rows = []
    for label, off, real in d["ticks"]:
        if not real: continue
        if label.startswith("1095a"): line, col = "a1", "a"
        elif label.startswith("1094b"): line, col = "b1", "b"
        else: line = f"{col}{label}"
        if line not in lines: continue
        gold = min(range(nwords), key=lambda i: abs(starts[i] - off))
        rows.append((line, gold, lines[line]))
    print(f"\n{name}: {len(rows)} printed ticks ({', '.join(r[0] for r in rows)})")
    print(f"{'alignment':28} {'first':>14} {'min':>14} {'bulk':>14}   (words off, each tick; then mean |off|)")
    for an, links in aligns.items():
        out = {m: [] for m in ("first", "min", "bulk")}
        for line, gold, toks in rows:
            p = predict(links, toks, nwords)
            for m in out: out[m].append(None if p is None else p[m] - gold)
        cell = lambda v: " ".join("—" if x is None else f"{x:+d}" for x in v) + f" |{statistics.mean(abs(x) for x in v if x is not None):.1f}"
        print(f"{an:28} " + "   ".join(f"{cell(out[m]):>14}" for m in out))


# I.3: John's gold + v4 (+ v5 when present)
d3 = json.loads((HERE / "i3.json").read_text())
pos3 = {g: i for i, (g, _) in enumerate(d3["greek"])}
sys.argv = ["x", "--all", "--db=john-snap-7"]
with contextlib.redirect_stdout(io.StringIO()):
    S = runpy.run_path(str(HERE / "score_i3.py"))
gold3 = {k: S["G_lit"][u] | S["G_lo"][u] for u in S["scope"] for k in u}
a3 = {"John (john-snap-7)": gold3}
for f in sorted(HERE.glob("out[45]*-i3-*.json")):
    a3[f.stem.replace("-i3-", " ")] = from_output(f.name, pos3)
score("NE I.3 Ostwald", d3, a3)

d2 = json.loads((HERE / "i2o.json").read_text())
pos2 = {g: i for i, (g, _) in enumerate(d2["greek"])}
a2 = {f.stem.replace("-i2o-", " "): from_output(f.name, pos2) for f in sorted(HERE.glob("out*-i2o-*.json"))}
score("NE I.2 Ostwald (no gold alignment; models only)", d2, a2)
