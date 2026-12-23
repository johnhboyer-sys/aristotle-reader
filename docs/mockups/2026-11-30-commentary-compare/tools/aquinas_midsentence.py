"""Lists every place where a part of Aquinas's division begins inside a sentence, by the Greek punctuation and by Smith's. It lists only.
Usage: AQ_SITE=… python3 -I aquinas_midsentence.py            writes sources/aquinas-da/division/berquist/REVISIT-breaks-inside-a-sentence.md
       AQ_SITE=… python3 -I aquinas_midsentence.py selftest   cases with a known answer
Where a part begins is taken from sources/aquinas-da/placement/. The Greek question mark (;) and the full stop end a sentence; a raised dot does not."""
import os, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aquinas_lecture as A
OUT = f'{A.AQD}/division/berquist/REVISIT-breaks-inside-a-sentence.md'; SKIP = '†()[]<>«»‘’“”"\' '
NAME = {'·': 'raised dot', ',': 'comma', '—': 'dash', ';': 'semicolon', ':': 'colon'}
def mark(t, ends, first=''):
    """the stop before a place: None when a sentence ends there (or the text begins), else its name. first: the first character of the part"""
    opens = first == '(' or t.rstrip().endswith('(')
    t = unicodedata.normalize('NFC', t).rstrip(SKIP)   # the site's Greek has its own characters for the raised dot (U+0387) and question mark (U+037E)
    if not t or t[-1] in ends or (t[-1] == '—' and t[:-1].rstrip(SKIP)[-1:] in tuple(ends)): return None
    if opens and t[-1] not in NAME: return 'bracket opens'
    if first == '—': return 'dash'
    return NAME.get(t[-1], 'no stop')
def greek_before(line, gr):
    i, c = A.at_words(line, gr); t = A.LINES[i]['gr'][:c]
    while i and not t.strip(SKIP): i -= 1; t = A.LINES[i]['gr'] + ' ' + t
    return t
def places():
    for b, l in A.LECT:
        p = A.placement(b, l); A.need(p, f'no placement for {b}.{l}'); off = A.smith_offsets(b, l, p)
        for s in p['starts']:
            o = A.smith_start(b, l, s, off); g = greek_before(s['line'], s['gr']); e = A.SMITH[b][:o]
            yield {'b': b, 'l': l, 's': s, 'g': mark(g, '.;', s['gr'][0]), 'e': mark(e, '.?!', A.SMITH[b][o]), 'gt': g.split()[-2:], 'et': e.split()[-3:], 'en': A.SMITH[b][o:o + 90].split()[:6]}
def write():
    P = list(places()); R = [x for x in P if x['g'] or x['e']]; A.need(P and R, 'nothing examined'); star = lambda x: x['g'] == 'raised dot' or x['e'] == 'semicolon'
    both = sum(1 for x in R if x['g'] and x['e']); go = sum(1 for x in R if x['g'] and not x['e']); eo = len(R) - both - go; n = lambda k, v: sum(1 for x in R if x[k] == v)
    o = f"""# To revisit: parts that begin inside a sentence

**John, by voice, 2026-12-23,** agreeing to the rule for first arguments (see `README.md`, same date): "Yes, but add note to revisit those cases where the sentence breaks, because Aquinas will often take half of a sentence as making one point and another half of the sentence as making another point, or sentences that would naturally be split by a semicolon. The first clause of the sentence for the semicolon is making one point. The second clause is making another."

**When to revisit.** John set no time. Suggested: when the seventeen passages are looked at again (`REVISIT-seventeen-passages.md`), once the Aquinas pages are built and John has read them.

**This is a list and nothing more.** No part was moved because of it. 409b25 is open: John has still to rule on it.

## Counts

{len(P)} places where one or more parts begin, in all 56 lectures. **{len(R)} are inside a sentence**: {both} in the Greek and in Smith, {go} in the Greek only, and {eo} in Smith only. {sum(map(star, R))} are at a raised dot in the Greek or a semicolon in Smith, and are marked ●: {n('g', 'raised dot')} at a raised dot, {n('e', 'semicolon')} at a semicolon, and {sum(1 for x in R if x['g'] == 'raised dot' and x['e'] == 'semicolon')} of these at both.

The Greek stops are those of the site's text, which are the editor's. A Greek question mark looks like a semicolon but ends a sentence, so a part that follows one is not listed. "New sentence" means that the text begins a sentence there. The bar shows where the part begins.

| | Lecture | Line | Part | Greek | Stop | Smith | Stop |
|---|---|---|---|---|---|---|---|
"""
    cell = lambda t: t.replace('|', '¦')
    for x in R:
        s = x['s']; ids = '; '.join(f"{i}, {A.BY[i]['en']}" for i in s['ids'])
        o += f"| {'●' if star(x) else ''} | Book {A.ROMAN[x['b']]}, lect. {x['l']} | {s['line']} | {cell(ids)} | {' '.join(x['gt'])} **\\|** {s['gr']} | {x['g'] or 'new sentence'} | {' '.join(x['et'])} **\\|** {' '.join(x['en'])} | {x['e'] or 'new sentence'} |\n"
    open(OUT, 'w', encoding='utf-8').write(o); print(len(P), 'places;', len(R), 'inside a sentence;', both, 'both,', go, 'Greek only,', eo, 'Smith only;', sum(map(star, R)), 'marked')
def selftest():
    P = {x['s']['line'] + ' ' + x['s']['gr'].split()[0]: x for x in places()}; ok = True
    def t(name, c): nonlocal ok; ok &= bool(c); print('ok  ' if c else 'FAIL', name)
    g = lambda k: next(x for q, x in P.items() if q.startswith(k))
    t('409b25: raised dot, comma', (g('409b25')['g'], g('409b25')['e']) == ('raised dot', 'comma')); t('432b27: raised dot, semicolon', (g('432b27')['g'], g('432b27')['e']) == ('raised dot', 'semicolon'))
    t('409a1: new sentence in both', (g('409a1')['g'], g('409a1')['e']) == (None, None)); t('a Greek question mark ends a sentence', mark('τί ἐστιν\u037e ', '.;') is None); t('the Greek raised dot character is seen', mark('γνωρίζῃ\u0387 ', '.;') == 'raised dot'); t('a semicolon in Smith does not', mark('so it is; ', '.?!') == 'semicolon')
    t('a stop inside a bracket is seen', mark('(for so it is.) ', '.?!') is None)
    t('a dash after a full stop: new sentence', mark('τετελεσμένου. — ', '.;') is None); t('a bracket that opens is named', mark('ἐστιν (', '.;') == 'bracket opens')
    t('no stop at all is reported', mark('and the ', '.?!') == 'no stop'); sys.exit(not ok)
if __name__ == '__main__':
    A.need(A.SITE, 'set AQ_SITE to the folder of the site’s data'); selftest() if sys.argv[1:] == ['selftest'] else write()
