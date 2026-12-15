"""Pilot of the adopted rules (R1-R4, ruled 2026-12-15) on whole chapters, one per Opus-linked translation.
Tick = plain line start (R1, no spillover skip: R2); on a column's first line (R3) or a line flagged
first-after-bulk (R4), the sentence fraction. Chapters with a round-3 card are left out.
Writes index.html (then run lookup.py) and key.json."""
import json, re, random, sys, os, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
sys.path.insert(0, HERE + "../audit/rules3")
import rules3                                   # runs the cases and captures each line's context
from rules3 import cases, CTX, frac_rule, DIST
R3 = set(json.load(open(HERE + "../taylor-page-3/answer-key.json")))
WORK = {"NE/Ross": "EN", "NE/Ostwald": "EN", "NE/Peters": "EN"}
PER, LO, HI = 1, 5, 9                           # chapters per translation, ticks per chapter

_gl = {}
def greek_lines(work):
    """ordered [(id, chapter, text)] from dist"""
    if work not in _gl:
        out = []
        for p in sorted(glob.glob(DIST + work + "/book-*.json")):
            b = json.load(open(p)); ch = None
            for s in b["segments"]:
                starts = {c["beforeLine"]: c["chapter"] for c in s.get("chapterStarts") or []}
                for l in s["greek"]:
                    if l["n"] in starts: ch = f'{b["book"]}.{starts[l["n"]]}'
                    out.append((f'{s["column"]}{l["n"]}', ch, l["text"]))
        _gl[work] = out
    return _gl[work]

groups = collections.defaultdict(list)
for c in cases.values():
    work = WORK.get(c["label"], c["label"].split("/")[0])
    gl = greek_lines(work); ix = {g[0]: i for i, g in enumerate(gl)}
    if c["bekker"] not in ix: continue
    c["_i"], c["_work"] = ix[c["bekker"]], work
    groups[(c["label"], gl[ix[c["bekker"]]][1])].append(c)

rnd = random.Random(20261215)
D, KEY = [], {}
for label in sorted({k[0] for k in groups}):
    pool = [k for k, cs in groups.items() if k[0] == label and LO <= len(cs) <= HI and not any(c["id"] in R3 for c in cs)]
    pool.sort(); rnd.shuffle(pool)
    for key in pool[:PER]:
        for c in sorted(groups[key], key=lambda c: c["_i"]):
            W = c["win"].W; F, tokw, wline, toks, prev = CTX[(id(W), c["bekker"])]
            use_frac = c["first"] or "first-after-bulk" in c["flag"]
            fr, f = frac_rule(c, F, tokw, toks, c["bekker"], c["_work"]) if use_frac else (None, None)
            pos, rule = (fr, "R3" if c["first"] else "R4") if fr is not None else (c["old"], "R1")
            gl = greek_lines(c["_work"]); i = c["_i"]; col = re.match(r"\d+[ab]", c["bekker"]).group(0)
            lab = lambda j: gl[j][0][len(col):] if gl[j][0].startswith(col) and gl[j][0][len(col):].isdigit() else gl[j][0]
            ctx = lambda a, b: [{"n": lab(j), "t": gl[j][2]} for j in range(max(0, a), min(len(gl), b))]
            st, en = max(0, pos - 40), min(len(W), pos + 45)
            D.append(dict(id=c["id"], tr=f'{label} · ch. {key[1]}', ln=lab(i), greek=gl[i][2], prev="", next="",
                          before=ctx(i - 2, i), after=ctx(i + 1, i + 3), one=True,
                          seg=[{"t": c["win"].txt(st, pos)}, {"m": "A"}, {"t": c["win"].txt(pos, en)}]))
            KEY[c["id"]] = dict(label=label, chapter=key[1], rule=rule, pos=pos, plain=c["old"], live=c["cur"],
                                flag=c["flag"], first=c["first"], f=f)
print(len(D), "ticks;", collections.Counter(k["label"] + " " + k["chapter"] for k in KEY.values()))
print(collections.Counter(k["rule"] for k in KEY.values()), "rule tick = live tick (±2):",
      sum(abs(k["pos"] - k["live"]) <= 2 for k in KEY.values()))

t = open(HERE + "../taylor-page-3/index.html").read()
a = t.index("const D = ") + len("const D = "); _, n = json.JSONDecoder().raw_decode(t[a:])
t = t[:a] + json.dumps(D, ensure_ascii=False) + t[a + n:]
t = t.replace("round3/", "rulespilot/").replace("Bekker ticks — round 3", "Bekker ticks — rules pilot")
t = t.replace('aria-pressed="false">A</button>', 'aria-pressed="false">Right</button>')
t = t.replace('aria-pressed="false">Neither</button>', 'aria-pressed="false">Wrong</button>')
t = t.replace('<span class="mk ${s.m}">${s.m}</span>', '<span class="mk ${s.m}">tick</span>')
for must in ["rulespilot/", ">Right</button>", ">Wrong</button>", ">tick</span>"]: assert must in t, must
assert "round3" not in t
open(HERE + "index.html", "w").write(t)
json.dump(KEY, open(HERE + "key.json", "w"), indent=1)
