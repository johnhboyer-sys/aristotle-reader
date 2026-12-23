"""The reread numbers that are still apart or unsettled, for one deciding reader: python3 -I again3.py OUT AUDIT -> packets/r9.md (blocks of again.py with both reasons)"""
import glob, json, re, sys
O, A = sys.argv[1:3]; G = {}; B = {}
for f in glob.glob(f'{A}/answers/r[1-8]-[ab].json'): G.setdefault(f[-6], {}).update({x['n']: x for x in json.load(open(f))})
for f in glob.glob(f'{A}/packets/r[1-8].md'):
    for b in re.split(r'(?m)^(?=## )', open(f).read()):
        if b.strip(): B[b.split()[1]] = b.rstrip()
ns = [n for n in json.load(open(f'{O}/again.json')) if abs(G['a'][n]['i'] - G['b'][n]['i']) > 2 or not (G['a'][n]['settled'] and G['b'][n]['settled'])]
say = lambda x: f"- {x['i']} “{x['w']}” ({x['rule']}): {x['why']}" + (f" Other word: {x['better']['i']} “{x['better']['w']}”." if x.get('better') else '')
open(f'{A}/packets/r9.md', 'w').write('\n\n'.join(B[n] + '\n\nTwo readers said:\n' + say(G['a'][n]) + '\n' + say(G['b'][n]) for n in ns)); json.dump(ns, open(f'{A}/packets/r9.json', 'w')); print(len(ns), ns)
