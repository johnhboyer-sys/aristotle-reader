"""What the two later readings say of each disputed number: python3 -I weigh.py READ OUT      -> OUT/weigh.json and a summary
holds    at least one later reader gives the file's word (within two words)
count    neither does, and R7 is in play (the file's rule, or either later reader's): the words must be counted (counts.json)
votes    neither does, no R7: the number moves only if another place has more of all the readings, old and new, than the file's place
An objection to a rule's word is not a vote; a number where R4 or R5 is in play is weighed the same way, and both words are listed."""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from pool import WORKS, readings, where
R, O = sys.argv[1:3]; out = []; tot = collections.Counter(); by = {}
near = lambda a, b: abs(a - b) <= 2
for w in WORKS:
    V = readings(w); res = {r['n']: r for r in json.load(open(where(w)))}; C = json.load(open(f'{R}/{w}/chapters.json'))['chapters']
    for n, v in V.items():
        q = next((x for s, m, x in v if re.match(rf'q{w}-', s)), None); f = next((x for s, m, x in v if re.match(rf'f{w}-', s)), None)
        if not q or not f: continue
        r = res[n]; i = r['i']; every = [x['i'] for s, m, x in v]; at = lambda z: sum(near(z, k) for k in every)
        if near(q['i'], i) or near(f['i'], i): c = 'holds'
        elif 'R7' in (r['rule'], q['rule'], f['rule']): c = 'count'
        else: c = 'votes'
        z = max({k for k in every if not near(k, i)}, key=lambda k: (at(k), every.count(k)), default=None); say = lambda k: ' '.join(C[r['chapter']]['words'][k:k + 8])
        e = dict(work=w, n=n, chapter=r['chapter'], verdict=c, i=i, rule=r['rule'], words=say(i), at=at(i), readings=[[s, x['i'], x['rule']] for s, m, x in v], second=q, fresh=f, greek=r['greek'])
        if z is not None: e.update(other=z, other_words=say(z), other_at=at(z))
        if c == 'votes': e['verdict'] = 'votes: move' if at(z) > at(i) else 'votes: stay'
        out.append(e); tot[e['verdict']] += 1; by.setdefault(w, collections.Counter())[e['verdict']] += 1
json.dump(out, open(f'{O}/weigh.json', 'w'), ensure_ascii=False, indent=0); print(len(out), dict(tot)); [print(w, dict(c)) for w, c in by.items()]
