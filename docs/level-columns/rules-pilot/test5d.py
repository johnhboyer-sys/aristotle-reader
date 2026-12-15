"""R5 revised from John's pilot taps: a line opening with a short sentence ending whose English the translator pulled back.
Trigger: closing chunk (Greek sentence end inside the line, not the whole line) + T words of the previous line's English after the plain tick
(or the 'inside' test). Placement: chunk of <= 2 content words -> start of the next clause's English; longer -> sentence fraction."""
import sys; sys.path.insert(0, "/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/rules-pilot")
import test5 as T, test5b as B, test5c as C
def size(c): return sum(1 for g, w in T.closing_chunk(c) if T.norm(w) not in T.POST)
def place(c, trig, N, maxch):
    ch = T.closing_chunk(c)
    if ch and size(c) <= maxch:
        n, ns = C.trailing_prev(c)
        fire = n >= N if trig == "trail" else T.r5_inside(c)
        if fire:
            q = ns if size(c) <= 2 else T.frac(c)
            if q is not None: return q
    if (c["first"] or "first-after-bulk" in c["flag"]) and T.frac(c) is not None: return T.frac(c)
    return T.r6(c, c["old"])
base = {cid: B.place(T.cases[cid], None, "frac") for cid in T.J}
def report(name, fn):
    d = {}; ch = []
    for cid, (src, j) in T.J.items():
        p = fn(T.cases[cid]); d[cid] = abs(p - j)
        if p != base[cid]: ch.append(f"{cid} {base[cid]-j:+}→{p-j:+}")
    v = list(d.values())
    print(f"{name:28} {sum(x<=2 for x in v)} / {sum(x<=3 for x in v)} / {sum(x>5 for x in v)}   {', '.join(ch)}")
    return v
report("R1-R4 + R6", lambda c: base[c["id"]])
for trig in ("trail", "inside"):
    for N in ((3, 5, 8) if trig == "trail" else (0,)):
        for maxch in (4, 5):
            report(f"{trig} N={N} chunk<={maxch}", lambda c: place(c, trig, N, maxch))
