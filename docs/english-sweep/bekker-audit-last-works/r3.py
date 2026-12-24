"""Both words for the numbers where a rule about sentences or clauses (R3, R4, R5, R6) and the readers' own sense of the line part: python3 -I r3.py READ WORK... -> BOTH-WORDS.md
READ holds each work's folder. The rule's word is the script's or the readers' count by that rule; the readers' word is where a reader or the deciding reader says the line's English begins."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); rows = {q: [] for q in ('R3', 'R4', 'R5', 'R6')}
for w in sys.argv[2:]:
    C = json.load(open(f'{sys.argv[1]}/{w}/chapters.json'))['chapters']
    for r in json.load(open(f'{H}/{w}/result.json')):
        if r['how'] in ('chapter opening', 'seam') or r['untranslated']: continue
        col = re.search('[ab]1$', r['n']); W = C[r['chapter']]['words']; q = 'R3' if col else r['rule'] if r['rule'] in rows else r['script_rule']
        if q not in rows: continue
        other = [r['better']['i']] if r['better'] else r['objections']; other = [i for i in other if abs(i - r['i']) > 2]
        if col and r['rule'] != 'R3': a, b, f = (r['r3'] or {}).get('i', r['script']), r['i'], 'the readers’'
        elif r['rule'] == q and other: a, b, f = r['i'], other[0], 'the rule’s'
        elif r['rule'] != q and r['script'] is not None and abs(r['script'] - r['i']) > 2: a, b, f = r['script'], r['i'], 'the readers’'
        else: continue
        if a is None or a == b: continue
        say = lambda i: ' '.join(W[i:i + 6]); rows[q].append(f"| {w} {r['n']} | {say(a)} | {say(b)} | {b - a:+d} | {f} |")
T = {'R3': 'a column’s first line, by its share of the sentence', 'R4': 'opening words moved later', 'R5': 'a short sentence ending', 'R6': 'the clause’s start'}
out = ['# The rule’s word and the readers’ word: R3, R4, R5 and R6', '', 'Every number of these works where the two stand more than two words apart. The last column says which one the proposed file has. No ruling is taken here.']
for q, v in rows.items(): out += ['', f'## {q}: {T[q]} ({len(v)})', '', '| Number | The rule’s word | The readers’ word | Words apart | In the file |', '|---|---|---|---|---|'] + v
open(f'{H}/BOTH-WORDS.md', 'w').write('\n'.join(out) + '\n'); print({q: len(v) for q, v in rows.items()})
