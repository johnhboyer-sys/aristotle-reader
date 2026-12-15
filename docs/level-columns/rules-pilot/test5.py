"""Test candidate rules R5, R6, the R1 postpositive fix and a narrowed R3 on round 3 (68 Opus cards) + the rules pilot (64 ticks).
John's word: round 3 from ../audit/rules3/rows.json (plain − john); pilot from db-snapshot.json + index.full.html."""
import sys, json, collections, itertools
HERE = "/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/rules-pilot/"
sys.path.insert(0, HERE + "../audit/rules3")
import rules3
from rules3 import cases, CTX, frac_rule, sentence_ends
from ls import norm, POST, content

WORK = lambda c: {"NE/Ross": "EN", "NE/Ostwald": "EN", "NE/Peters": "EN"}.get(c["label"], c["label"].split("/")[0])
STRIP = "‘’'\"“”(),.;:—-"
# ---- John's words
J = {}
for r in json.load(open(HERE + "../audit/rules3/rows.json")):
    J[r["id"]] = ("r3", cases[r["id"]]["old"] - r["plain"])
K = json.load(open(HERE + "key.json")); S = json.load(open(HERE + "db-snapshot.json"))
h = open(HERE + "index.full.html").read(); a = h.index("const D = ") + 10
for d in json.JSONDecoder().raw_decode(h[a:])[0]:
    r = S[d["id"]]; pos = K[d["id"]]["pos"]
    if r["choice"] == "A": J[d["id"]] = ("pilot", pos); continue
    m = len(d["seg"][0]["t"].split()); j = pos + r["word"] - m
    W = cases[d["id"]]["win"].W
    t = r["text"].strip(STRIP)
    jj = [k for k in sorted(range(j - 4, j + 5), key=lambda k: abs(k - j)) if W[k].strip(STRIP) == t]
    if not jj: print("!! no match", d["id"], r["text"], W[j - 3:j + 4]); continue
    if jj[0] != j: print("   card/W split differs:", d["id"], j - jj[0])
    J[d["id"]] = ("pilot", jj[0])

def ctx(c):
    W = c["win"].W; return CTX[(id(W), c["bekker"])]

def closing_chunk(c):
    """tokens of the line before its first Greek sentence end, if the line has one and the chunk is not the whole line"""
    F, tokw, wline, toks, prev = ctx(c); ends = sentence_ends(WORK(c), toks); lt = toks.get(c["bekker"], [])
    for i, (g, w) in enumerate(lt):
        if g in ends: return lt[:i + 1] if i + 1 < len(lt) else None
    return None

def r5_inside(c):
    ch = closing_chunk(c)
    if not ch: return False
    F, tokw, wline, toks, prev = ctx(c)
    eng = [x for g, _ in ch for x in tokw.get(g, [])]
    pe = [x for g, _ in toks.get(prev, []) for x in tokw.get(g, [])] if prev else []
    return bool(eng and pe and min(eng) < max(pe))

def r5_size(c, n=2):
    ch = closing_chunk(c)
    return bool(ch) and sum(1 for g, w in ch if norm(w) not in POST) <= n

def postpositive_fix(c, pos):
    F, tokw, wline, toks, prev = ctx(c); ln = c["bekker"]
    for g, w in toks.get(ln, []):
        if norm(w) not in POST: break
        for e in tokw.get(g, []):
            if pos - 3 <= e < pos and wline.get(e) == {ln}: return e
    return pos

def r6(c, pos, back=15):
    F, tokw, wline, toks, prev = ctx(c); ln = c["bekker"]
    s = pos
    while s > 0 and not F.B[s] and pos - s < back: s -= 1
    if s == pos or not F.B[s]: return pos
    first = next((q for q in range(s, pos) if wline.get(q)), None)
    if first is None or ln not in wline[first]: return pos
    mine = sum(1 for q in range(s, pos) if wline.get(q) == {ln}); other = sum(1 for q in range(s, pos) if wline.get(q) and ln not in wline[q])
    return s if mine >= other else pos

FR = {}
def frac(c):
    if c["id"] not in FR:
        F, tokw, wline, toks, prev = ctx(c); FR[c["id"]] = frac_rule(c, F, tokw, toks, c["bekker"], WORK(c))[0]
    return FR[c["id"]]

def place(c, v):
    pos = c["old"]
    if v["pp"]: pos = postpositive_fix(c, pos)
    flagged = bool(c["flag"]); after = "first-after-bulk" in c["flag"]
    r5 = (r5_inside(c) if v["r5"] == "inside" else r5_size(c) if v["r5"] == "size" else False)
    use = False
    if c["first"]: use = (flagged or r5) if v["r3"] == "narrow" else (v["r3"] == "all")
    if after and v["r4"]: use = True
    if r5: use = True
    f = frac(c) if use else None
    if f is not None: return f
    return r6(c, pos) if v["r6"] else pos

V0 = dict(pp=False, r3="all", r4=True, r5=None, r6=False)      # adopted R1-R4
variants = {"adopted R1-R4": V0}
for pp, r3, r5, r6_ in itertools.product((False, True), ("all", "narrow"), (None, "inside", "size"), (False, True)):
    variants[f"pp={int(pp)} r3={r3} r5={r5} r6={int(r6_)}"] = dict(pp=pp, r3=r3, r4=True, r5=r5, r6=r6_)
res = {}
for name, v in variants.items():
    hit = collections.Counter(); n = collections.Counter(); miss = []
    for cid, (src, j) in J.items():
        c = cases[cid]; p = place(c, v); n[src] += 1
        if abs(p - j) <= 2: hit[src] += 1
        else: miss.append((cid, p - j))
    res[name] = (hit, n, miss)
    print(f"{name:40} round3 {hit['r3']:2}/{n['r3']}  pilot {hit['pilot']:2}/{n['pilot']}  all {hit['r3']+hit['pilot']:3}/{n['r3']+n['pilot']}")
best = max(res, key=lambda k: sum(res[k][0].values()))
print("\nbest:", best); print("misses:", sorted(res[best][2]))
print("adopted misses:", sorted(res["adopted R1-R4"][2]))
json.dump({k: dict(hit=dict(v[0]), n=dict(v[1]), miss=v[2]) for k, v in res.items()}, open(HERE + "test5.json", "w"), indent=1)
