"""The numbers where the rule's word and the word the readers would rather have are over two words apart, for R3, R4, R5 and R6: python3 -I both.py HERE
Writes HERE/BOTH-WORDS.md. Nothing is settled by it: the proposed files hold the rule's word (or, where the number went to a vote, the voted one)."""
import json, re, sys
from collections import Counter
H = sys.argv[1]; NAME = dict(Top='Topics', SE='Sophistical Refutations', Poet='Poetics'); out = []; tot = {}
what = dict(R3='a column’s first line, placed by its share of the sentence', R4='no new clause of its own, placed by its share', R5='the line opens with the last words of a sentence', R6='short openers')
for W in NAME:
    R = json.load(open(f'{H}/{W}/result.json')); out += [f'\n## {NAME[W]}\n']
    for q in ('R3', 'R4', 'R5', 'R6'):
        B = [r for r in R if r['both'] and r['both']['rule'] == q and r['both'].get('other_word') and r['both'].get('rule_word') and abs(r['both']['rule_word']['i'] - r['both']['other_word']['i']) > 2]
        pr = Counter(p for r in B for p in r['both']['prefer']); long = 0; rows = []
        for r in B:
            b = r['both']; c = Counter(b['prefer']); k = len(re.split(r'[.·;\u0387\u037e]', r['greek'])[0].split()); s = ''
            if q == 'R5': s = f' | {k}'; long += k in (3, 4)
            rows.append(f"| {r['n']} | {b['rule_word']['w']} | {b['other_word']['w']} | {c['rule']}–{c['other']}–{c['same']}{s} |")
        tot[W, q] = (len(B), pr, long)
        if B: out += [f"\n{q}, {what[q]}: {len(B)}\n", '| number | the rule’s word | the other word | rule–other–either' + (' | closing words |' if q == 'R5' else ' |'), '|---|---|---|---|' + ('---|' if q == 'R5' else '')] + rows
        if q == 'R5':
            A = [r for r in R if r['rule'] == 'R5' and len(re.split(r'[.·;\u0387\u037e]', r['greek'])[0].split()) in (3, 4)]
            out += [f"\nFixed by R5 with three or four closing words: {len(A)}" + (' (' + ', '.join(r['n'] for r in A) + ')' if A else '')]; tot[W, 'R5 long'] = len(A)
head = ['# Two words kept: the rule’s, and the one the readers would rather have', '', 'For John’s ruling on R3, R4, R5 and R6. Only numbers where the two are over two words apart. The votes are the readers’ own preference when asked for both words;',
 'how the question is put sways it, so they show where the rule and the ear part, not which is right.', '', '| | R3 | R4 | R5 | R6 |', '|---|---|---|---|---|'] + [f"| {NAME[W]} | " + ' | '.join(f"{tot[W, q][0]} (rule {tot[W, q][1]['rule']}, other {tot[W, q][1]['other']})" for q in ('R3', 'R4', 'R5', 'R6')) + ' |' for W in NAME]
open(f'{H}/BOTH-WORDS.md', 'w', encoding='utf-8').write('\n'.join(head + out) + '\n'); print(tot)
