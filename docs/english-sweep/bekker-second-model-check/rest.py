"""The second readings of the disputed numbers, set against every earlier one: python3 -I rest.py OUT READ [--show R7|vote|late]
Pool: every number in dispute (draw.py), with Mete 389b10, the one agreed number that both later readers went against, read now in set-p (the audits' model) and set-q (the second model), or earlier in fresh/, second/ and again/. Classes:
  holds     no more than one of the two new readings is over two words from the audit's word
  count     both are, and the audit's rule or a new reading's is R7: the count settles it, by hand, in counts.json
  vote      both are, and no R7 is in play: it moves if another place has more of all the readings, old and new, than the audit's
  waits     the audit's rule, or the rule of the new place, is R4, R5 or an R6 short opener: these turn on John's answers, so both words are only recorded"""
import collections, glob, json, os, re, sys
O, D = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__)); K = {k: v for f in ('key.json', 'key-d.json', 'key-r.json') for k, v in json.load(open(f'{O}/{f}')).items() if (v['disputed'] or k == 'Mete 389b10') and not v['top']}; OLD = json.load(open(f'{O}/old.json'))
def load(pat):
    out = {}
    for f in glob.glob(f'{D}/{pat}'): out.update({(x['n'] if ' ' in x['n'] else f"{os.path.basename(f).split('.')[0].split('-')[0]} {x['n']}"): x for x in json.load(open(f))})
    return out
P, Q = {**load('fresh/f-*.json'), **load('set-p/r-*.json')}, {**load('second/*.json'), **load('set-q/r-*.json')}; Q2 = load('again/f-*.json'); near = lambda a, b: abs(a - b) <= 2; best = lambda x: (x.get('objection') or {}).get('i')
def classify(k):
    i, p, q = K[k]['i'], P.get(k), Q.get(k)
    if q and near(q['i'], i) or p and near(p['i'], i): return 'holds'      # in the first draws, a number where the second model gave the audit's word mostly had no fresh reader
    if not q or not p: return 'not read yet'
    if {'R4', 'R5'} & {K[k]['rule'], p['rule'], q['rule']}: return 'waits'
    if 'R7' in (K[k]['rule'], p['rule'], q['rule']): return 'count'
    return 'vote'
def votes(k):
    """all readings, by place (within two words): the old, then the new"""
    ws = [a[1] for a in OLD[k]] + [x['i'] for x in (P.get(k), Q.get(k), Q2.get(k)) if x]; places = []
    for w in ws:
        if not any(near(w, z) for z in places): places.append(w)
    return ws, {z: sum(near(w, z) for w in ws) for z in places}
if __name__ == '__main__':
    C = {k: classify(k) for k in K}; print(collections.Counter(C.values()))
    for c in ('count', 'vote', 'waits'):
        if '--show' in sys.argv and sys.argv[-1] != c: continue
        for k in [k for k in K if C[k] == c]:
            ws, pl = votes(k); u = K[k]['block'].split('\n'); print(f"\n=== {k}  audit {K[k]['rule']} {K[k]['i']} | p {P[k]['rule']} {P[k]['i']} | q {Q[k]['rule']} {Q[k]['i']} | readings {ws}\n   p: {P[k]['why']}\n   q: {Q[k]['why']}"); lo, hi = min(K[k]['i'], P[k]['i'], Q[k]['i']) - 22, max(K[k]['i'], P[k]['i'], Q[k]['i']) + 26; g = [n for n, l in enumerate(u) if l.startswith('* ')][0]; print('\n'.join('   ' + l for l in u[max(2, g - 2):g + 3])); e = ' ¶ '.join(l for l in u[g + 1:] if l.strip() and not re.match(r'  \d+[ab]\d+|Sentence count', l)); m = [(int(x), a) for a, x in ((z.start(), e[z.start() + 1:z.end() - 1]) for z in re.finditer('‹[0-9]+›', e))]; a = [p_ for n, p_ in m if n <= max(lo, m[0][0])][-1]; b = next((p_ for n, p_ in m if n > hi), len(e)); print('   ' + e[a:b])
