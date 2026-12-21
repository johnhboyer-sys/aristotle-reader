"""The four R7 cards John answered A where R7 says B: wide context, the same A / B choice, and a note box.

    python3 -I r7why.py

Writes r7why/index.html (db: choices in `r7why/`, notes in `r7why-notes/`).
"""
import json, os, sys, re, glob
HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
sys.path.insert(0, HERE)
import test7, rules
from rules3 import DIST

IDS = ["NE-Ross-1152b30", "Poet-Butcher-1449b30", "NE-Ostwald-1096a15", "NE-Ostwald-1098b15"]

def greek_lines(work):
    out = []
    for p in sorted(glob.glob(DIST + work + "/book-*.json")):
        b = json.load(open(p)); ch = None
        for s in b["segments"]:
            starts = {c["beforeLine"]: c["chapter"] for c in s.get("chapterStarts") or []}
            for l in s["greek"]:
                if l["n"] in starts: ch = f'{b["book"]}.{starts[l["n"]]}'
                out.append((f'{s["column"]}{l["n"]}', ch, l["text"]))
    return out


K = json.load(open(HERE + "r7/key.json")); T = json.load(open(HERE + "r7/taps.json"))
rows = {cid: c for cid, c, js in test7.old132() + test7.spot80()}
D, GL = [], {}
for pid in IDS:
    k = K[pid]; c = rows[k["tapset"]]; A, B = k["A"], k["B"]; work = rules.WORK(c)
    gl = GL.setdefault(work, greek_lines(work)); ix = {g[0]: i for i, g in enumerate(gl)}; i = ix[c["bekker"]]
    col = re.match(r"\d+[ab]", c["bekker"]).group(0)
    nm = lambda j: gl[j][0][len(col):] if gl[j][0].startswith(col) and gl[j][0][len(col):].isdigit() else gl[j][0]
    ctx = lambda a, b: [{"n": nm(j), "t": gl[j][2]} for j in range(max(0, a), min(len(gl), b))]
    W = c["win"]; st, en = max(0, A - 90), min(len(W.W), B + 70)
    seg = [{"t": W.txt(st, A)}, {"m": "A"}, {"t": W.txt(A, B)}, {"m": "B"}, {"t": W.txt(B, en)}]
    D.append(dict(id=pid, tr=f'{k["label"]} · ch. {gl[i][1]} · you picked {T[pid]["choice"]}', ln=nm(i), greek=gl[i][2],
                  prev="", next="", before=ctx(i - 6, i), after=ctx(i + 1, i + 5), one=False, seg=seg))
print(len(D), "cards")

t = open(HERE + "../taylor-page-3/index.html").read()
a = t.index("const D = ") + len("const D = "); _, n = json.JSONDecoder().raw_decode(t[a:])
t = t[:a] + json.dumps(D, ensure_ascii=False) + t[a + n:]
t = t.replace("round3/", "r7why/").replace("Bekker ticks — round 3", "Bekker ticks — why A")
css = ".mk.A{color:var(--a);background:var(--abg)}.mk.B{color:var(--b);background:var(--bbg)}"
assert css in t
t = t.replace(css, css + "\n.mk{font-size:17px;vertical-align:baseline;padding:4px 8px 3px;border-width:2px}"
              ".mk.A + .w{background:var(--abg);color:var(--a);font-weight:600;padding:1px 3px;border-radius:3px}"
              ".mk.B + .w{background:var(--bbg);color:var(--b);font-weight:600;padding:1px 3px;border-radius:3px}"
              "\n.why{display:block;width:100%;box-sizing:border-box;min-height:5.5em;margin-top:12px;padding:10px;"
              "font:17px/1.4 inherit;font-family:inherit;color:var(--ink);background:var(--bg);border:1px solid var(--line);"
              "border-radius:6px;resize:vertical}.whys{font:13px/1.2 sans-serif;color:var(--mut);min-height:1.2em;margin-top:4px}", 1)
# a note box under each card's buttons
old = '<div class="saved" aria-live="polite"></div></div>`).join(\'\');'
assert t.count(old) == 1
t = t.replace(old, '<div class="saved" aria-live="polite"></div><textarea class="why" aria-label="Note" '
              'placeholder="Why"></textarea><div class="whys" aria-live="polite"></div></div>`).join(\'\');', 1)
# save notes as typed (debounced), load them with the choices
old = "cs.addEventListener('click', async e => {"
assert t.count(old) == 1
t = t.replace(old, """const tm = {};
const saveWhy = async (box) => { const qid = box.dataset.q, ta = box.querySelector('.why'), st = box.querySelector('.whys');
  if (!db) { st.textContent = 'Not saved: sign in on claude.ai to save.'; return; }
  try { await db.doc('r7why-notes/' + qid).set({ note: ta.value, at: new Date().toISOString() }); st.textContent = 'Note saved.'; }
  catch { st.textContent = 'Could not save the note.'; } };
cs.addEventListener('input', e => { const ta = e.target.closest('.why'); if (!ta) return; const box = ta.closest('.case');
  box.querySelector('.whys').textContent = ''; clearTimeout(tm[box.dataset.q]); tm[box.dataset.q] = setTimeout(() => saveWhy(box), 800); });
cs.addEventListener('focusout', e => { const ta = e.target.closest('.why'); if (!ta) return; const box = ta.closest('.case');
  clearTimeout(tm[box.dataset.q]); saveWhy(box); });
""" + old, 1)
old = "    try { const d = await db.doc('r7why/' + c.id).get();"
assert t.count(old) == 1
t = t.replace(old, "    try { const d = await db.doc('r7why-notes/' + c.id).get(); const v = d && (d.data ? d.data() : d); "
              "if (v && v.note) cs.querySelector(`[data-q=\"${c.id}\"] .why`).value = v.note; } catch {}\n" + old, 1)
for must in ["r7why/", "r7why-notes/", 'class="why"', ">Both fine</button>"]: assert must in t, must
assert "round3" not in t
t = t.replace("<title>Bekker ticks — why A</title>", "<title>Bekker ticks — why A</title>\n<meta name=\"claude:search\" "
              "content=\"Four ruling cards, each a Greek line with its English translation in wide context and two marked "
              "spots where the line might begin, with a box for a note on the choice. Bekker line placements in English "
              "translations of Aristotle.\">", 1)
os.makedirs(HERE + "r7why", exist_ok=True)
open(HERE + "r7why/index.html", "w").write(t)

src = open(HERE + "../rules-pilot/lookup.py", encoding="utf-8").read()            # tap-to-define data
src = src.replace('HERE=os.path.dirname(os.path.abspath(__file__))+"/"', f'HERE={HERE + "r7why/"!r}', 1)
src = src.replace('WORK={"ENross":"EN","ENostwald":"EN"}', 'WORK={"ENross":"EN","ENostwald":"EN","NE":"EN"}', 1)
assert "r7why/" in src and '"NE":"EN"' in src
exec(compile(src, "lookup.py", "exec"), {"__name__": "__main__", "__file__": HERE + "../rules-pilot/lookup.py"})
