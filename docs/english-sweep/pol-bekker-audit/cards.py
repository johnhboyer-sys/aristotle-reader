"""The cards for John's page, from the two result.json files: python3 -I cards.py HERE OUT.json. A is the rules' word, B the readers'. The open numbers first, then the rule questions. Rule 5 has no cards: r5-waiting.json lists what its answer decides."""
import json, sys
H, OUT = sys.argv[1:3]; R = {s: {r['n']: r for r in json.load(open(f'{H}/{n}/result.json'))} for s, n in (('english', 'jowett'), ('ross', 'ellis'))}; cards = []; used = set()
every = [(s, r) for s in R for r in R[s].values()]
r5 = [x for x in every if x[1]['rule'] == 'R5' and x[1]['better']]; r4 = [x for x in every if x[1]['rule'] == 'R4' and x[1]['better']]; r3 = [x for x in every if x[1]['rule'] == 'R3, read']
def card(s, n, tag, note, a=None, b=None):
    r = R[s][n]; a = r['i'] if a is None else a; b = b if b is not None else r['better']['i'] if r['better'] else None; used.add((s, n))
    cards.append(dict(slot=s, n=n, ch=r['chapter'], greek_ch=r['greek_chapter'], a=a, b=b, tag=tag, note=note))
r5all = {('Jowett' if s == 'english' else 'Ellis'): [dict(n=r['n'], rule=[r['i'], r['words']], readers=[r['better']['i'], r['better']['w']]) for z, r in r5 if z == s] for s in R}
json.dump(r5all, open(f'{H}/r5-waiting.json', 'w'), ensure_ascii=False, indent=1)      # no cards: rule 5 is being asked on another page
RULES = []
t = f'Rule 4. The line’s first words come late in the English. A is the share of the sentence, B is where this line’s own English begins. The readers want B on {len(r4)} lines like this one. Your answer here decides them all.'
card('english', '1291a30', 'Rule 4', t); card('ross', '1254b20', 'Rule 4', 'Rule 4 again, in the other translation.')
t = f'Rule 3, a column’s first line. A is the share of the sentence, B is where this line’s own English begins. On {len(r3)} of the 364 column starts the readers took B over the rule, and the file has B there.'
card('english', '1313b1', 'Rule 3', t, a=R['english']['1313b1']['r3'], b=R['english']['1313b1']['i']); card('ross', '1331a1', 'Rule 3', 'Rule 3 again, in the other translation.', a=R['ross']['1331a1']['r3'], b=R['ross']['1331a1']['i'])
card('ross', '1319b30', 'Rule 7', 'Rule 7. A semicolon follows “the children” at once. A is right if rule 7 stops at a semicolon, B if it may look past one.')
RULES, cards = cards, []
skip = {(s, r['n']) for s, r in r5 + r4 + r3}; what = {'R1': 'Rule 1', 'R2': 'Rule 2', 'R3': 'Rule 3', 'R6': 'Rule 6', 'R7': 'Rule 7', 'R5': 'Rule 5'}
OPEN = {('english', '1260a15'): 'The readings are split: rule 7 puts the number at A or at B.', ('english', '1313b20'): 'The readings are split: rule 7 puts the number at A or at B.', ('english', '1324a10'): 'Rule 7 is a tie here: as many words of the line before as of this line stand between B and A.',
        ('ross', '1304a1'): 'A column’s first line. A is the share of the sentence, B is the line’s first word.', ('ross', '1322b5'): 'The English is too free to say: B if “according to their different divisions” belongs to the line before.', ('ross', '1339b5'): 'The English is too free to say. The line starts at “those who live an elegant life” or a few words earlier.'}
LOST = {('english', '1263a25'): 'Jowett leaves out the line’s opening. A is the only word left of it.', ('english', '1288b5'): 'Jowett leaves out this sentence. A is only the nearest place.', ('ross', '1296a15'): 'Ellis leaves out this parenthesis. A is only the nearest place.',
        ('ross', '1327a10'): 'Ellis leaves out the line’s one word. A is only the nearest place.', ('ross', '1335b1'): 'Ellis leaves out the winds. A is the share of the sentence.'}
B = {('english', '1324a10'): 53, ('ross', '1322b5'): 996}
for k, v in OPEN.items(): card(*k, what[R[k[0]][k[1]]['rule']] + ', open', v, b=B.get(k))
cards += RULES
for s, r in every:
    k = (s, r['n'])
    if r['better'] and k not in used and k not in skip and r['how'] not in ('unsettled', 'open R3') and r['rule'] != 'R3': card(s, r['n'], what[r['rule']], f"{what[r['rule']]} gives A. The readers think B reads better.")
for k, v in LOST.items(): card(*k, 'no English of its own', v)
assert {k for k in ((s, r['n']) for s, r in every if r['how'] in ('unsettled', 'open R3'))} <= used, 'an open number has no card'
json.dump(dict(title='Bekker ticks — Politics, Jowett and Ellis', search=f'A ruling page of {len(cards)} cards, each a Greek line of the Politics beside the English of Jowett or Ellis, with one or two places where the line’s number could stand. The reader picks one or taps another word.',
    intro=['A is where the rules put the number. B is where the AI readers would rather have it. Tap a Greek word for its parse and definition.', f'{len(cards)} cards. The first {len(OPEN)} are open. The next {len(RULES)} are about the rules, and decide the most. The last {len(LOST)} are lines the translator left out.'], cards=cards), open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(cards), 'cards; R5', len(r5), 'R4', len(r4), 'R3', len(r3)); print([(c['slot'][0], c['n'], c['a'], c['b'], c['tag']) for c in cards])
