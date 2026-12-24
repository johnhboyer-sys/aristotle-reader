"""Which settled numbers rest on too few readings: python3 -I votes.py AUD RESULT.json [--pattern]      writes AUD/weak.json {number: [every reading so far]}
A number that a deciding reader settled is weak when fewer than three readings stand within two words of the settled place (a blind reader's objection counts as his reading
where the number was set against R3). --pattern adds the numbers of again.json that have not been read again (Ellis)."""
import glob, json, os, sys
A, RF = sys.argv[1:3]; R = json.load(open(RF)); Y = {}
for f in sorted(glob.glob(f'{A}/answers/[btrq]*.json')):
    for x in json.load(open(f)): Y.setdefault(x['n'], []).append((os.path.basename(f)[:-5], x))
P = set(json.load(open(f'{A}/again.json'))) if '--pattern' in sys.argv else set(); out = {}; n3 = 0
for r in R:
    if r['how'] in ('two', 'both readers against R3', 'order', 'moved line', 'unsettled', 'no English', 'open R3', 'John', 'column and chapter open together', 'again') or 'chapter break' in r['how']:
        if not (r['n'] in P and r['how'] == 'two'): continue
    v = []
    for f, x in Y[r['n']]:
        o = x.get('objection') or x.get('better'); v.append(o['i'] if o and ('read' in r['rule'] or 'opening' in r['how']) and abs(o['i'] - r['i']) <= 2 else x['i'])
    k = sum(abs(i - r['i']) <= 2 for i in v); n3 += k >= 3
    if k < 3: out[r['n']] = v
json.dump(out, open(f'{A}/weak.json', 'w')); print(len(out), 'weak;', n3, 'decided ones with three readings already;', 'by votes', {k: sum(sum(abs(i - next(r['i'] for r in R if r['n'] == n)) <= 2 for i in v) == k for n, v in out.items()) for k in (0, 1, 2)})
