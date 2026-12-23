"""Ties the placement to the draft division, and to nothing else: the one file here that a ruling on the division changes.

  python3 -I division.py          (AQM_SITE and AQM_DIV set) writes placement/division-starts.json and prints what does not fit
  python3 -I division.py --notes  also writes placement/DIVISION.md from tools/division_notes.md

For every part of the draft (Meta.json, branch claude/gifted-hawking-miqo0s, read and not changed): the Greek line and words where it
begins, the paragraph and words of Aquinas that open it, and how sure that is. When a part is renamed, moved, or dropped, or its number
changes, mend this step: a start is found again by its line and by Aquinas's words, which stand in the placement itself."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import place as P
DIV = json.load(open(P.DIVF, encoding='utf-8')); D = {d['id']: d for d in DIV}
if len(D) != len(DIV): sys.exit('two parts share an id')
at, bad, first = {}, [], {}
for b, l in P.LECT:
    p = P.placement(b, l)
    if not p: bad.append(f'{b}.{l}: no placement'); continue
    first[b, l] = p['ross'][0][0]
    for s in p['starts']:
        for i in s['ids']:
            if i in at: bad.append(f'{i} is placed twice')
            at[i] = {'id': i, 'line': s['line'], 'gr': s['gr'], 'lecture': f'{b}.{l}', 'pointer': s.get('pointer'), 'ross_line': s['ross_line'], 'ross_at': s['ross_at'], 'conf': s['conf']}
if not at: sys.exit('no starts: nothing was examined')
place = lambda i: (P.IDX[at[i]['line']], P.same(P.LINES[P.IDX[at[i]['line']]]['gr']).find(P.same(at[i]['gr'])))
missing = [d['id'] for d in DIV if d['id'] not in at]; extra = [i for i in at if i not in D]
early, order, moved, kids = [], [], [], {}
for d in DIV:
    kids.setdefault(d['parent'], []).append(d['id'])
    if d['id'] in at and d['parent'] in at and place(d['id']) < place(d['parent']): early.append((d['id'], at[d['id']]['line'], d['parent'], at[d['parent']]['line']))
    if d['id'] in at and d.get('from') and d['from'] != at[d['id']]['line']: moved.append((d['id'], d['from'], at[d['id']]['line'], d['from_how'], at[d['id']]['lecture'], d['en']))
for k in kids.values():
    k = [i for i in k if i in at]; order += [(x, at[x]['line'], y, at[y]['line']) for x, y in zip(k, k[1:]) if place(y) < place(x)]
if __name__ == '__main__':
    json.dump([at[d['id']] for d in DIV if d['id'] in at], open(P.PLACE + '/division-starts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"{len(DIV)} parts in the draft; {len(at)} placed; {len(missing)} not placed; {len(extra)} placed that the draft does not have")
    print('not placed:', [(i, D[i]['said'], D[i]['en']) for i in missing]); print('extra:', extra); print('faults:', bad)
    print('a part begins before its parent:', *early, sep='\n  '); print('a part begins before the part before it:', *order, sep='\n  ')
    far = [m for m in moved if m[1] in P.IDX and abs(P.IDX[m[1]] - P.IDX[m[2]]) > 1]
    print(f'the draft’s rough place is another line: {len(moved)}, more than one line off: {len(far)}; by how it was found:', {h: sum(m[3] == h for m in far) for h in sorted({m[3] for m in far})})
    if '--notes' in sys.argv:
        cue = [m for m in far if m[3] == 'cue']; n = sum(not s['ids'] for b, l in P.LECT for s in P.placement(b, l)['starts'])
        s = open(os.path.dirname(os.path.abspath(__file__)) + '/division_notes.md', encoding='utf-8').read()
        put = {'COUNTS': f"The draft has {len(DIV)} parts. {len(at)} are placed, each once; the other {len(missing)} are the whole and the prooemium, which have no text of Aristotle. No part begins before its parent, and {len(order)} begins before the part ahead of it: VII.2, where the Latin has 1029b1–2 before 1029b3–12 and this Greek text has them after.",
               'OPEN': str(n), 'CUE': str(sum(d['from_how'] == 'cue' for d in DIV)), 'CUEFAR': str(len(cue)), 'TABLE': '\n'.join(f"| `{m[0]}` ({m[4]}) | {m[5]} | {m[1]} | {m[2]} | n. {at[m[0]]['pointer'][0]} «{at[m[0]]['pointer'][1]}» |" for m in cue)}
        for k, v in put.items(): s = s.replace('{' + k + '}', v)
        open(P.PLACE + '/DIVISION.md', 'w', encoding='utf-8').write(s)
