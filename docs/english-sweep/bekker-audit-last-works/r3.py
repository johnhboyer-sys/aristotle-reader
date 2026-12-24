"""R3's word beside the readers' word, for every column start where both blind readers turned R3 down: python3 -I r3.py READ -> R3.md"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); out = ['# Column starts: R3’s word and the readers’ word', '', 'Every column start where the word in the file is not R3’s, or where one reader and the deciding reader doubt R3’s (then the file has R3’s).', '', '| Number | R3’s word | The readers’ word | In the file |', '|---|---|---|---|']; n = 0
for w in ('GA', 'HA'):
    C = json.load(open(f'{sys.argv[1]}/{w}/chapters.json'))['chapters']; F = {}
    for b in range(1, 10):
        p = f'{H}/{w}/data/first-{b}.json'; F.update({x['n']: x for x in json.load(open(p))} if os.path.exists(p) else {})
    for r in json.load(open(f'{H}/{w}/result.json')):
        if not re.search('[ab]1$', r['n']) or r['how'] in ('chapter opening', 'seam') or r['untranslated']: continue
        W = C[r['chapter']]['words']; say = lambda i: ' '.join(W[i:i + 6])
        if r['rule'] == 'R3' and r['better'] and abs(r['better']['i'] - r['i']) > 2: a, b, f = r['i'], r['better']['i'], 'R3’s'
        elif r['rule'] != 'R3': a = (r['r3'] or {}).get('i', r['script']); b, f = r['i'], 'the readers’'
        else: continue
        n += 1; out.append(f"| {w} {r['n']} | {say(a)} | {say(b)} | {f} |")
open(f'{H}/R3.md', 'w').write('\n'.join(out) + '\n'); print(n, 'rows')
