"""Writes ../rowan/REPORT.md, the list of what is wrong in Isidore's Rowan, with the words, from against-latin.json, copies.json,
and references.json. Every count in it is counted here. python3 -I rowan_report.py"""
import collections, json, os, re, sys
J = os.path.dirname(os.path.abspath(__file__)) + '/../rowan/'; load = lambda f: json.load(open(J + f, encoding='utf-8'))
ROWS = load('../aquinas-metaphysics.json'); B = {r['n']: (r['book'], r['lectio']) for r in ROWS}; O = {r['n']: i for i, r in enumerate(ROWS)}; R = 'I II III IV V VI VII VIII IX X XI XII'.split()
L, C, F = load('against-latin.json'), load('copies.json'), load('references.json')
DONE = [x['old'] for x in load('../../aquinas-meta-rowan/corrections.json')]
one = lambda s: re.sub(r'\s+', ' ', s).strip(); ref = lambda n: 'prooemium' if n == 'pr' else f'n. {n} ({R[B[n][0] - 1]}.{B[n][1]})'
kinds = lambda X: collections.Counter(x['kind'] for x in X); K, KC, KF = kinds(L), kinds(C), kinds(F); T = collections.Counter((x['kind'], x.get('third')) for x in L); U = collections.Counter((x['kind'], x['sure']) for x in L)
def item(x):
    la, en = one(x['la']), one(x['en']); s = f"- {ref(x['n'])}. " + (f'«{la}» / ' if la else '') + (f'“{en}”. ' if en else '. ') + one(x['note'])
    return s + (' _' + '; '.join(y for y in ('likely' if x['sure'] == 'likely' else 'possible' if x['sure'] == 'possible' else '', 'only in Isidore' if x.get('third') == 'otherwise' and x['kind'] != 'slip' else '', 'second pass' if x.get('by') else '') if y) + '_').replace(' __', '')
def sec(t, X, intro=''):
    out = [f'## {t} ({len(X)})\n'] + ([intro + '\n'] if intro else []); b = None
    for x in sorted(X, key=lambda x: O[x['n']]):
        h = B[x['n']][0] if x['n'] != 'pr' else 0
        if h != b and len(X) > 40: out.append(f"\n**{'Book ' + R[h - 1] if h else 'Prooemium'}**\n"); b = h
        out.append(x['_'] if '_' in x else item(x))
    return '\n'.join(out) + '\n'
def pair(x):
    x = dict(x); a, c = one(x['isidore']) or '(nothing)', one(x['third']) or '(nothing)'; d = any(o in x['around'] or (x['isidore'] and x['isidore'] in o and x['around'].find(o.split()[0]) >= 0) for o in DONE)
    x['_'] = f"- {ref(x['n'])}. Isidore “{a}”, third copy “{c}”" + (f", in “…{one(x['around'])[:110]}…”" if len(a) < 60 else '') + '.' + (f" {one(x['note'])}." if x['note'] else '') + (' _Corrected in corrections.json._' if d else ''); return x
say = lambda k: [x for x in L if x['kind'] == k]; cop = lambda *k: [pair(x) for x in C if x['kind'] in k]
if not (L and C and F): sys.exit('nothing to report')
slips = say('slip'); cs = [x for x in C if x['kind'] == 'slip']; both = {x['n'] for x in cs}
doc = f"""# What is wrong in Isidore's Rowan

Written by `tools/rowan_report.py`; do not edit by hand. Rowan's English of Aquinas on the Metaphysics, as Isidore's web page has it (`../../aquinas-meta-rowan/en/`), was checked in two ways. Nothing in the source was corrected.

1. **Against the Latin** (Corpus Thomisticum), all {len(ROWS)} paragraphs, each read once by a reader who had only the two texts. I then read every finding, and added {sum(bool(x.get('by')) for x in L)} from the notes of those who placed the lectures, marked _second pass_.
2. **Against two other copies of the English**: Isidore's page with the Latin beside it, and the text of two PDFs in archive.org's open item `AquinasCommentaryOnTheMetaphysics`. That third copy bears the 1961 title page and page numbers, but it is a transcription typed out afresh, not a photograph.

**The printed page of 1961 was not seen.** The open item has no photographs of it, and the scan of volume II can only be borrowed. So a fault that stands in all the copies may be Rowan's own or an older slip they share. Only Claude has checked any of this.

| Against the Latin | places | certain | likely | possible | the third copy has the same words |
|---|---|---|---|---|---|
""" + '\n'.join(f"| {n} | {K[k]} | {U[k, 'certain']} | {U[k, 'likely']} | {U[k, 'possible']} | {T[k, 'the same'] if k != 'latin' else '–'} |" for k, n in (('sense', 'The English says something else'), ('missing', 'Left out in the English'), ('added', 'Added in the English'), ('repeated', 'Printed twice'), ('slip', 'Slips in the English'), ('latin', 'Slips in the Latin'))) + f"""

| Isidore against the third copy | places |
|---|---|
""" + '\n'.join(f'| {k[0].upper() + k[1:]} | {v} |' for k, v in KC.most_common()) + '\n' + '\n'.join(f'| Reference numbers: {k} | {v} |' for k, v in KF.most_common()) + f"""

Two things follow. Nearly all the differences of sense ({T['sense', 'the same']} of {K['sense']}) stand in the third copy too, so they are in the translation as printed, or in an ancestor of both copies, and not in Isidore's typing. Many come from Rowan's having translated another Latin than this one, or Aristotle's own text; the notes say so where it shows. The slips are the other way about: most of them are Isidore's alone.

The slips of the two checks overlap, since each found the plain misprints for itself: {len(both & {x['n'] for x in slips})} paragraphs have slips in both lists. `../../aquinas-meta-rowan/corrections.json` already mends 209, most of them in Books I–V.

Smaller remarks on Rowan by those who placed the lectures, which I read but did not judge one by one, are in `lesser-remarks.md`.

"""
doc += '\n'.join([
 sec('The English says something different from the Latin', say('sense'), 'The Latin, then the English, then what the difference is. Where nothing is said of how sure it is, it is certain.'),
 sec('Left out in the English', say('missing'), 'The English quoted is what stands at the gap.'), sec('Added in the English', say('added')), sec('Printed twice', say('repeated') + cop('repeated word')),
 sec('Words lost in Isidore', cop('words lost'), 'From the comparison with the third copy.'), sec('Words out of place in Isidore', cop('words out of place')), sec('Isidore and the third copy word it differently', cop('wording differs')),
 sec('Aristotle’s words at the head of a paragraph, dropped in Isidore', cop('Aristotle’s words dropped')), sec('Added by Kenny, who made the page', cop('Kenny’s addition')),
 sec('Slips in the English, found against the Latin', slips), sec('Slips in Isidore, found against the third copy', cop('slip')), sec('Words run together or split', cop('spacing')),
 sec('Reference numbers that differ', [dict(x, _=f"- {ref(x['n'])}. Isidore {', '.join(x['isidore']) or '(none)'}; third copy {', '.join(x['third']) or '(none)'}. {x['kind']}.") for x in F] + cop('reference'), 'Which of the two is right was not looked up one by one.'),
 sec('Slips in the third copy, where Isidore is right', cop('the third copy’s slip')), sec('Slips in the Latin of Corpus Thomisticum', say('latin'), 'Beyond those already mended in `../../aquinas-latin/corrections.json`. They were noticed while reading the English; this is not a check of the Latin.')])
open(J + 'REPORT.md', 'w', encoding='utf-8').write(doc); print(K, KC, KF, sep='\n'); print(len(doc))
