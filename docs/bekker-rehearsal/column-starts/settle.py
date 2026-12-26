"""Settle the column starts and write places.yaml (read by apply.py) and settled.json.
usage: settle.py WORKDIR(sorted.json, key.json) ANSWERS [--third OUT]
Two readers within two words settle a number. Where they differ a third reads it, and two of the three within two words carry it. Where R7 is at issue the third
gives the written count, and a tie leaves the number on the line's own first word, which is what "stays" means. If all three differ, or the line has no
English, the file's place stays and the number is John's. No number may cross or meet a neighbour. --third writes one more blind packet a file from the disputed."""
import random, subprocess
from collections import Counter
from common import *
work, answers = Path(sys.argv[1]), Path(sys.argv[2])
rows = json.loads((work / 'sorted.json').read_text(encoding='utf-8'))
k = json.loads((work / 'key.json').read_text(encoding='utf-8'))
by = {(v['dir'], v['n']): q for q, v in k['key'].items()}
got = {}
for p in sorted(answers.glob('*.json')):
    for a in json.loads(p.read_text(encoding='utf-8')):
        got.setdefault(a['n'], {})[p.stem.split('-')[1]] = a
doc, files = A.load_config(vi2=True)
F = {f['dir']: f for f in files}
near = lambda x, y: abs(x['i'] - y['i']) <= 2
differ = []
KEEP = {('apr-jenkinson', '55b1'): "one word off the readings: there the column break would cut the phrase that places 55a40, and the build would find it elsewhere"}
for r in rows:
    if r['how'] != 'to read':
        if r['how'] == 'readers and script agree' and r['by'] in ('R4', 'R5'):
            r['fixed_by'] = r['by']                # the script's rule, now that R3 is gone
        continue
    q = by.get((r['dir'], r['n']))
    v = got.get(q, {})
    lo = k['key'][q]['lo'] if q else 0
    r['q'] = q
    r['readings'] = {x: [lo + a['i'], a['rule'], a['why'], bool(a['free']), a['objection'] and [lo + a['objection']['i'], a['objection']['why']]] for x, a in v.items()}
    if 'a' not in v or 'b' not in v:
        r['how'], r['to'] = 'unread', r['file']
        continue
    pair = None
    if near(v['a'], v['b']):
        pair, r['how'] = ('a', 'b'), 'two readers agree'
    else:
        differ.append(q)
        if 'c' in v:
            pair = next(((x, 'c') for x in ('a', 'b') if near(v[x], v['c'])), None)
            r['how'] = 'third reader' if pair else 'John: three places'
        else:
            r['how'] = 'waiting for a third'
    if pair and all('not translated' in v[x]['why'] for x in pair):
        pair, r['how'] = None, 'no English: stays'
    if not pair:
        r['to'] = r['file']
        continue
    # of two words within reach the one the script also names, else the first reader's (the third's, where there was one)
    lead = 'c' if 'c' in pair else 'a'
    r['to'] = next((lo + v[x]['i'] for x in pair if lo + v[x]['i'] == r['script']), lo + v[lead]['i'])
    r['fixed_by'] = v[lead]['rule']
    if (r['dir'], r['n']) in KEEP:
        r['to'], r['note'] = r['file'], KEEP[r['dir'], r['n']]
    if r['fixed_by'] in ('R4', 'R5'):
        better = [lo + v[x]['objection']['i'] for x in v if v[x]['objection']] + [lo + v[x]['i'] for x in v if x not in pair]
        if better and abs(better[0] - r['to']) > 2:
            r['other'] = better[0]
if '--third' in sys.argv:
    out = Path(sys.argv[sys.argv.index('--third') + 1])
    text = '\n'.join(p.read_text(encoding='utf-8') for p in sorted((work / 'packets').glob('??.md')))
    block = {m[1]: m[0] for m in re.finditer(r'## (Q\d+).*?(?=\n## Q|\Z)', text, re.S)}
    random.Random(7).shuffle(differ)
    for j in range(0, len(differ), 60):
        (out / f't{j // 60 + 1}.md').write_text('\n'.join(block[q] + '\n' for q in differ[j:j + 60]), encoding='utf-8')
    print(len(differ), 'for a third reader')
    sys.exit()

T, places, notes = {}, {}, []
for d in dict.fromkeys(r['dir'] for r in rows):
    t = Text(F[d], doc)
    mine = {r['n']: r for r in rows if r['dir'] == d}
    spot = {n: t.settled(n) for n, r in t.result.items() if not r.get('dropped')}
    order = list(spot)
    now = dict(spot)
    for n, r in mine.items():
        now[n] = r['to']
    again = True
    while again:                                   # a neighbour in the way: the number stays, and is John's
        again = False
        for j, n in enumerate(order):
            if n not in mine or now[n] == spot[n]:
                continue
            for m in order[max(0, j - 3):j] + order[j + 1:j + 4]:
                if spot[m] is None or spot[n] is None or (spot[m] < spot[n]) == (now[m] < now[n]) and now[m] != now[n]:
                    continue
                notes.append(f"{d} {n}: would cross or meet {m}; stays")
                now[n], mine[n]['to'], again = spot[n], spot[n], True
                mine[n]['how'] = "John's tap, blocked" if 'tap' in mine[n]['how'] else 'John: neighbour in the way'
                break
    for n, r in mine.items():
        r['words'], r['were'] = t.say(r['to'], 6), t.say(r['file'], 6)
        if 'other' in r:
            r['other_words'] = t.say(r['other'], 6)
            r['places'] = [[*t.at[x][0], t.at[x][1]] for x in (r['to'], r['other'])]
        if r['to'] != r['file']:
            p, early = A.phrase_at(t.prose, *t.at[r['to']], False)
            if p is None or early:
                p, early = A.phrase_at(t.prose, *t.at[r['to']], True)
            if p is None or early or len(A.places(t.prose, p)) != 1:
                notes.append(f'{d} {n}: no phrase of its own at {r["words"]!r}; stays')
                r['to'], r['how'] = r['file'], 'John: no phrase'
                continue
            places.setdefault(d, {})[n] = p
(HERE / 'settled.json').write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]\n', encoding='utf-8')
(HERE / 'places.yaml').write_text("# Column starts settled without R3 (John, 2026-12-24), each on the first words of its phrase in the text before the English repairs. Read by apply.py.\nplaces:\n"
    + ''.join(f'  {d}:\n' + ''.join(f'    {n}: {json.dumps(p, ensure_ascii=False)}\n' for n, p in v.items()) for d, v in places.items()), encoding='utf-8')
print(*notes, sep='\n')
print(len(rows), 'column starts;', sum(map(len, places.values())), 'move')
for h, c in Counter(r['how'] for r in rows).most_common():
    print(f'  {h}: {c}, of them moving {sum(r["how"] == h and r["to"] != r["file"] for r in rows)}, over two words {sum(r["how"] == h and abs(r["to"] - r["file"]) > 2 for r in rows)}')
print('fixed by R4 or R5:', Counter(r['fixed_by'] for r in rows if r.get('fixed_by') in ('R4', 'R5')), 'with a second word', sum('other' in r for r in rows))
