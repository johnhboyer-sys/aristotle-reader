"""python3 check2.py bookN.json out-N.json greek.txt [context.json] : prints OK or every problem. context.json: nodes from other books that this book's top parts hang under."""
import json, re, sys, unicodedata
nfc = lambda s: unicodedata.normalize('NFC', s)
flat = lambda s: re.sub(r'\s+', ' ', nfc(s)).strip()
P = {p['n']: p for p in json.load(open(sys.argv[1]))}
out = json.load(open(sys.argv[2]))
G = {}
order = []
for line in open(sys.argv[3], encoding='utf-8'):
    if not line.strip(): continue
    loc, txt = line.rstrip('\n').split('  ', 1)
    G.setdefault(loc, []).append(flat(txt)); order.append(loc)   # the site's lineation uses a few labels twice (434a30, 416b25, ...): keep every line
pos = {}
for i, l in enumerate(order): pos.setdefault(l, i)
bad, seen = [], {}
if len(sys.argv) > 4:
    for c in json.load(open(sys.argv[4])): seen[c['id']] = c
kids = {}
for i, n in enumerate(out):
    t = n.get('id', f'#{i}')
    for k in ('id', 'en', 'la', 'said', 'first', 'from', 'greek', 'lectio'):
        if n.get(k) in (None, ''): bad.append(f'{t}: no {k}')
    if t in seen: bad.append(f'{t}: id used twice')
    par = n.get('parent')
    if i == 0 and par is not None and par not in seen: bad.append(f'{t}: the first node must be the root (parent null)')
    if i > 0 and par not in seen: bad.append(f'{t}: parent {par} missing or later')
    seen[t] = n
    p = P.get(n.get('said'))
    if not p: bad.append(f'{t}: said {n.get("said")} not a paragraph of this book'); continue
    if n.get('la') and flat(n['la']) not in flat(p['la']): bad.append(f'{t}: la not found in n. {n["said"]}: "{n["la"][:50]}"')
    if n.get('ibi') and flat(n['ibi']) not in flat(p['la']): bad.append(f'{t}: ibi not found in n. {n["said"]}: "{n["ibi"]}"')
    if n.get('first') not in P: bad.append(f'{t}: first {n.get("first")} not a paragraph of this book')
    elif n['said'] > n['first']: bad.append(f'{t}: said {n["said"]} after first {n["first"]}')
    elif P[n['first']]['lectio'] != n.get('lectio'): bad.append(f'{t}: lectio {n.get("lectio")} but n. {n["first"]} is in lectio {P[n["first"]]["lectio"]}')
    if n.get('from') not in pos: bad.append(f'{t}: from {n.get("from")} not a line in greek.txt'); continue
    if n.get('greek') and not any(flat(n['greek']) in g for g in G[n['from']]): bad.append(f'{t}: greek "{n["greek"][:30]}" not on line {n["from"]}')
    if par in seen:
        pp = seen[par]
        if pp.get('from') in pos and pos[n['from']] < pos[pp['from']]: bad.append(f'{t}: starts at {n["from"]}, before its parent {par} at {pp["from"]}')
        prev = kids.get(par)
        if prev:
            if pos[n['from']] < pos[prev['from']]: bad.append(f'{t}: starts at {n["from"]}, before its elder sibling {prev["id"]} at {prev["from"]}')
            if n['first'] < prev['first']: bad.append(f'{t}: first n. {n["first"]} before its elder sibling {prev["id"]} (n. {prev["first"]})')
        kids[par] = n
print('OK' if not bad else '\n'.join(bad))
print(f'{len(out)} nodes', file=sys.stderr)
