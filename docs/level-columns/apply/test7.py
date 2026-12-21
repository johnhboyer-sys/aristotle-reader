"""Test R7 (a line's first words moved ahead of the line before's English: tick goes after that English) and the
fraction snap (R3/R4/R5 must not split a phrase) on all of John's taps: the 132 of round 3 and the pilot, and the 80
of the spot-check (with the critique page's answers).

    python3 -I test7.py
"""
import json, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
sys.path.insert(0, HERE)
import rules
from rules import ctx, place_r6 as place, rules3

SNAP = 3       # the snap moves a fraction tick at most this many words
r7 = rules.r7  # adopted 12-21 (rules.place); this file keeps the comparison with R1-R6


def snap(c, q):
    F = ctx(c)[0]
    if F.B[q]: return q
    for d in range(1, SNAP + 1):
        for s in (q + d, q - d):
            if 0 < s < len(F.W) and F.B[s]: return s
    return q


def place7(c, use7=True, use_snap=True):
    q, rule = rules.place_r6(c)
    if use_snap and rule in ("R3", "R4") or (use_snap and rule == "R5" and q != rules.next_start(c)):
        q2 = snap(c, q); q, rule = (q2, rule + "+snap") if q2 != q else (q, rule)
    if use7 and rule in ("R1", "R6"):
        q2 = r7(c, q); q, rule = (q2, "R7") if q2 != q else (q, rule)
    return q, rule


# ---- John's answers
def old132():
    J = rules.johns_words()
    return [(cid, rules3.cases[cid], [j]) for cid, j in J.items()]


def spot80():
    K = json.load(open(HERE + "spotcheck/key.json")); T = json.load(open(HERE + "spotcheck/taps.json"))
    cases = {}
    for m in rules.MAIN:
        for c in rules.main_cases(*m): cases[(m[3], c["bekker"])] = c
    for key, lab, genre in rules.collect.OTH:
        for c in rules.other_cases(key, lab, genre):
            if not c.get("unplaced"): cases[(lab, c["bekker"])] = c
    for c in rules.collect2.cases(): cases[(c["label"], c["bekker"])] = c
    out = []
    for cid, k in K.items():
        r = T[cid]; pos = k["pos"]
        if "final" in r: offs = r["final"]["accept_offsets"]
        elif r.get("choice") == "A": offs = [0]
        elif "word" in r: offs = [r["word"] - min(40, pos)]
        elif "words_after_tick" in r: offs = [r["words_after_tick"]]
        else: offs = [a["words_after_tick"] for a in r["accept"]]
        c = cases[(k["label"], k["bekker"])]
        assert place(c)[0] == pos, cid                               # the applied rules reproduce the card's tick
        out.append((cid, c, [pos + o for o in offs]))
    return out


def score(rows, f):
    d = [(cid, min(abs(f(c)[0] - j) for j in js), f(c)[1]) for cid, c, js in rows]
    return sum(x <= 2 for _, x, _ in d), sum(x > 5 for _, x, _ in d), d


def with_r7_page(rows):
    K = json.load(open(HERE + "r7/key.json")); T = json.load(open(HERE + "r7/taps.json"))
    by = {k["tapset"]: (k, T[pid]["choice"]) for pid, k in K.items() if pid in T}
    out = []
    for cid, c, js in rows:
        if cid in by:
            k, ch = by[cid]; js = {"A": [k["A"]], "B": [k["B"]], "both": [k["A"], k["B"]]}.get(ch, js)
        out.append((cid, c, js))
    return out


if __name__ == "__main__":
    sets = {"132 (round 3 + pilot)": with_r7_page(old132()), "80 (spot-check)": with_r7_page(spot80())}
    assert len(sets["132 (round 3 + pilot)"]) == 132 and len(sets["80 (spot-check)"]) == 80
    variants = {"R1-R6 (adopted)": lambda c: place(c), "+ snap": lambda c: place7(c, use7=False),
                "+ R7": lambda c: place7(c, use_snap=False), "+ both": lambda c: place7(c)}
    base, got = {}, {}
    for name, rows in sets.items():
        print(f"\n{name}")
        for vn, f in variants.items():
            hit, far, d = score(rows, f)
            print(f"  {vn:17} within 2: {hit:3} of {len(rows)}   off by more than 5: {far}")
            if vn == "R1-R6 (adopted)": base[name] = {cid: x for cid, x, _ in d}
            else:
                gain = [cid for cid, x, r in d if x <= 2 < base[name][cid]]
                loss = [cid for cid, x, r in d if base[name][cid] <= 2 < x]
                print(f"  {'':17} fixed {len(gain)} {gain[:12]}\n  {'':17} broke {len(loss)} {loss[:12]}")
            if vn == "+ R7": got[name] = hit
    want = {"132 (round 3 + pilot)": 113, "80 (spot-check)": 67}
    print("R7 self-test:", got, "want", want); sys.exit(0 if got == want else 1)
    # how often each change fires across all ticks of the ten translations
    by = rules.all_cases(); cnt = collections.Counter(); tot = 0
    for lab, cs in by.items():
        for c in cs:
            tot += 1; q, r = place7(c)
            if r in ("R7",) or r.endswith("+snap"): cnt[(lab, r)] += 1
    print(f"\nfires across all {tot} ticks:", dict(sorted(cnt.items())))
