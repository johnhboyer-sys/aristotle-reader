"""Pilot 2: Physics lines where the live tick falls outside the Haiku window (±2 words). Built from build.py.
Build the Haiku-target pilot page: natural philosophy lines, the Haiku window shaded, John taps the line start.
Writes index.html (then run lookup.py) and key.json (window, live tick, per case)."""
import json, re, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hk
HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
SPEC = [("Phys", "Hardie", 30)]
R3 = set(json.load(open(HERE + "../taylor-page-3/answer-key.json"))) | set(json.load(open(HERE + "key.json")))
rnd = random.Random(20261211)
D, KEY = [], {}
for work, tr, n in SPEC:
    pool = []
    for bk in hk.load(work):
        wn = hk.windows(bk); tk = hk.ticks(bk)
        greek = []
        for s in bk["B"]["segments"]:
            for g in s["greek"]:
                if isinstance(g.get("n"), int): greek.append((s["column"], g["n"], g["text"]))
        gi = {(c, l): i for i, (c, l, _) in enumerate(greek)}
        for k, (si, off) in tk.items():
            cid = f"{work}-{k[0]}{k[1]}"
            if k not in wn or k not in gi or cid in R3: continue
            v = wn[k]; W = bk["words"][v["ch"]]
            tw = next((i for i, (s, o, w) in enumerate(W) if s == si and o >= off), None)
            if tw is None or v["lo"] < 30 or v["hi"] + 40 > len(W): continue
            if v["lo"] - 2 <= tw <= v["hi"] + 2: continue   # agreement: not a pilot-2 case
            pool.append((cid, bk, k, v, W, tw, greek, gi[k]))
    rnd.shuffle(pool)
    for cid, bk, k, v, W, tw, greek, i in pool[:n]:
        st, en = v["lo"] - 40, v["hi"] + 40
        ctx = lambda a, b: [{"n": str(greek[j][1]) if greek[j][0] == k[0] else f"{greek[j][0]}{greek[j][1]}", "t": greek[j][2]} for j in range(max(0, a), min(len(greek), b))]
        D.append(dict(id=cid, tr=f"{work}/{tr}", ln=str(k[1]), greek=greek[i][2], prev=greek[i-1][2], next=greek[i+1][2],
                      before=ctx(i - 3, i), after=ctx(i + 1, i + 4),
                      en=[[W[j][2], int(v["lo"] <= j <= v["hi"]), int(j == tw)] for j in range(st, en)]))
        KEY[cid] = dict(work=work, tr=tr, first=st, lo=v["lo"] - st, hi=v["hi"] - st, tok0=v["tok0"], live=tw - st)
rnd.shuffle(D)
t = open(HERE + "../taylor-page-3/index.html").read()
t = re.sub(r"const D = \[.*?\];\n", lambda m: "const D = " + json.dumps(D, ensure_ascii=False).replace("\\", "\\\\") + ";\n", t, count=1, flags=re.S)
t = t.replace("round3/", "haikupilot2/").replace("Bekker ticks — round 3", "Haiku target — Physics disagreements")
# English: shaded window, every word tappable, no buttons
old_en = re.search(r'<div class="en">.*?</div>\n<div class="opts">.*?</div>\n', t, re.S).group(0)
t = t.replace(old_en, '<div class="en">… ${c.en.map(([w, s, k], i) => (k ? \'<span class="mk A">tick</span> \' : \'\') + `<span class="w${s ? \' tg\' : \'\'}" data-w="${i}">${esc(w)}</span>`).join(\' \')} …</div>\n')
t = t.replace("cs.innerHTML = D.map(c => `<div class=\"case\"", "cs.innerHTML = D.map(c => `<div class=\"case pick\"")
t = t.replace(".case.pick .en{outline:2px dashed var(--red);outline-offset:6px;border-radius:6px}", ".w.tg{background:var(--abg);box-shadow:0 0 0 2px var(--abg)}.w.tg.start{background:var(--red);color:var(--bg);box-shadow:none}")
t = re.sub(r"const cnt = .*?\n", "const cnt = () => { document.getElementById('count').textContent = cs.querySelectorAll('.w.start').length + ' / ' + D.length; };\n", t, count=1)
t = re.sub(r"const show = .*?\n", "const show = (qid, w, msg) => { const box = cs.querySelector(`[data-q=\"${qid}\"]`); box.querySelectorAll('.w.start').forEach(x => x.classList.remove('start')); box.querySelector(`.w[data-w=\"${w}\"]`)?.classList.add('start'); box.querySelector('.saved').textContent = msg; cnt(); };\n", t, count=1)
t = re.sub(r"const save = .*?\n", "const save = async (qid, rec, msg) => { if (!db) { cs.querySelector(`[data-q=\"${qid}\"] .saved`).textContent = 'Not saved: sign in on claude.ai to save.'; return; } try { await db.doc('haikupilot2/' + qid).set({ ...rec, at: new Date().toISOString() }); show(qid, rec.word, msg); } catch { cs.querySelector(`[data-q=\"${qid}\"] .saved`).textContent = 'Could not save. Tap again.'; } };\n", t, count=1)
t = re.sub(r"  const wd = e.target.closest\('.case.pick .w'\);\n.*?\n  save\(qid, \{ choice: k \}, 'Saved.'\);\n",
           "  const wd = e.target.closest('.case .w'); if (!wd) return;\n  save(wd.closest('.case').dataset.q, { word: +wd.dataset.w, text: wd.textContent }, 'Saved: “' + wd.textContent + '”.');\n", t, count=1, flags=re.S)
t = re.sub(r"if \(v && v.choice\) show\(.*?\);", "if (v && v.word != null) show(c.id, v.word, 'Saved: “' + v.text + '”.');", t, count=1)
t = re.sub(r"const LX = .*?;\n(?=/\*GW-JS\*/)", "", t, flags=re.S)
for must in ["mk A", "haikupilot2/", "w.tg", "c.en.map", "case pick", "v.word != null"]: assert must in t, must
assert "round3" not in t and "data-k" not in t
os.makedirs(HERE + "p2", exist_ok=True)
open(HERE + "p2/index.html", "w").write(t)
json.dump(KEY, open(HERE + "p2/key.json", "w"), indent=1)
print(len(D), "cases")
