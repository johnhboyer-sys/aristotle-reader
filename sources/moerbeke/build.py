"""Moerbeke's Latin of Aristotle, and the Latin of those who finished Aquinas's commentaries, from aquinas.cc.

Usage: python3 -I build.py      (run in this folder)
Reads the tidy per-work files made by ~/Developer/aquinas-private/normalize.py from aquinas.cc
(owner approved taking them, 2026-12-05; the raw answers and the in-copyright English stay in that
private folder, outside git). Writes:
  <Work>.json                                 Aristotle's text as aquinas.cc prints it with the
                                              commentary: rows {i, book, lecture, ref, la}
  ../aquinas-latin/continuations/<Work>.json  commentary rows by Cajetan, Peter of Auvergne or the
                                              anonymous authors: {i, author, book, lecture, ref, la}
Text: tags dropped, entities undone, spaces collapsed, NFC; "etc." spelled out "et cetera" and
"idest" written "id est" (house style, owner 2026-12-05). aquinas.cc's footnotes (its own notes,
e.g. "The Leonine edition reads et") are left out. `i` is the row's place in aquinas.cc's work,
so a row can be found again in the private copy. The continuations then take their entries from
../aquinas-latin/corrections.json (those with "continuation_i"; see ../corrections.py).
"""
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

SRC = Path.home() / 'Developer/aquinas-private/aquinas-cc'
HERE = Path(__file__).resolve().parent
CONT = HERE.parent / 'aquinas-latin' / 'continuations'
sys.path.insert(0, str(HERE.parent))
from corrections import apply, check_used_once, load  # noqa: E402
from collections import Counter  # noqa: E402
NAMES = {'Peri': 'Int', 'Post': 'APo', 'Phys': 'Phys', 'DeCael': 'Cael', 'DeGen': 'GC', 'Meteor': 'Mete',
         'DeAn': 'DA', 'DeSen': 'Sens', 'DeMem': 'Mem', 'Metaph': 'Meta', 'Eth': 'EN', 'Polit': 'Pol'}


def plain(s):
    s = html.unescape(re.sub(r'<[^>]+>', '', s))
    return unicodedata.normalize('NFC', house(re.sub(r'\s+', ' ', s))).strip()


def house(s):
    """House style for Latin (owner, 2026-12-05): "etc." spelled out, "idest" as two words.
    "etc." keeps its stop only where the sentence ends there (end of text, or a capital follows)."""
    s = re.sub(r'\b([Ee])tc\.(?=\s*$|\s+[A-Z])', lambda m: m.group(1) + 't cetera.', s)
    s = re.sub(r'\b([Ee])tc\.', lambda m: m.group(1) + 't cetera', s)
    return re.sub(r'\b([Ii])dest\b', lambda m: m.group(1) + 'd est', s)


def main():
    fixes = [f for f in load(HERE.parent / 'aquinas-latin/corrections.json', ('ct_id', 'continuation_i'))
             if 'continuation_i' in f]
    used = Counter()
    for src, work in NAMES.items():
        rows = json.load(open(SRC / f'{src}.json', encoding='utf-8'))
        moer = [{'i': r['i'], 'book': r['book'], 'lecture': r['lecture'], 'ref': r['ref'], 'la': plain(r['la'])}
                for r in rows if r['style'] == 'x']
        empty = sum(1 for r in moer if not r['la'])
        moer = [r for r in moer if r['la']]
        if not moer:
            sys.exit(f'{work}: no Aristotle rows')
        (HERE / f'{work}.json').write_text(json.dumps(moer, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        cont = [{'i': r['i'], 'author': r['author'], 'book': r['book'], 'lecture': r['lecture'], 'ref': r['ref'],
                 'la': plain(r['la'])} for r in rows if r['style'] == 'u' and r['author'] != 'Aquinas']
        cempty = sum(1 for r in cont if not r['la'])
        cont = [r for r in cont if r['la']]
        for r in cont:
            fs = [f for f in fixes if f['work'] == work and f['continuation_i'] == r['i']]
            if fs:
                r['la'] = apply(r['la'], fs, f'{work} continuation row {r["i"]}', used)
        if cont:
            CONT.mkdir(parents=True, exist_ok=True)
            (CONT / f'{work}.json').write_text(json.dumps(cont, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        words = sum(len(r['la'].split()) for r in moer)
        cw = sum(len(r['la'].split()) for r in cont)
        print(f'{work:5s} Aristotle {len(moer):5d} rows {words:7d} words (empty {empty})   '
              f'continuation {len(cont):5d} rows {cw:7d} words (empty {cempty})')
    check_used_once(fixes, used, 'aquinas-latin/corrections.json (continuations)')
    print(sum(used.values()), 'continuation corrections applied')


if __name__ == '__main__':
    main()
