"""LIST.md: the numbers only John can settle, by the question each turns on, and the numbers with two words under R4-R6.   python3 -I list.py AUDIT READ"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from state import load, tally, WORKS
Q = {  # question -> (title, what to ask, {number: the point})
 'count': ('Does a supplied or repeated word count for the earlier line?', 'R7 counts the words between the two places. The readers part on small words the translator adds or repeats ("is", "than another", "through"). A tie leaves the number at the first place.', {}),
 'cut': ('A phrase the line break cuts in two: whole phrase, or the line’s own part of it?', 'One English phrase renders the last word of the line before and the first of this one. Does the number stand on the phrase, or on the first word that is only this line’s?', {}),
 'most': ('How much of the line must stand before its opening, for R4?', 'The brief says "most of the line’s other English" and also "most of the line". By the first, the number takes the sentence fraction; by the second, it stays on the opening words.', {}),
 'back': ('May R6 step back over a clause’s first word when that word belongs to the line before?', 'The clause opens on "but", "for" or "it", and then has this line’s words, set ahead of its opening.', {}),
 'order': ('The translator turns the lines round: true words, or after the earlier line’s English?', 'By the count, R7 would carry the number over a whole clause that belongs to the line before.', {})}
KIND = {'APo-bouchier': dict(count='80a35 83a10 85b1', cut='80a10 92a10 94a15'), 'APo-owen': dict(cut='71b25', back='89a30', most='93b20'), 'APr-owen': dict(count='24b10 44a40'), 'Cat-owen': dict(count='6b10 10a5 12a30', cut='13b25', most='6a10 12a10', back='4a10 10b35'),
 'Cat-taylor': dict(count='6b10 11a5', back='12a10'), 'DM-forster': dict(count='396a20 399a35 399b35', cut='394b10 401b20'), 'Int-owen': dict(order='22a20'), 'Int-taylor': dict(count='19a1', order='22a20', most='22b1 23a20'), 'Poet-butcher': dict(count='1452a20', cut='1449b10')}
EXTRA = json.load(open(f'{H}/later.json')).get('_kinds', {})
for k, d in EXTRA.items():
    for q, s in d.items(): KIND.setdefault(k, {}); KIND[k][q] = (KIND[k].get(q, '') + ' ' + s).strip()
who = lambda k: f"{WORKS[k]['who']}, {WORKS[k]['title']}"; rows = {q: [] for q in Q}; two = []; left = []
for k in sorted(WORKS):
    T, BK, V, J = load(k, *sys.argv[1:3]); G = {t['bekker']: t['greek'] for t in T}; kind = {n: q for q, s in KIND.get(k, {}).items() for n in s.split()}
    for r in json.load(open(f'{H}/{k}/result.json')):
        if r['how'] == 'open':
            _, m, _, m2 = tally(V[r['book'], r['n']]); W = BK[str(r['book'])]['words']; p = BK[str(r['book'])]['base'][r['chapter'].split('.')[1]] + r['i']; o = p + r['other']['i'] - r['i']; a, b = min(p, o), max(p, o); f = lambda i: '**‹file›**' if i == p else '**‹other›**'
            t = f"… {' '.join(W[max(0, a - 6):a])} {f(a)} {' '.join(W[a:b] if b - a < 26 else W[a:a + 10] + ['…'] + W[b - 8:b])} {f(b)} {' '.join(W[b:b + 6])} …"
            q = kind.get(r['n']); (rows[q] if q else left).append(f"| {who(k)} **{r['n']}** | {t} | {m} to {m2} |")
        elif r['reader_word']: two.append((r['rule'], f"| {who(k)} {r['n']} | {r['rule']} | “{r['rule_word']['w']}” | “{r['reader_word']['w']}” | {r['reader_word']['i'] - r['rule_word']['i']:+d} | {r['reader_votes']} |"))
assert not left, left
n = sum(map(len, rows.values())); out = [f'# For John: {n} numbers, five questions', '', 'Careful readers of both models split on these, and no further reading would settle them. ‹file› is where the proposed file has the number, ‹other› is the rival place. "5 to 4" is the count of readings.',
 'An answer to a question settles every number under it.', '']
for i, (q, (h, ask, _)) in enumerate(Q.items(), 1):
    out += [f'## {i}. {h}', '', ask, '', '| Number | The English | Readings |', '|---|---|---|', *rows[q], '']
two.sort(key=lambda x: x[0]); out += [f'## Two words kept under R4, R5 and R6: {len(two)}', '', 'Not for a card each. The file has the rule’s word; `apply.py --rulings` switches them by script once he answers on R4 and R5 (R6 has the same two fields).', '', '| Number | Rule | The rule’s word, in the file | The readers’ | Words apart | Readers for it |', '|---|---|---|---|---|---|', *[x for _, x in two], '']
open(f'{H}/LIST.md', 'w').write('\n'.join(out)); print(n, 'open;', {q: len(v) for q, v in rows.items()}, '; two words', len(two), {r: sum(x == r for x, _ in two) for r in ('R4', 'R5', 'R6')})
