"""Merge the three raw sets into one (a proposal; John has not ruled on it).

  python3 -I merge_three.py        # writes merged/<chapter>.json and prints the counts

Grouping: two Greek words share a unit where at least two of the three models put them in one unit.
Links:    an English word is kept for a unit where at least two models link it to that unit, by any label.
          (A model's words for a merged unit are those of every unit of its own that holds one of its Greek words, as in merge.py.)
Label:    Literal where at least two give it as Literal; Supplied where at least two give it as Supplied; Loose otherwise.
"""
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HERE, KINDS, MODELS, chapters, groups


def label(votes):
    if sum(votes.values()) < 2: return None
    return "lit" if votes["lit"] >= 2 else "sup" if votes["sup"] >= 2 else "loose"


if __name__ == "__main__":
    (HERE / "merged").mkdir(exist_ok=True); c = Counter()
    for stem, cut, runs in chapters():
        ids = [g for g, _ in cut["greek"]]; gs, at = groups(ids, runs); units = []
        own = {m: {frozenset(u["g"]) for u in us} for m, us in runs.items()}
        for g in gs:
            v = {}
            for m in MODELS:
                mine = {}
                for i in dict.fromkeys(at[m][k] for k in g):
                    for L in reversed(KINDS):            # a word under two labels in this model's units counts once, by the stronger
                        for w in runs[m][i][L]: mine[w] = L
                for w, L in mine.items(): v.setdefault(w, Counter())[L] += 1
            u = {"g": g, "lit": [], "loose": [], "sup": []}
            for w in sorted(v):
                L = label(v[w])
                if L: u[L].append(w); c[L] += 1; c[L + "_mixed"] += v[w][L] < 2
                else: c["dropped_" + next(iter(v[w]))] += 1
            units.append(u); c["units"] += 1; c["units_no_model_has"] += not any(frozenset(g) in s for s in own.values())
            c["empty_tokens"] += len(g) * (not any(u[L] for L in KINDS))
        c["chapters"] += 1; c["tokens"] += len(ids); c["words"] += len(cut["words"])
        c["words_unlinked"] += len(cut["words"]) - len({w for u in units for L in KINDS for w in u[L]})
        (HERE / "merged" / f"{stem}.json").write_text(json.dumps(
            {"rule": "proposal: units, links and Literal by two of three (opus, fable, sonnet); see merge_three.py", "units": units},
            ensure_ascii=False, indent=0))
    assert c["chapters"], "no finished chapter: nothing merged"
    print(json.dumps(c, indent=1))
