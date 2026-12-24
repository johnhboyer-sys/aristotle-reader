"""What moves: python3 -I moves.py OUT READ     writes moves/<WORK>.json, one a work, and moves/README.md
move     R7: the count of own and earlier words (counts.json) names another word; else more of all the readings, old and new, stand on another place than on the audit's
record   both new readings are elsewhere, but R4, R5 or an R6 short opener is in play: John's answers decide, so both words are given and nothing moves
stay     both new readings are elsewhere, but the count or the readings keep the audit's word"""
import json, os, re, sys
sys.argv = sys.argv[:3]; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from rest import *
N = json.load(open(f'{H}/counts.json')); SHORT = {'Cael 276a25': '"On the other hand,"', 'Mete 389a10': '"Of water, too,"'}; os.makedirs(f'{H}/moves', exist_ok=True); W = {}
for f in glob.glob(f'{D}/packets/*.json'):
    m = re.match(r'([A-Z][A-Za-z]+)(-d|-r)?\.json$', os.path.basename(f))
    if m: W.update({f'{m[1]} {c}': v for c, v in json.load(open(f))['words'].items()})
ORDER = ['Meta', 'Phys', 'Cael', 'DA', 'GC', 'Mete', 'Rhet', 'Pol', 'Sens', 'Mem', 'Somn', 'Insomn', 'Juv', 'MA', 'IA', 'PA', 'EE', 'MM']; out = {w: dict(move=[], record=[], stay=[]) for w in ORDER}; read = {w: 0 for w in ORDER}; miss = []
for k in K:
    c = classify(k); w = k.split()[0]; read[w] += 1; x = K[k]; i = x['i']
    if c == 'not read yet': miss.append(k)
    if c in ('holds', 'not read yet'): continue
    ws, _ = votes(k); at = lambda z: sum(abs(z - v) <= 2 for v in ws); T = W[f'{w} {x["chapter"]}']; say = lambda z: ' '.join(T[z:z + 8]); new = [P[k], Q[k]]
    if c == 'waits' or k in SHORT: kind, to, why = 'record', max((y['i'] for y in new), key=at), 'turns on ' + (' and '.join(sorted({'R4', 'R5'} & {x['rule'], *(y['rule'] for y in new)})) if k not in SHORT else f'the R6 short opener {SHORT[k]}')
    elif c == 'count':
        if k not in N: miss.append(k + ' (no count)'); continue
        to, why = N[k]['i'], N[k]['count'] + ('. ' + N[k]['note'][0].upper() + N[k]['note'][1:] if N[k].get('note') else ''); kind = 'stay' if near(to, i) else 'move'
        if kind == 'stay': to = max((y['i'] for y in new), key=at)
    else:
        z = max({v for v in ws if not near(v, i)}, key=lambda v: (at(v), ws.count(v))); to = z; kind = 'move' if at(z) > at(i) else 'stay'; r = next((y for y in new if near(y['i'], z)), None); why = f'{at(z)} of {len(ws)} readings here, {at(i)} on the audit\'s word' + (f'. {r["why"]}' if r else '')
    q = next((y for y in new if y['i'] == to), new[0]); rule = q['rule'] if not (c == 'count' and kind == 'move') else ('R1' if 'stays' in why.split('. ')[0][-7:] else 'R7')
    out[w][kind].append(dict(n=x['n'], chapter=x['chapter'], audit=dict(word=i, words=say(i), rule=x['rule']), other=dict(word=to, words=say(to), rule=rule), by='count' if c == 'count' else 'readings', why=why, close=bool(N.get(k, {}).get('note', '').startswith('close')), readings=ws, audit_count=at(i), other_count=at(to)))
md = ['# What the second readings change, work by work', '', '`move`: put the number on the new word. `record`: both words, for John\'s answers. `stay`: both new readings were elsewhere, but the count or the readings keep the audit\'s word. In a move settled by count, "stays" means the number stays on the line\'s own first words, not on the audit\'s. Full detail, with every reading, in the JSON files.', '']
for w in ORDER:
    o = out[w]; json.dump(dict(work=w, read=read[w], **o), open(f'{H}/moves/{w}.json', 'w'), ensure_ascii=False, indent=1); md += [f'## {w}: {len(o["move"])} move, {len(o["record"])} recorded, {len(o["stay"])} stay, of {read[w]} read', '']
    for kind, t in (('move', 'Move'), ('record', 'Record both'), ('stay', 'Stay')):
        if o[kind]: md += [f'**{t}**', '', '| | the audit | ' + ('new word' if kind == 'move' else 'the other word') + ' | why |', '|---|---|---|---|'] + [f"| {r['n']} ({r['chapter']}) | {r['audit']['words']} ({r['audit']['rule']}, {r['audit']['word']}) | {r['other']['words']} ({r['other']['word']}) | {r['why']} |" for r in o[kind]] + ['']
open(f'{H}/moves/README.md', 'w').write('\n'.join(md)); print('not settled:', miss)
for w in ORDER: print(w, read[w], {a: len(b) for a, b in out[w].items()}, [r['n'] for r in out[w]['move']])
