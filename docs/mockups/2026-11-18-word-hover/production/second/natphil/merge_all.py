"""Merge the two readings of every chapter that has both, with production/merge.py unchanged (its --codex side is
Fable here), and count per translation.

  python3 -I merge_all.py            # writes merged/<stem>.json and stats.json, prints the table

A part's reading is out/<stem>-pK-<model>.json here if there is one, else the first reading where that still stands.
"""
import json, subprocess, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from claim import FAM, PROD, REP, fam, first
from validate import check


def reading(stem, k, m):
    f = HERE / "out" / f"{stem}-p{k}-{m}.json"
    if f.exists(): return f if not check(f"{stem}-p{k}", m) else None
    p, who = first(stem, k)
    return p if who == m and REP[stem]["first_reading"] == "stands" else None


def files(stem):
    r = {m: [reading(stem, k, m) for k in range(1, REP[stem]["parts"] + 1)] for m in ("opus", "fable")}
    return r if all(all(v) for v in r.values()) else None


def one(stem):
    r = files(stem)
    if not r: return stem, None
    cut = HERE / "cuts" / f"{stem}.json"; out = HERE / "merged" / f"{stem}.json"
    subprocess.run([sys.executable, "-I", str(PROD / "merge.py"), str(cut), str(out), "--opus", *map(str, r["opus"]),
                    "--codex", *map(str, r["fable"])], check=True, capture_output=True)
    m = json.loads(out.read_text()); m["rule"] = "lit = Opus ∩ Fable; loose, sup, units from Opus"
    out.write_text(json.dumps(m, ensure_ascii=False, indent=0))
    d = json.loads(cut.read_text())
    lab = {w: {g: tuple(frozenset(u[L]) for L in ("lit", "loose", "sup")) for f in r[w] for u in json.loads(f.read_text())["units"] for g in u["g"]} for w in r}
    O, F = lab["opus"], lab["fable"]; ids = [g for g, _ in d["greek"]]
    us = [u for f in r["opus"] for u in json.loads(f.read_text())["units"]]
    dark = [g for u in m["units"] if not (u["lit"] or u["loose"] or u["sup"]) for g in u["g"]]
    s = dict(chapters=1, greek=len(ids), english=len(d["words"]), units=len(us),
             opus_lit=sum(len(set(u["lit"])) for u in us), dropped=m["dropped_literal_words"],
             units_dropped=sum(any(True for w in set(u["lit"]) if not any(w in F[g][0] for g in u["g"])) for u in us),
             dark=len(dark), opus_dark=sum(not any(O[g]) for g in ids), fable_dark=sum(not any(F[g]) for g in ids),
             same_lit=sum(O[g][0] == F[g][0] for g in ids), same_all=sum(O[g] == F[g] for g in ids),
             lit_overlap=sum(bool(O[g][0] & F[g][0]) for g in ids if O[g][0] and F[g][0]), lit_both=sum(bool(O[g][0] and F[g][0]) for g in ids))
    return stem, s


if __name__ == "__main__":
    (HERE / "merged").mkdir(exist_ok=True); T = defaultdict(lambda: defaultdict(int)); left = defaultdict(int)
    with ThreadPoolExecutor(4) as ex:
        for stem, s in ex.map(one, REP):
            if s is None: left[fam(stem)] += 1; continue
            for k, v in s.items(): T[fam(stem)][k] += v
    P = lambda a, b: f"{100 * a / b:.1f}%" if b else "-"
    print("translation | chapters | Greek words | Opus Literal words | dropped | Greek words with no English (merged / Opus / Fable) | same Literal | same everything")
    for f in FAM:
        t = T.get(f)
        if not t: continue
        print(f"{f[0]} {f[1]} | {t['chapters']}{' of ' + str(t['chapters'] + left[f]) if left[f] else ''} | {t['greek']} | {t['opus_lit']} | {t['dropped']} ({P(t['dropped'], t['opus_lit'])}) | "
              f"{t['dark']} ({P(t['dark'], t['greek'])}) / {P(t['opus_dark'], t['greek'])} / {P(t['fable_dark'], t['greek'])} | {P(t['same_lit'], t['greek'])} | {P(t['same_all'], t['greek'])}")
    (HERE / "stats.json").write_text(json.dumps({" ".join(k): dict(v, left=left[k]) for k, v in T.items()}, indent=0))
