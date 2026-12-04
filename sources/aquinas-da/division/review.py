"""python3 review.py N  -> review-N-k.txt files of ~40 parts each, for a static read."""
import json, re, sys
N = sys.argv[1]
P = {p['n']: p for p in json.load(open(f'book{N}.json'))}
o = json.load(open(f'out-{N}.json'))
G, order = {}, []
for line in open('greek.txt', encoding='utf-8'):
    if line.strip(): l, t = line.rstrip('\n').split('  ', 1); G[l] = (G[l] + ' ‖ ' + t) if l in G else t; order.append(l)
idx = {l: i for i, l in enumerate(order)}
byid = {n['id']: n for n in o}
def ctx(n):
    t = re.sub(r'\s+', ' ', P[n['said']]['la']); i = t.find(re.sub(r'\s+', ' ', n['la']))
    return t[max(0, i - 250): i + len(n['la']) + 250]
chunks = [o[i:i + 40] for i in range(0, len(o), 40)]
for k, ch in enumerate(chunks, 1):
    out = []
    for n in ch:
        par = byid.get(n.get('parent'))
        i = idx[n['from']]
        out.append(f"=== {n['id']}  \"{n['en']}\"  (part of {par['id'] + ' ' + repr(par['en']) if par else 'none: root'})\n"
                   f"ANNOUNCED in n. {n['said']}: «{n['la']}»\n  context: …{ctx(n)}…\n"
                   f"IBI (Aquinas's cue to Aristotle's Latin): {n.get('ibi') or '—'}\n"
                   f"COMMENTARY BEGINS: n. {n['first']} (lectio {n['lectio']}): {P[n['first']]['la'][:220]}…\n"
                   f"ARISTOTLE BEGINS at {n['from']} with «{n['greek']}»; lines: " + ' | '.join(f"{order[j]} {G[order[j]]}" for j in range(max(0, i - 1), min(len(order), i + 2))) + "\n")
    open(f'review-{N}-{k}.txt', 'w').write('\n'.join(out))
    print(f'review-{N}-{k}.txt', len(ch))
