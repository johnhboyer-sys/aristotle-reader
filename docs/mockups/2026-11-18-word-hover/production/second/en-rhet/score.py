"""Score each reading and the merge against John's own rulings.

  python3 -I score.py [--units]      # --units lists every unit where a reading's Literal differs from his

Ross, Ethics VI.6: his judging page (production/sample/ross-snap-1.json) laid over Opus, which the page started from,
so Opus is favoured. Rackham, Ethics I.2: test-i3/rulings-i2/gold2.py, the 23 November gold; the units the prompt's
older versions used as examples are left out, as in test-i3/score_i2v2.py. Needs test-i2/i2.json (gitignored; made by
test-i2/prep.py from the live EN book-01). Peters: no rulings in the repository.
Literal exact / a wrong word lit / a Literal word missing, in units of John's.
"""
import contextlib, io, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; HOVER = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HOVER / "test-i3/rulings-i2")]
import merge as M
L3 = ("lit", "loose", "sup")


def readings(stem):
    cut = json.loads((HERE / "cuts" / f"{stem}.json").read_text()); n = range(1, len(cut["parts"]) + 1)
    O = M.load([M.opus_file(stem, k) for k in n], cut)
    ff = [HERE / "out" / f"{stem}-p{k}-fable.json" for k in n]
    r = {"Opus": O}
    if all(f.exists() for f in ff):
        r["Fable"] = M.load(ff, cut)
        r["Merge"] = [{**u, **{k: set(u[k]) for k in L3}} for u in M.merge(O, r["Fable"], {g: i for i, (g, _) in enumerate(cut["greek"])})[0]]
    return cut, r


def score(name, stem, gold):
    cut, rs = readings(stem); W, form = cut["words"], dict(cut["greek"]); ws = lambda s: " ".join(W[w] for w in sorted(s)) or "-"
    print(f"{name}: {len(gold)} units")
    for who, us in rs.items():
        at = {k: u for u in us for k in u["g"]}; ex = wr = mi = al = 0; rows = []
        for u, g in gold.items():
            m = [set().union(*(at[k][x] for k in u)) for x in L3]; m[1] -= m[0] | m[2]
            ex += m[0] == g[0]; wr += bool(m[0] - g[0]); mi += bool(g[0] - m[0]); al += m[0] == g[0] and m[1] | m[2] == g[1] | g[2]
            if m[0] != g[0]: rows.append(f"    {' '.join(form[k] for k in u)} [{u[0]}]: {who} [{ws(m[0])}] John [{ws(g[0])}]")
        n = len(gold); print(f"  {who:6} {100*ex/n:3.0f}/{100*wr/n:.0f}/{100*mi/n:.0f}  ({ex}/{wr}/{mi}); all labels, Loose and Supplied as one: {al}")
        if "--units" in sys.argv: print("\n".join(rows))


def ross():
    snap = json.loads((HOVER / "production/sample/ross-snap-1.json").read_text()); c = snap["corrections"]
    cut, rs = readings("EN6-06-ross"); order = {g: i for i, (g, _) in enumerate(cut["greek"])}; at = {k: u for u in rs["Opus"] for k in u["g"]}
    uo = {k: tuple(sorted(at[k]["g"], key=order.get)) for k in order}
    for k, v in snap["units"].items():
        for m in uo[k]:
            if m not in v["u"]: uo[m] = tuple(snap["units"][m]["u"]) if m in snap["units"] else (m,)
        uo[k] = tuple(v["u"])
    def lab(k):
        x = c.get(k) or at[k]; l = set(x["lit"]); s = set(x["sup"]) - l; return l, set(x["loose"]) - l - s, s
    return {u: [set().union(*(lab(k)[i] for k in u)) for i in range(3)] for u in dict.fromkeys(tuple(sorted(uo[g], key=order.get)) for g in order)}


def rackham():
    with contextlib.redirect_stdout(io.StringIO()): import gold2
    a = gold2.SJ.d; b = json.loads((HERE / "cuts/EN-01-02-english.json").read_text())
    assert a["words"] == b["words"] and [["1094" + g, f] for g, f in a["greek"]] == b["greek"], "I.2 is not the text he ruled on"
    src = (HOVER / "test-i3/score_i2v2.py").read_text(); ex = eval(src[src.index("EXAMPLES = ") + 11:src.index("units = [")])
    return {tuple("1094" + k for k in u): [set(x) for x in gold2.GOLD[u]] for u in gold2.UNITS if not set(u) & ex}


score("Ross, Ethics VI.6 (the page started from Opus)", "EN6-06-ross", ross())
score("Rackham, Ethics I.2", "EN-01-02-english", rackham())
print("Peters: no rulings by John in the repository")
