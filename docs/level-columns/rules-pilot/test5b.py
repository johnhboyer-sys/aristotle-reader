"""R5 variants on top of R1-R4 + R6: trigger (inside / size / inside&size) × placement (fraction / next-start)."""
import sys, json
sys.path.insert(0, "/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/rules-pilot")
import test5 as T
def next_start(c):
    ch = T.closing_chunk(c); F, tokw, wline, toks, prev = T.ctx(c)
    rest = toks[c["bekker"]][len(ch):]
    e = [x for g, w in rest if T.norm(w) not in T.POST for x in tokw.get(g, [])]
    return min(e) if e else None
def place(c, trig, how):
    pos = c["old"]; use = c["first"] or "first-after-bulk" in c["flag"]
    fire = {"inside": T.r5_inside, "size": T.r5_size, "both": lambda c: T.r5_inside(c) and T.r5_size(c), None: lambda c: False}[trig](c)
    if fire:
        p = T.frac(c) if how == "frac" else next_start(c)
        if p is not None: return p
    if use and T.frac(c) is not None: return T.frac(c)
    return T.r6(c, pos)
for trig in (None, "inside", "size", "both"):
    for how in ("frac", "next"):
        h = {"r3": 0, "pilot": 0}; miss = []
        for cid, (src, j) in T.J.items():
            p = place(T.cases[cid], trig, how)
            if abs(p - j) <= 2: h[src] += 1
            else: miss.append((cid, p - j))
        print(trig, how, h, sum(h.values()))
        if trig == "both": print("   misses", sorted(miss))
print("\nmetric: within 2 / within 3 / off by more than 5")
import test5
def adopted(c): return test5.place(c, test5.V0)
for name, fn in [("adopted R1-R4", adopted), ("+R6", lambda c: place(c, None, "frac")), ("+R6 +R5 inside", lambda c: place(c, "inside", "frac")),
                 ("+R6 +R5 inside&size", lambda c: place(c, "both", "frac")), ("+R6 +R5 size", lambda c: place(c, "size", "frac"))]:
    d = [abs(fn(T.cases[cid]) - j) for cid, (src, j) in T.J.items()]
    print(f"  {name:22} {sum(x<=2 for x in d)} / {sum(x<=3 for x in d)} / {sum(x>5 for x in d)}   (of {len(d)})")
live = [abs(T.cases[cid]["cur"] - j) for cid, (src, j) in T.J.items()]
print(f"  {'live ticks':22} {sum(x<=2 for x in live)} / {sum(x<=3 for x in live)} / {sum(x>5 for x in live)}")
