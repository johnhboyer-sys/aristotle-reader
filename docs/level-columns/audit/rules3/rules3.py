"""Test candidate placement rules against John's round-3 rulings (Opus-linked works only).
Rules: plain line start (ls.py), spillover-refined (ls2.py), unbroken run, sentence fraction.
Usage: python3 -I rules3.py   (reads ../../taylor-page-3/{answer-key.json,db-snapshot.json,index.v4.html})"""
import sys, json, re, collections, glob
AUD = "/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit"
LC = AUD.rsplit("/", 1)[0] + "/"
for p in (AUD, AUD + "/linestart", AUD + "/linestart2", AUD + "/links-other"): sys.path.insert(0, p)
import ls2, collect, collect2
from place import lineof
CTX = {}
_p2 = ls2.place_line2
def cap(F, tokw, wline, toks, ln, prev):
    CTX[(id(F.W), ln)] = (F, tokw, wline, toks, prev)
    return _p2(F, tokw, wline, toks, ln, prev)
ls2.place_line2 = cap
cases = {c["id"]: c for c in collect.all_cases() + collect2.cases()}

K = json.load(open(LC + "taylor-page-3/answer-key.json"))
R = json.load(open(LC + "taylor-page-3/db-snapshot.json"))
D = {d["id"]: d for d in json.loads(re.search(r"const D = (\[.*?\]);\n", open(LC + "taylor-page-3/index.v4.html").read(), re.S).group(1))}

# Greek line texts, for sentence ends
DIST = "/Users/johnboyer/Developer/aristotle-reader/build/dist/"
_lt = {}
def linetext(work):
    if work not in _lt:
        m = {}
        for p in sorted(glob.glob(DIST + work + "/book-*.json")):
            for s in json.load(open(p))["segments"]:
                for l in s["greek"]: m[f"{s['column']}{l['n']}"] = l["text"]
        _lt[work] = m
    return _lt[work]
END = re.compile(r"\s*[.·;·;:]")
def sentence_ends(work, toks):
    """set of token ids followed by . · ; in their line's text"""
    T = linetext(work); ends = set()
    for ln, lt in toks.items():
        txt = T.get(ln, ""); pos = 0
        for g, w in lt:
            at = txt.find(w, pos)
            if at < 0: continue
            pos = at + len(w)
            if END.match(txt[pos:]): ends.add(g)
    return ends

def run_rule(c, F, tokw, toks, ln, plain, gap=3):
    """the line's main unbroken run of English; keep plain if inside it, else the run's start"""
    P = sorted({w for g, _ in toks.get(ln, []) for w in tokw.get(g, [])})
    if not P: return plain
    runs = [[P[0]]]
    for w in P[1:]:
        (runs[-1].append(w) if w - runs[-1][-1] <= gap + 1 else runs.append([w]))
    main = max(runs, key=lambda r: (len(r), -r[0]))
    return plain if main[0] - 1 <= plain <= main[-1] + 1 else main[0]

def frac_rule(c, F, tokw, toks, ln, work):
    ends = sentence_ends(work, toks)
    order = [(l, g) for l, lt in toks.items() for g, _ in lt]
    ix = next(i for i, (l, g) in enumerate(order) if l == ln)
    s = ix
    while s > 0 and order[s - 1][1] not in ends: s -= 1
    e = ix
    while e < len(order) - 1 and order[e][1] not in ends: e += 1
    sent = [g for _, g in order[s:e + 1]]
    f = (ix - s) / len(sent)
    E = sorted({w for g in sent for w in tokw.get(g, [])})
    if not E: return None, f
    lo, hi = E[0], E[-1]
    return lo + round(f * (hi - lo + 1)), f

def main():
    rows = []
    for cid, r in sorted(R.items()):
        k = K[cid]
        if k["type"] == "check": continue
        c = cases.get(cid)
        if c is None: print("no case", cid); continue
        W = c["win"].W; F, tokw, wline, toks, prev = CTX[(id(W), c["bekker"])]
        meth = c["new"]; oth = c["old"] if k["type"] == "spill" else c["cur"]
        ml, ol = k["method"], ("B" if k["method"] == "A" else "A")
        p1 = min(meth, oth); st = max(0, p1 - 45)
        if r["choice"] == ml: john = meth
        elif r["choice"] == ol: john = oth
        elif r["choice"] == "both": john = None
        else:
            mk = {}; n = 0
            for sg in D[cid]["seg"]:
                if "m" in sg: mk[sg["m"]] = n
                else: n += len(sg["t"].split())
            absof = {ml: meth, ol: oth}
            L = min(mk, key=lambda x: abs(r["word"] - mk[x]))   # anchor on the nearer marker: card text and W can split words differently
            john = absof[L] + r["word"] - mk[L]
            tapped = W[john] if john < len(W) else None
            if tapped is None or tapped.strip("‘’'\"“”(),.;:") != r["text"].strip("‘’'\"“”(),.;:"):
                print(f"!! {cid}: word {r['word']} → {tapped!r}, db says {r['text']!r}"); continue
        if john is None: continue
        work = {"ENross": "EN", "ENostwald": "EN"}.get(cid.split("-")[0], cid.split("-")[0])
        plain = c["old"]
        rn = run_rule(c, F, tokw, toks, c["bekker"], plain)
        fr, f = frac_rule(c, F, tokw, toks, c["bekker"], work)
        rows.append(dict(id=cid, type=k["type"], tr=k["translation"], choice=r["choice"], plain=plain - john, refined=meth - john,
                         live=c["cur"] - john, run=rn - john, frac=(fr - john) if fr is not None else None, f=round(f, 2)))
    print(f"{'case':14} {'type':9} {'tr':14} ch       plain refined live  run  frac  (f)")
    for x in sorted(rows, key=lambda x: (x["type"], x["id"])):
        print(f"{x['id']:14} {x['type']:9} {x['tr']:14} {x['choice']:7} " + " ".join(f"{x[k]:+5}" if x[k] is not None else "    -" for k in ("plain", "refined", "live", "run", "frac")) + f"  ({x['f']})")
    print("\nwithin 2 words of John's word:")
    for T in sorted({x["type"] for x in rows}) + ["ALL"]:
        xs = [x for x in rows if T == "ALL" or x["type"] == T]
        print(f"  {T:9} n={len(xs):2} " + "  ".join(f"{k} {sum(1 for x in xs if x[k] is not None and abs(x[k]) <= 2):2}" for k in ("plain", "refined", "live", "run", "frac")))
    json.dump(rows, open(AUD + "/rules3/rows.json", "w"), indent=1)

if __name__ == "__main__":
    main()
