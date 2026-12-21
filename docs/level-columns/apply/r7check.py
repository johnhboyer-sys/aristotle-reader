"""Spot-check page for R7: per translation, a random sample of ticks R7 moves (out/ against out-r6/, the R1-R6 run of
12-18), none John has tapped before. Same cards as spotcheck.py (Right / Wrong + tap the word), with more context.

    python3 -I r7check.py      (after gen.py)

Writes r7check/index.html (db collection `r7check/`) and r7check/key.json.
"""
import json, re, random, os, glob, collections, sys

HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
sys.path.insert(0, HERE)
import rules
from rules3 import DIST

PER = 4
SRC = {"Cat/Edghill": "cat-edghill", "Int/Edghill": "int-edghill", "APr/Jenkinson": "apr-jenkinson",
       "APo/Mure": "apo-mure", "Top/Owen": "top-owen", "SE/Owen": "se-owen", "NE/Peters": "en-peters",
       "Poet/Butcher": "poet-butcher", "NE/Ross": "ross", "NE/Ostwald": "ostwald"}
TAPID = {"NE/Ross": "ENross", "NE/Ostwald": "ENostwald"}   # round-3 ids for the Ethics' second and third
WORK = lambda label: "EN" if label.startswith("NE/") else label.split("/")[0]

_gl = {}
def greek_lines(work):
    """ordered [(id, chapter, text)] from dist (as rules-pilot/build.py)"""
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


tapped = set(rules.johns_words()) | {k["tapset"] for k in json.load(open(HERE + "r7/key.json")).values()}
seen = {(k["label"], k["bekker"]) for k in json.load(open(HERE + "spotcheck/key.json")).values()}
cases = {}
for m in rules.MAIN:
    for c in rules.main_cases(*m): cases[(m[3], c["bekker"])] = c
for key, lab, genre in rules.collect.OTH:
    for c in rules.other_cases(key, lab, genre):
        if not c.get("unplaced"): cases[(lab, c["bekker"])] = c
for c in rules.collect2.cases(): cases[(c["label"], c["bekker"])] = c

rnd = random.Random(20261218)
D, KEY = [], {}
for label, src in SRC.items():
    rows = json.load(open(HERE + f"out/{src}.json")); old = {r["bekker"]: r for r in json.load(open(HERE + f"out-r6/{src}.json"))}
    pool = [r for r in rows if r["rule"] == "R7" and r.get("at") and not r.get("snap") and r["bekker"] in old
            and old[r["bekker"]].get("pos") != r["pos"] and (label, r["bekker"]) not in seen
            and f"{TAPID.get(label, WORK(label))}-{r['bekker']}" not in tapped and (label, r["bekker"]) in cases]
    pool.sort(key=lambda r: r["bekker"]); rnd.shuffle(pool)
    work = WORK(label); gl = greek_lines(work); ix = {g[0]: i for i, g in enumerate(gl)}
    for r in sorted(pool[:PER], key=lambda r: ix.get(r["bekker"], 0)):
        c = cases[(label, r["bekker"])]; pos = r["pos"]; W = c["win"].W; i = ix[r["bekker"]]
        col = re.match(r"\d+[ab]", r["bekker"]).group(0)
        lab = lambda j: gl[j][0][len(col):] if gl[j][0].startswith(col) and gl[j][0][len(col):].isdigit() else gl[j][0]
        ctx = lambda a, b: [{"n": lab(j), "t": gl[j][2]} for j in range(max(0, a), min(len(gl), b))]
        st, en = max(0, pos - 60), min(len(W), pos + 55)
        cid = f'{label.replace("/", "-")}-{r["bekker"]}'
        D.append(dict(id=cid, tr=f'{label} · ch. {gl[i][1]}', ln=lab(i), greek=gl[i][2], prev="", next="",
                      before=ctx(i - 4, i), after=ctx(i + 1, i + 4), one=True,
                      seg=[{"t": c["win"].txt(st, pos)}, {"m": "A"}, {"t": c["win"].txt(pos, en)}]))
        KEY[cid] = dict(label=label, bekker=r["bekker"], rule=r["rule"], pos=pos, r6=old[r["bekker"]]["pos"], live=r["cur"], lead=pos - st)
RULED = json.load(open(HERE + "r7check/taps.json")) if os.path.exists(HERE + "r7check/taps.json") else {}
D = [d for d in D if d["id"] not in RULED]   # ruled cards come off the page; key.json keeps them for scoring
print(len(D), "cards;", dict(collections.Counter(k["label"] for k in KEY.values())))
print(dict(collections.Counter(k["rule"] for k in KEY.values())))

t = open(HERE + "../taylor-page-3/index.html").read()
a = t.index("const D = ") + len("const D = "); _, n = json.JSONDecoder().raw_decode(t[a:])
t = t[:a] + json.dumps(D, ensure_ascii=False) + t[a + n:]
t = t.replace("round3/", "r7check/").replace("Bekker ticks — round 3", "Bekker ticks — R7 spot-check")
t = t.replace('aria-pressed="false">A</button>', 'aria-pressed="false">Right</button>')
t = t.replace('aria-pressed="false">Neither</button>', 'aria-pressed="false">Wrong</button>')
t = t.replace('<span class="mk ${s.m}">${s.m}</span>', '<span class="mk ${s.m}">tick</span>')
for must in ["r7check/", ">Right</button>", ">Wrong</button>", ">tick</span>"]: assert must in t, must
assert "round3" not in t
t = t.replace("<title>Bekker ticks — R7 spot-check</title>", "<title>Bekker ticks — R7 spot-check</title>\n<meta name=\"claude:search\" "
              "content=\"A ruling page of cards, each a Greek line with its English translation and a marked tick where the "
              "line begins. The reader taps Right or Wrong, or taps the word where the line should start. A spot-check of "
              "Bekker line placements in English translations of Aristotle.\">", 1)
assert 'name="claude:search"' in t
os.makedirs(HERE + "r7check", exist_ok=True)
open(HERE + "r7check/index.html", "w").write(t)
src = open(HERE + "../rules-pilot/lookup.py", encoding="utf-8").read()            # tap-to-define data
src = src.replace('HERE=os.path.dirname(os.path.abspath(__file__))+"/"', f'HERE={HERE + "r7check/"!r}', 1)
src = src.replace('WORK={"ENross":"EN","ENostwald":"EN"}', 'WORK={"ENross":"EN","ENostwald":"EN","NE":"EN"}', 1)
assert "r7check/" in src and '"NE":"EN"' in src
exec(compile(src, "lookup.py", "exec"), {"__name__": "__main__", "__file__": HERE + "../rules-pilot/lookup.py"})
json.dump(KEY, open(HERE + "r7check/key.json", "w"), indent=1)
