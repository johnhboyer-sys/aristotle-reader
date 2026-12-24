"""Settles what weigh.py leaves: python3 -I apply.py READ OUT WORK...     writes moves/<WORK>.json, and the moves into that work's later.json, which settle.py reads
count    R7 in play: both later readers wrote out the count; where they reach the same word, that word stands. Where they do not, counts.json has the count made from the text.
votes    moves only if another place has more of all the readings than the file's
record   R4 or R5 decides one of the words: John's answers settle those rules, so nothing moves and both words are listed"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from pool import where
R, O, *WS = sys.argv[1:]; E = json.load(open(f'{O}/weigh.json')); N = json.load(open(f'{H}/counts.json')); os.makedirs(f'{H}/moves', exist_ok=True)
for w in WS:
    C = json.load(open(f'{R}/{w}/chapters.json'))['chapters']; out = dict(read=0, holds=0, move=[], record=[], stay=[]); lp = os.path.join(os.path.dirname(where(w)), 'later.json'); L = json.load(open(lp)) if os.path.exists(lp) else {}
    for e in E:
        if e['work'] != w: continue
        out['read'] += 1; k = f"{w} {e['n']}"; q, f = e['second'], e['fresh']; say = lambda i: ' '.join(C[e['chapter']]['words'][i:i + 7])
        if e['verdict'] == 'holds': out['holds'] += 1; continue
        base = dict(n=e['n'], file=e['i'], file_words=say(e['i']), file_rule=e['rule'], greek=e['greek'], readings=e['readings'])
        if k in N: z = dict(i=N[k]['i'], rule=N[k]['rule'], why=N[k]['count']); kind = 'move' if abs(z['i'] - e['i']) > 2 else 'stay'
        elif {'R4', 'R5'} & {q['rule'], f['rule'], e['rule']}: z = dict(i=f['i'], rule=f['rule'], why=f['why']); kind = 'record'
        elif e['verdict'] == 'count':
            if abs(q['i'] - f['i']) > 2: print('COUNT WANTED', k, q['i'], f['i']); continue
            z = dict(i=f['i'], rule=f['rule'], why=f['why']); kind = 'move'
        else:
            y = next((y for y in (f, q) if abs(y['i'] - e['other']) <= 2), None); z = dict(i=y['i'] if y else e['other'], rule=(y or f)['rule'], why=f"{e['other_at']} of {len(e['readings'])} readings here, {e['at']} on the word before. {(y or f)['why']}"); kind = 'move' if e['verdict'].endswith('move') else 'stay'
        out[kind].append(dict(base, new=z['i'], new_words=say(z['i']), rule=z['rule'], by='count' if e['verdict'] == 'count' or k in N else 'readings', why=z['why']))
        if kind == 'move': L[e['n']] = dict(i=z['i'], rule=z['rule'], how='read by both models', why=z['why'], settled=True, better=None)
    json.dump(out, open(f'{H}/moves/{w}.json', 'w'), ensure_ascii=False, indent=1); L and json.dump(L, open(lp, 'w'), ensure_ascii=False, indent=1); print(w, out['read'], 'read', out['holds'], 'hold; move', [m['n'] for m in out['move']], '; both words', [m['n'] for m in out['record']], '; stay', [m['n'] for m in out['stay']])
