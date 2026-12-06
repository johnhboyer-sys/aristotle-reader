"""Aquinas's commentaries on Aristotle: the Latin of Corpus Thomisticum, a paragraph a row.

Run from this folder: python3 -I build.py   -> <Work>.json for each work in WORKS
Reads ct/*.html (the pages as saved from corpusthomisticum.org, ISO-8859-1, untouched).
De anima is not here: it was saved first, to ../aquinas-da/ (ct/can1-3.html, with Foster-Humphries).

Each row: {ct_id, cite, loc, head, la}
  ct_id  the Index Thomisticus number CT prints in brackets ("[71532]")
  cite   CT's reference as printed ("In Physic., lib. 1 l. 1 n. 1")
  loc    the same, parsed: {"lib": 1, "l": 1, "n": 1}; keys as CT uses them (pr. prooemium,
         lib. book, tr. tractatus, l. lectio, cap. chapter, n. paragraph; null where CT gives
         no number: the Peri hermeneias dedicatio, the Metaphysics prooemium)
  head   the headings CT sets above the paragraph since the last one ("Liber 1", "Lectio 1"), if any
  la     the paragraph: tags dropped, entities undone, spaces collapsed. CT leaves a space where a
         lemma's markup ends ("notitiam , idest"); it is dropped, as in ../aquinas-da/build.py.
         House style: "etc." spelled out "et cetera", "idest" written "id est" (owner, 2026-12-05).
         Then corrections.json is applied: CT's keying slips found by comparing it with aquinas.cc
         (each {old, new} must occur once in its paragraph; see ../corrections.py).
"""
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from corrections import apply, check_used_once, load  # noqa: E402
from collections import Counter  # noqa: E402

WORKS = {
    'Int': ['cpe'],
    'APo': ['cpa1', 'cpa2'],
    'Phys': ['cpy011', 'cpy012', 'cpy03', 'cpy05', 'cpy07'],
    'Cael': ['ccm0', 'ccm1', 'ccm2', 'ccm3'],
    'GC': ['cgc00', 'cgc01'],
    'Mete': ['cme1', 'cme213'],
    'Sens': ['css01'],
    'Mem': ['css02'],
    'Meta': ['cmp00', 'cmp0101', 'cmp0104', 'cmp02', 'cmp03', 'cmp04', 'cmp05', 'cmp06', 'cmp07',
             'cmp09', 'cmp10', 'cmp11', 'cmp12'],
    'EN': ['ctc0101', 'ctc0104', 'ctc0119', 'ctc02', 'ctc0314', 'ctc06', 'ctc07', 'ctc08', 'ctc10'],
    'Pol': ['cpo'],
}

PARA = re.compile(r'<P TITLE="([^"]*)"><A NAME="(\d+)"><SPAN CLASS="ref">\[(\d+)\][^<]*</SPAN></A>(.*?)(?=<P[ >]|<DIV|</BODY>)', re.S | re.I)
DIV = re.compile(r'<DIV CLASS="([A-Z])">(.*?)</DIV>', re.S)
LOC = re.compile(r'\b(pr|lib|tr|l|cap|n|dedicatio)\b\.?(?: (\d+))?')


def text(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s)
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'\s+([,.;:?!])', r'\1', s)
    return unicodedata.normalize('NFC', house(s))


def house(s):
    """House style for Latin (owner, 2026-12-05): "etc." spelled out, "idest" as two words.
    "etc." keeps its stop only where the sentence ends there (end of text, or a capital follows)."""
    s = re.sub(r'\b([Ee])tc\.(?=\s*$|\s+[A-Z])', lambda m: m.group(1) + 't cetera.', s)
    s = re.sub(r'\b([Ee])tc\.', lambda m: m.group(1) + 't cetera', s)
    return re.sub(r'\b([Ii])dest\b', lambda m: m.group(1) + 'd est', s)


def page(name):
    s = open(f'ct/{name}.html', encoding='iso-8859-1').read().replace('\r', '\n')
    body = s[s.index('<BODY'):]
    rows, heads, pos = [], [], 0
    events = sorted([(m.start(), 'p', m) for m in PARA.finditer(body)] +
                    [(m.start(), 'd', m) for m in DIV.finditer(body)], key=lambda e: e[0])
    for _, kind, m in events:
        if kind == 'd':
            heads.append(text(m.group(2)))
            continue
        cite, name_id, bracket, la = m.group(1), m.group(2), m.group(3), m.group(4)
        if name_id != bracket:
            sys.exit(f'{name}: anchor {name_id} but bracket [{bracket}]')
        work, _, where = html.unescape(cite).partition(', ')
        loc = {k: int(v) if v else None for k, v in LOC.findall(where)}
        if not loc:
            sys.exit(f'{name}: cannot read the place in {cite!r}')
        row = {'ct_id': int(bracket), 'cite': html.unescape(cite), 'loc': loc}
        if heads:
            row['head'] = heads
        row['la'] = text(la)
        rows.append(row)
        heads = []
    # Every bracketed Index Thomisticus number on the page must be one of the paragraphs read.
    found = set(re.findall(r'\[(\d+)\]', re.sub(r'<OPTION[^>]*>', '', re.sub(r"document\.write\('[^']*'\);", '', body))))
    read = {str(r['ct_id']) for r in rows}
    if found != read:
        sys.exit(f'{name}: {len(found - read)} bracket numbers not read, e.g. {sorted(found - read)[:5]}')
    return rows


def main():
    total = 0
    # Each entry names ct_id (applied here) or continuation_i (applied by ../moerbeke/build.py), never both.
    fixes = [f for f in load('corrections.json', ('ct_id', 'continuation_i')) if 'ct_id' in f]
    used = Counter()
    for work, pages in WORKS.items():
        rows = [r for p in pages for r in page(p)]
        if not rows:
            sys.exit(f'{work}: nothing read')
        for r in rows:
            fs = [f for f in fixes if f['work'] == work and f['ct_id'] == r['ct_id']]
            if fs:
                r['la'] = apply(r['la'], fs, f'{work} {r["cite"]}', used)
        ids = [r['ct_id'] for r in rows]
        if len(set(ids)) != len(ids):
            sys.exit(f'{work}: an Index Thomisticus number read twice')
        gaps = sum(1 for a, b in zip(ids, ids[1:]) if b != a + 1)
        empty = sum(1 for r in rows if not r['la'])
        words = sum(len(r['la'].split()) for r in rows)
        with open(f'{work}.json', 'w', encoding='utf-8') as f:
            json.dump(rows, f, ensure_ascii=False, indent=1)
            f.write('\n')
        print(f'{work:5s} {len(rows):5d} paragraphs {words:7d} words  ids {ids[0]}-{ids[-1]}  breaks in the id run: {gaps}  empty: {empty}')
        total += len(rows)
    check_used_once(fixes, used, 'aquinas-latin/corrections.json')
    print(total, 'paragraphs;', sum(used.values()), 'corrections applied')


if __name__ == '__main__':
    main()
