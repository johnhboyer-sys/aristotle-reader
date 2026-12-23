"""Put the audited Bekker numbers into Smith's De anima (repo root, the pipeline's python):

    python docs/english-sweep/da-smith/bekker-audit/apply_audit.py

Writes sources/da-smith/anchors.yaml from result.json, with John's picks from johns-answers.json where he has made them
({number: {choice, i, word}}, the shape the review page saves), and moves the same numbers in alignment-results/smith.
Running it twice changes nothing the second time."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, 'pipeline')
from aristotle_pipeline import stage1_archive
HERE = Path(__file__).parent; WRE = re.compile(r"[A-Za-z’'-]+")
P = {f'{b}:{c}': t for (b, c), t in stage1_archive._load_prose({'dir': 'da-smith', 'books': 3, 'chapter_marker': 'part'}).items()}
R = json.load(open(HERE / 'result.json', encoding='utf-8')); J = HERE / 'johns-answers.json'; J = json.load(open(J, encoding='utf-8')) if J.exists() else {}
assert set(J) <= {r['n'] for r in R}, 'an answer for a number that is not here'
pos = {k: [m.start() for m in WRE.finditer(t)] for k, t in P.items()}; out, at, last = [], {}, None
for r in R:
    k = r['chapter'].replace('.', ':'); t = P[k]; i = r['i']
    if r['n'] in J:
        i = J[r['n']]['i']; w = J[r['n']]['word'].split()[0]; assert WRE.search(w).group() == WRE.match(t, pos[k][i]).group(), (r['n'], w)
    assert not last or last[0] != k or last[1] < i, f"{r['n']} runs back"; last = k, i; o = pos[k][i]
    while o and t[o - 1] in '(\'"‘“[': o -= 1
    w = t[o:].split()
    for m in range(8, 40):
        s = ' '.join(w[:m]); rx = re.compile(r'\s+'.join(re.escape(x) for x in s.split())); hits = [(q, h.start()) for q, x in P.items() for h in rx.finditer(x)]
        if len(hits) == 1 or m >= len(w): break
    assert hits == [(k, o)], (r['n'], s, hits); at[r['n']] = k, o; out.append(f'- bekker: "{r["n"]}"\n  at: {json.dumps(s, ensure_ascii=False)}\n')
Path('sources/da-smith/anchors.yaml').write_text(''.join(out), encoding='utf-8')
G = Path('alignment-results/smith/DA_smith_gloss_map.json'); raw = G.read_text(encoding='utf-8'); gm = json.loads(raw); assert json.dumps(gm, indent=1, ensure_ascii=True) == raw; moved = 0
for ch, ent in gm.items():
    an = ent['anchors']; fixed = []
    for i, a in enumerate(an):
        if a['citation'] in at:
            k, o = at[a['citation']]; assert k == ch, (a['citation'], k, ch); moved += a['offset'] != o; a['offset'] = o; fixed.append(i)
        elif i == 0: fixed.append(i)                                    # a chapter opens where it opens
    ends = [(i, an[i]['offset']) for i in fixed] + [(len(an), len(P[ch]))]
    for (i, x), (j, y) in zip(ends, ends[1:]):                         # the lines between are estimates: spread them again
        for h in range(i + 1, j): an[h]['offset'] = max(an[h - 1]['offset'], P[ch].rfind(' ', 0, round(x + (y - x) * (h - i) / (j - i))) + 1)
    assert all(p['offset'] <= q['offset'] for p, q in zip(an, an[1:])), ch
G.write_text(json.dumps(gm, indent=1, ensure_ascii=True), encoding='utf-8')
for p in sorted(Path('alignment-results/smith/maps/DA').glob('book-*.json')):
    r = p.read_text(encoding='utf-8'); d = json.loads(r); fit = next((i, e) for i in (None, 1, 2) for e in (True, False) if json.dumps(d, indent=i, ensure_ascii=e) == r.rstrip('\n'))
    p.write_text(json.dumps({c: gm[c] for c in d}, indent=fit[0], ensure_ascii=fit[1]) + r[len(r.rstrip('\n')):], encoding='utf-8')
print(len(out), 'numbers;', len(J), 'by John’s own pick;', moved, 'moved in the gloss map')
