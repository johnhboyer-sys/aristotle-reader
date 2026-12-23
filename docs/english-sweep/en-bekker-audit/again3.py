"""The reread numbers still apart, for one deciding reader: python3 -I again3.py OUT READ PREFIX -> packets/PREFIXx.md (the blocks of again.py with both rereaders' counts)"""
import json, re, sys
O, RD, PX = sys.argv[1:4]; A, B = ({y['n']: y for y in json.load(open(f'{RD}/answers/{PX}w-{x}.json'))} for x in 'ab'); want = json.load(open(f'{RD}/packets/{PX}w.json')); C = json.load(open(f'{RD}/words/{PX}w.json'))
P = {b.split()[1]: b.rstrip() for b in re.split(r'(?m)^(?=## )', open(f'{RD}/packets/{PX}w.md').read()) if b.strip()}
ns = [(n, k) for n, k in want if abs(A[n]['i'] - B[n]['i']) > 2]; say = lambda x: f"- {x['i']} “{x['w']}”: {x['why']}" + (f" Other word: {x['better']['i']} “{x['better']['w']}”." if x.get('better') else '')
open(f'{RD}/packets/{PX}x.md', 'w').write('\n\n'.join(P[n] + '\n\nTwo readers counted:\n' + '\n'.join(sorted((say(A[n]), say(B[n])))) for n, _ in ns)); json.dump(ns, open(f'{RD}/packets/{PX}x.json', 'w')); json.dump({k: C[k] for _, k in ns}, open(f'{RD}/words/{PX}x.json', 'w')); print(PX, len(ns), [n for n, _ in ns])
