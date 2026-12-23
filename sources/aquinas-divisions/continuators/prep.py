"""Inputs for the division of the continuations: python3 -I prep.py [--compare] [Work ...] -> in/<Work>.json, in/<Work>.txt (not tracked)

The Latin is Corpus Thomisticum's, which prints the continuations of all five works as pages of their own (PAGES),
with the same numbering of books, lectures, and paragraphs as its Aquinas. The pages are fetched once into in/ct/ (not
tracked: only what the outlines quote is kept here) and each must match its sha256 below, so that the outlines are
always checked against the text they were drafted from. The text is read by ../../aquinas-latin/build.py's own reader.

in/<Work>.json: {k, lectio, la, by, ct_id}. k is "lib.lectio.n" (Mete "lib.cap.n"), going on from Aquinas's keys
in ../in/<Work>.json. Two exceptions:
- Mete II.10: the last words of the lecture, from the middle of a paragraph of Aquinas, are "2.10.6b".
- Cael: CT and aquinas.cc both print Peter's text as eight unbroken paragraphs, one a chapter. They are cut here before
  each sentence that takes up a lemma ("Deinde cum dicit", "Consequenter cum dicit", ...). The numbers are ours:
  "3.ch4.1", where ch4 is aquinas.cc's chapter (and ../lectures.json's); CT calls the same one Book III, chapter 8. To point to
  a place, use the chapter and the quoted words: the last number is only the count of our cuts, not a lecture or a paragraph
  of Peter's.
in/<Work>.txt: a reading aid, as ../prep.py makes it.
With --compare (slow, so run the works side by side): how its words agree with aquinas.cc's Latin (../../aquinas-latin/continuations/<Work>.json).
"""
import difflib
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
LATIN = HERE.parent.parent / 'aquinas-latin'
AUTHOR = {'Int': 'Cajetan', 'Cael': 'Peter of Auvergne', 'Pol': 'Peter of Auvergne', 'GC': 'Anonymous', 'Mete': 'Anonymous'}
PAGES = {'Int': ['xpe'], 'Cael': ['xcm'], 'Pol': ['xpo03', 'xpo04', 'xpo05', 'xpo06', 'xpo07'], 'GC': ['xgc'],
         'Mete': ['xme210', 'xme216']}   # xme213 is the printed text of II.13-15, where Aquinas's own is now known
SHA = json.loads((HERE / 'ct-sha256.json').read_text()) if (HERE / 'ct-sha256.json').exists() else {}
CHAPTER = {(3, 8): '3.ch4', (3, 9): '3.ch5', (3, 10): '3.ch6', (3, 11): '3.ch7', (3, 12): '3.ch8', (4, 1): '4.ch2', (4, 2): '4.ch3', (4, 3): '4.ch6'}   # CT's to aquinas.cc's
LEMMA = re.compile(r'(?<=[.?!])\s+(?=(?:Deinde|Consequenter|Postea) (?:cum dicit|cum ait|ibi))')


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def words(s):
    s = ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c)).lower()
    return re.findall(r'[a-z]+', s.replace('j', 'i').replace('v', 'u'))


def main():
    build, cue = load(LATIN / 'build.py', 'ctbuild'), load(HERE.parent / 'prep.py', 'prep1').CUE
    build.PARA = re.compile(build.PARA.pattern, re.S | re.I)
    cache = HERE / 'in/ct'
    cache.mkdir(parents=True, exist_ok=True)
    for pages in PAGES.values():
        for p in pages:
            f = cache / f'{p}.html'
            if not f.exists():
                subprocess.run(['curl', '-sSf', '-m', '120', '-o', str(f), f'https://www.corpusthomisticum.org/{p}.html'], check=True)
            h = hashlib.sha256(f.read_bytes()).hexdigest()
            if SHA.setdefault(p, h) != h:
                sys.exit(f'{p}: the page differs from the one the outlines were drafted from')
    (HERE / 'ct-sha256.json').write_text(json.dumps(SHA, indent=1) + '\n')
    import os
    os.chdir(HERE / 'in')   # build.page() reads ct/<name>.html
    only = [a for a in sys.argv[1:] if not a.startswith('-')]
    for w, pages in PAGES.items():
        if only and w not in only:
            continue
        rows = [r for p in pages for r in build.page(p)]
        paras = []
        for r in rows:
            loc = r['loc']
            b = loc.get('l', loc.get('cap'))
            if w == 'Cael':
                lec = CHAPTER[loc['lib'], b]
                for n, piece in enumerate(LEMMA.split(r['la']), 1):
                    paras.append({'k': f'{lec}.{n}', 'lectio': lec, 'la': piece.strip()})
            else:
                lec = f"{loc['lib']}.{b}"
                tail = 'b' if w == 'Mete' and lec == '2.10' else ''   # CT's own list calls it "n. 6 b"
                paras.append({'k': f"{lec}.{loc.get('n') or 1}{tail}", 'lectio': lec, 'la': r['la']})   # no n: a lecture of one paragraph
            paras[-1]['ct_id'] = r['ct_id']
        for p in paras:
            p['by'] = AUTHOR[w]
        if len({p['k'] for p in paras}) != len(paras):
            sys.exit(f'{w}: a key used twice')
        who = {x['k']: x['authors'] for x in json.load(open(HERE.parent / 'lectures.json'))[w]}
        wrong = [p['k'] for p in paras if AUTHOR[w] not in who.get(p['lectio'], [])]
        missing = [k for k, a in who.items() if AUTHOR[w] in a and k not in {p['lectio'] for p in paras}]
        if wrong or missing:
            sys.exit(f'{w}: not as ../lectures.json has it: {wrong[:5]} {missing[:5]}')
        theirs = {p['k'] for p in json.load(open(HERE.parent / f'in/{w}.json'))} if (HERE.parent / f'in/{w}.json').exists() else set()
        if theirs & {p['k'] for p in paras}:
            sys.exit(f"{w}: a key also used for Aquinas: {sorted(theirs & {p['k'] for p in paras})[:3]}")
        Path(f'{w}.json').write_text(json.dumps(paras, ensure_ascii=False, indent=0))
        lines = []
        for p in paras:
            s = re.split(r'(?<=[.;:?])\s+', p['la'])
            lines.append(f"{p['k']} | " + ' '.join(x for i, x in enumerate(s) if i == 0 or cue.search(x)))
        Path(f'{w}.txt').write_text('\n'.join(lines) + '\n')
        acc = [x for r in json.load(open(LATIN / f'continuations/{w}.json')) for x in words(re.sub(r'^\d+\.\s', '', r['la']))]
        ct = [x for p in paras for x in words(p['la'])]
        ops = [o for o in difflib.SequenceMatcher(None, ct, acc, autojunk=False).get_opcodes() if o[0] != 'equal'] if '--compare' in sys.argv else []
        big = [(o[0], ' '.join(ct[o[1]:o[2]])[:90], ' '.join(acc[o[3]:o[4]])[:90]) for o in ops if max(o[2] - o[1], o[4] - o[3]) > 5]
        print(w, len(paras), 'paragraphs', len({p['lectio'] for p in paras}), 'lectures', len(ct), 'words; aquinas.cc', len(acc),
              f'; {len(ops)} places differ, {len(big)} by more than five words' if ops else '')
        for x in big:
            print('   ', x)


if __name__ == '__main__':
    main()
