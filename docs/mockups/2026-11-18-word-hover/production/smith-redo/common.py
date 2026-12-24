"""Shared by compare.py and merge_three.py: load the three raw sets for the chapters every model has finished."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
MODELS = ("opus", "fable", "sonnet"); KINDS = ("lit", "loose", "sup")


def chapters():
    """(stem, cut, {model: [unit, ...]}) for each cut whose every part all three models have done."""
    for f in sorted((HERE / "cuts").glob("*.json")):
        cut = json.loads(f.read_text()); parts = range(1, len(cut["parts"]) + 1)
        fs = {m: [HERE / "out" / f"{f.stem}-p{k}-{m}.json" for k in parts] for m in MODELS}
        if not all(x.exists() for v in fs.values() for x in v): continue
        runs = {m: [u for x in v for u in json.loads(x.read_text())["units"]] for m, v in fs.items()}
        ids = [g for g, _ in cut["greek"]]
        for m, us in runs.items():
            assert sorted(k for u in us for k in u["g"]) == sorted(ids), f"{f.stem} {m}: tokens missing or repeated"
        yield f.stem, cut, runs


def groups(ids, runs):
    """Greek words are in one unit where at least two models put them together (joined pairs, closed up).
    A unit two models give alike always comes out whole: no other pair can reach it with two votes."""
    at = {m: {k: i for i, u in enumerate(us) for k in u["g"]} for m, us in runs.items()}
    up = {k: k for k in ids}
    def top(k):
        while up[k] != k: k = up[k]
        return k
    for m, us in runs.items():
        for u in us:
            for i, a in enumerate(u["g"]):
                for b in u["g"][i + 1:]:
                    if sum(at[x][a] == at[x][b] for x in runs) >= 2: up[top(b)] = top(a)
    out = {}
    for k in ids: out.setdefault(top(k), []).append(k)
    return list(out.values()), at
