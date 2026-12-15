"""R5 trigger by how much of the previous line's English follows the plain tick."""
import sys; sys.path.insert(0, "/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/rules-pilot")
import test5b as B, test5 as T
def trailing_prev(c):
    ch = T.closing_chunk(c)
    if not ch: return 0, None
    F, tokw, wline, toks, prev = T.ctx(c); ns = B.next_start(c); p = c["old"]
    if ns is None or ns <= p: return 0, ns
    return sum(1 for q in range(p + 1, ns) if wline.get(q) == {prev}), ns
def place(c, N, how):
    n, ns = trailing_prev(c)
    if n >= N:
        q = ns if how == "next" else T.frac(c)
        if q is not None: return q
    if (c["first"] or "first-after-bulk" in c["flag"]) and T.frac(c) is not None: return T.frac(c)
    return T.r6(c, c["old"])
base = {cid: B.place(T.cases[cid], None, "frac") for cid in T.J}
for N in (3, 4, 5, 6, 8):
    for how in ("next", "frac"):
        d = {}; ch = []
        for cid, (src, j) in T.J.items():
            p = place(T.cases[cid], N, how); d[cid] = abs(p - j)
            if p != base[cid]: ch.append(f"{cid} {base[cid]-j:+}→{p-j:+}")
        v = list(d.values())
        print(f"N={N} {how:4}  {sum(x<=2 for x in v)} / {sum(x<=3 for x in v)} / {sum(x>5 for x in v)}   changed: {', '.join(ch)}")
