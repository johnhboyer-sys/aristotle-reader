"""Every column start of the 49 translations: its place in the audit's file, the readers' word, and the script's word with R3 and without.
usage (repo root): uv run --project pipeline python docs/bekker-rehearsal/column-starts/table.py PREPS OUT.json
PREPS holds <key>-A and <key>-B, what each audit's prep.py writes with the rule code of claude/level-space as it is (A) and with R3 out (B).
With R3 in, the script must give the place each audit recorded; the count of those that do not is printed."""
import json, re, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = ['pipeline', str(HERE.parent)]
import apply as A
import rulings as R
KEY = {'meta-ross': 'meta-ross', 'phys-hardie': 'phys-hardie', 'cael-stocks': 'cael-stocks', 'top-pickard': 'top-pickard', 'sr-pickard': 'sr-pickard', 'poet-fyfe': 'poet-fyfe',
       'pol-jowett': 'pol-english', 'pol-ellis': 'pol-ross', 'da-wallace': 'w-DA', 'gc-joachim': 'w-GC', 'mete-webster': 'w-Mete', 'ostwald': 'en-third', 'ross': 'en-ross',
       'en-peters': 'en-peters', 'en-rackham': 'en-english', 'rhet-roberts': 'rhet-ross', 'rhet-freese': 'rhet-english', 'ee-solomon': 'eemm', 'mm-stock': 'eemm',
       'ga-platt': 'g-GA', 'ha-thompson': 'g-HA', 'apr-jenkinson': 'o-APr', 'apo-mure': 'o-APo', 'int-edghill': 'o-Int', 'cat-edghill': 'o-Cat'}


def key_of(f):
    return KEY.get(f['dir']) or ('pnpa' if f['branch'] == 'pa-parva' else 'g-' + f['work'])


def load(f, side, preps):
    rows = json.loads((Path(preps) / f'{key_of(f)}-{side}' / 'ticks.json').read_text(encoding='utf-8'))
    a, b = ('rules2', 'by2') if f['branch'] == 'ethics' else ('rules', 'by')
    return {r['bekker']: (r.get(a), r.get(b), r) for r in rows if r.get('work') in (None, f['work'])}


if __name__ == '__main__':
    preps, out = sys.argv[1:3]
    doc, files = A.load_config(vi2=True)
    table, says = [], Counter()
    for f in files:
        res, both = A.result_of(f), None
        both = R.both_words(f, res)
        a, b = load(f, 'A', preps), load(f, 'B', preps)
        for n, r in res.items():
            if r.get('dropped'):
                continue
            sa, sb = a.get(n, (None, None, {})), b.get(n, (None, None, {}))
            was = r.get('script_every_stop', r.get('script'))
            says['same as recorded' if was == sa[0] else 'other than recorded'] += 1
            if was != sa[0]:
                says['differs ' + f['dir']] += 1
            if not (re.fullmatch(r'\d+[ab]1', n) or sa[1] == 'R3' or str(r.get('rule', '')).startswith('R3')):
                assert sa[0] == sb[0], (f['dir'], n)
                continue
            if sa[2].get('opening') and not re.fullmatch(r'\d+[ab]1', n):
                continue
            x = both.get(n)
            reader = x[2] if x and x[0] == 'R3' else None
            john = r.get('john') is not None or r.get('rule') == 'John'
            table.append(dict(dir=f['dir'], work=f['work'], n=n, chapter=r['chapter'], file=r['i'], rule=r.get('rule'), how=r.get('how'), john=john,
                              readers=reader[0] if reader else r['i'], two_words=bool(reader), r3=x[1][0] if reader else None,
                              script_r3=sa[0], script=sb[0], by=sb[1]))
    Path(out).write_text(json.dumps(table, ensure_ascii=False, indent=0), encoding='utf-8')
    print(dict(says))
    c = Counter()
    for t in table:
        near = t['script'] is not None and abs(t['readers'] - t['script']) <= 2
        c['all'] += 1
        c["John's" if t['john'] else 'settled, stays' if near and t['file'] == t['readers'] else 'settled, moves' if near else 'no script word' if t['script'] is None else 'to read'] += 1
        c['by ' + str(t['by'])] += 1
        c['had two words'] += t['two_words']
    print(dict(c))
