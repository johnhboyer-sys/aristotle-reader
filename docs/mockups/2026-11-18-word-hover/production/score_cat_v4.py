"""Score the cloud session's v4 Organon baseline (Opus, Sonnet), and the v6 rerun by column once its
Cat 1a-1b Edghill files exist, on the Categories lines John ruled.

  python3 -I production/score_cat_v4.py [--organon=<path to organon/ on claude/funny-mendel-xyr4vb>]

Gold = score_cat.py's (production base + John's cat-snap-final corrections and units), cut to
the prefix he worked through (to 1b3.1, as in the 2026-11-25 score). The v4 files are per
Bekker column with their own English word numbers; they are mapped onto the review's word
numbers by matching word strings, and a link whose word does not map is dropped (counted).

Two views: all units in the prefix (untouched units count as accepted, so the gold leans to
the production reading, the page's base), and only units he touched (less anchored).
Reader-visible columns only: Literal exact / wrong word lit / Literal word missing.
"""
import json, sys, difflib
from pathlib import Path

sys.argv = [sys.argv[0], "--db=cat-snap-final"] + [a for a in sys.argv[1:] if a.startswith("--organon=")]
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import score_cat as S  # noqa: E402  (loads the gold at import)

ORG = Path(next((a[10:] for a in sys.argv if a.startswith("--organon=")),
                Path.home() / "Developer/aristotle-reader-hover/docs/mockups/2026-11-18-word-hover/organon"))
LAST = "1b3.1"
prefix = {g for g in S.order if S.pos[g] <= S.pos[LAST]}
P_UNITS = [u for u in S.UNITS if set(u) <= prefix]
assert P_UNITS and len({k for u in P_UNITS for k in u}) == len(prefix), "prefix must be whole units"
TOUCHED = [u for u in P_UNITS if any(k in S.corr for k in u)]

# map each column's English word numbers onto the review's
cols = ["1a", "1b", "2a"]
seq, owner = [], []
for c in cols:
    ws = json.loads((ORG / "cuts" / f"Cat-{c}.json").read_text())["english"]["edghill"]["words"]
    seq += ws; owner += [(c, i) for i in range(len(ws))]
wmap = {}
sm = difflib.SequenceMatcher(None, seq, S.W, autojunk=False)
for a, b, n in sm.get_matching_blocks():
    for i in range(n): wmap[owner[a + i]] = b + i
mapped = len(wmap)


def load_v4(model):
    lit, dropped = {}, 0
    for c in cols:
        r = json.loads((ORG / "out" / f"Cat-{c}-edghill-{model}.json").read_text())
        assert r.get("prompt", "").startswith("v4"), r.get("prompt")
        for x in r["units"]:
            ws = set()
            for w in x["lit"]:
                if (c, w) in wmap: ws.add(wmap[(c, w)])
                else: dropped += 1
            for k in x["g"]:
                if k in S.pos: lit[k] = ws
    return lit, dropped


def reader(ml, units):
    ex = wr = mi = 0
    for u in units:
        m, g = S.U(ml, u), S.G[u][0]
        ex += m == g; wr += bool(m - g); mi += bool(g - m)
    return ex, wr, mi, len(units)


runs = {lab: S.runs[lab][0] for lab in S.runs}
drops = {}
for m in ("opus", "sonnet"):
    runs[f"v4 {m}"], drops[m] = load_v4(m)
runs["v4 opus∩sonnet"] = {k: runs["v4 opus"].get(k, set()) & runs["v4 sonnet"].get(k, set()) for k in S.order}

# the v6 rerun by column (production/organon/out/<col>-edghill-p<k>-<model>.json), once both pilot columns exist
V6 = HERE / "organon" / "out"


def load_v6(model):
    lit = {}
    for c in cols[:2]:
        fs = sorted(V6.glob(f"Cat-{c}-edghill-p*-{model}.json"))
        if not fs: return None
        for f in fs:
            for x in json.loads(f.read_text())["units"]:
                ws = {wmap[(c, w)] for w in x["lit"] if (c, w) in wmap}
                for k in x["g"]:
                    if k in S.pos: lit[k] = ws
    return lit


v6 = {m: load_v6(m) for m in ("opus", "codex")}
for m in v6:
    if v6[m]: runs[f"v6 col {m}"] = v6[m]
if all(v6.values()):
    runs["v6 col opus∩codex"] = {k: v6["opus"].get(k, set()) & v6["codex"].get(k, set()) for k in S.order}

if __name__ == "__main__":
    print(f"English words mapped: {mapped} of {len(seq)} column words onto {len(S.W)} review words; "
          f"v4 Literal links dropped (unmapped word): opus {drops['opus']}, sonnet {drops['sonnet']}")
    out = {}
    for name, units in (("all units through 1b3.1", P_UNITS), ("units he touched", TOUCHED)):
        print(f"\n{name}: {len(units)} units   (Literal exact / wrong word lit / Literal word missing)")
        for lab, ml in runs.items():
            ex, wr, mi, n = reader(ml, units)
            print(f"  {lab:16} {100*ex/n:4.0f}% {100*wr/n:4.0f}% {100*mi/n:4.0f}%   ({ex}/{wr}/{mi} of {n})")
            out.setdefault(name, {})[lab] = {"exact": ex, "wrong": wr, "missing": mi, "units": n}
    json.dump(out, open(HERE / "scores-cat-v4.json", "w"), ensure_ascii=False, indent=1)
