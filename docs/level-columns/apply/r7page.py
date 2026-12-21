"""Ruling page for R7: every tapped line (of the 212) where a translator put the line's first words ahead of the line
before's English. A = tick on the line's first word (R1/R2), B = tick after the earlier line's English (R7).

    python3 -I r7page.py

Writes r7/index.html (db collection `r7/`) and r7/key.json.
"""
import json, os, sys, re, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
sys.path.insert(0, HERE)
import test7, rules
from rules import place
from rules3 import DIST

_gl = {}
def greek_lines(work):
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


rows = test7.old132() + test7.spot80()
D, KEY, seen = [], {}, set()
for cid, c, js in rows:
    p, r = place(c)
    if r not in ("R1", "R6"): continue
    q = test7.r7(c, p)
    if q == p: continue
    if cid == "APr-Jenkinson-55b10": continue      # John 12-20: revisit on a page with the full passage
    lab = c.get("label") or ""
    work = rules.WORK(c) if lab else cid.split("-")[0]
    key = (lab, c["bekker"])
    if key in seen: continue
    seen.add(key)
    gl = greek_lines(work); ix = {g[0]: i for i, g in enumerate(gl)}; i = ix[c["bekker"]]
    col = re.match(r"\d+[ab]", c["bekker"]).group(0)
    nm = lambda j: gl[j][0][len(col):] if gl[j][0].startswith(col) and gl[j][0][len(col):].isdigit() else gl[j][0]
    ctx = lambda a, b: [{"n": nm(j), "t": gl[j][2]} for j in range(max(0, a), min(len(gl), b))]
    W = c["win"]; st, en = max(0, p - 40), min(len(W.W), q + 30)
    seg = [{"t": W.txt(st, p)}, {"m": "A"}, {"t": W.txt(p, q)}, {"m": "B"}, {"t": W.txt(q, en)}]
    pid = f'{lab.replace("/", "-")}-{c["bekker"]}'
    D.append(dict(id=pid, tr=f'{lab} · ch. {gl[i][1]}', ln=nm(i), greek=gl[i][2], prev="", next="",
                  before=ctx(i - 3, i), after=ctx(i + 1, i + 3), one=False, seg=seg))
    KEY[pid] = dict(label=lab, bekker=c["bekker"], tapset=cid, A=p, B=q, john=js,
                    earlier=("A" if min(abs(j - p) for j in js) <= 2 else "B" if min(abs(j - q) for j in js) <= 2 else "other"))
D.sort(key=lambda d: (KEY[d["id"]]["label"], d["id"]))
RULED = json.load(open(HERE + "r7/taps.json")) if os.path.exists(HERE + "r7/taps.json") else {}
D = [d for d in D if d["id"] not in RULED]   # ruled cards come off the page; key.json keeps them all
print(len(D), "cards;", dict(collections.Counter(k["earlier"] for k in KEY.values())))

t = open(HERE + "../taylor-page-3/index.html").read()
a = t.index("const D = ") + len("const D = "); _, n = json.JSONDecoder().raw_decode(t[a:])
t = t[:a] + json.dumps(D, ensure_ascii=False) + t[a + n:]
t = t.replace("round3/", "r7/").replace("Bekker ticks — round 3", "Bekker ticks — first word or after")
css = ".mk.A{color:var(--a);background:var(--abg)}.mk.B{color:var(--b);background:var(--bbg)}"
assert css in t
t = t.replace(css, css + "\n.mk{font-size:17px;vertical-align:baseline;padding:4px 8px 3px;border-width:2px}"
              ".mk.A + .w{background:var(--abg);color:var(--a);font-weight:600;padding:1px 3px;border-radius:3px}"
              ".mk.B + .w{background:var(--bbg);color:var(--b);font-weight:600;padding:1px 3px;border-radius:3px}", 1)
for must in ["r7/", ">Both fine</button>", ">Neither</button>", ".mk.B + .w"]: assert must in t, must
assert "round3" not in t
t = t.replace("<title>Bekker ticks — first word or after</title>", "<title>Bekker ticks — first word or after</title>\n"
              "<meta name=\"claude:search\" content=\"A ruling page of cards, each a Greek line with its English translation "
              "and two marked spots where the line might begin: A on the line's first word, B after English that belongs "
              "to the line before. The reader picks A, B, both, or taps another word. Bekker line placements in English "
              "translations of Aristotle.\">", 1)
assert 'name="claude:search"' in t
os.makedirs(HERE + "r7", exist_ok=True)
open(HERE + "r7/index.html", "w").write(t)
json.dump(KEY, open(HERE + "r7/key.json", "w"), indent=1, ensure_ascii=False)

src = open(HERE + "../rules-pilot/lookup.py", encoding="utf-8").read()            # tap-to-define data
src = src.replace('HERE=os.path.dirname(os.path.abspath(__file__))+"/"', f'HERE={HERE + "r7/"!r}', 1)
src = src.replace('WORK={"ENross":"EN","ENostwald":"EN"}', 'WORK={"ENross":"EN","ENostwald":"EN","NE":"EN"}', 1)
assert "r7/" in src and '"NE":"EN"' in src
exec(compile(src, "lookup.py", "exec"), {"__name__": "__main__", "__file__": HERE + "../rules-pilot/lookup.py"})
