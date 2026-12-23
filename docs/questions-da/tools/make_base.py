#!/usr/bin/env python3
"""base.json: every line of De anima, Greek and the Smith that falls on it.
usage: AQ_SITE=<folder of site data> python3 -I make_base.py <folder holding claude/nice-cerf-75dwsl's files>
Greek: the site's data, checked letter by letter against corpus/greek/DA.tsv. Smith: the line placements of sources/aquinas-da/placement/."""
import importlib.util, json, os, re, sys, unicodedata
ROOT = os.path.abspath(os.path.dirname(__file__) + '/../../..')
sp = importlib.util.spec_from_file_location('aq', sys.argv[1] + '/docs/mockups/2026-11-30-commentary-compare/tools/aquinas_lecture.py')
aq = importlib.util.module_from_spec(sp); sp.loader.exec_module(aq)
off = {}
for b, l in aq.LECT:
    p = aq.placement(b, l)
    if p is None: sys.exit(f'no placement {b}-{l}')
    conf = {r[0]: r[3] for r in p['smith']}
    for k, v in aq.smith_offsets(b, l, p).items(): off[k] = (v, conf[k])
missing = [x['key'] for x in aq.LINES if x['key'] not in off]
if missing: sys.exit(f'lines with no Smith place: {missing}')
ch = json.load(open(aq.SITE + '/DA-chapters.json')); starts = {}
for b in ch:
    for c in ch[b]: starts[(int(b), c['column'] + str(c['line']))] = int(c['chapter'])
rows, cur = [], None
for i, x in enumerate(aq.LINES):
    nb = [y for y in aq.LINES if y['b'] == x['b']]
    if (x['b'], x['loc']) in starts: cur = starts[(x['b'], x['loc'])]
    if i == 0 or aq.LINES[i-1]['b'] != x['b']: cur = 1
    nxt = aq.LINES[i+1]['key'] if i+1 < len(aq.LINES) and aq.LINES[i+1]['b'] == x['b'] else None
    a, c = off[x['key']]; z = off[nxt][0] if nxt else len(aq.SMITH[x['b']])
    rows.append({'id': x['key'], 'loc': x['loc'], 'b': x['b'], 'ch': cur, 'gr': x['gr'], 'en': aq.SMITH[x['b']][a:z].strip(), 'en_conf': c})
L = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s) if c.isalpha()).lower()
src = [r.rstrip('\n').split('\t') for r in open(ROOT + '/corpus/greek/DA.tsv', encoding='utf-8') if not r.startswith('#')]
A = L(''.join(r[2] for r in src if not r[1].endswith('t'))); B = L(''.join(r['gr'] for r in rows))
print('greek letters: corpus', len(A), 'base', len(B), 'same' if A == B else 'DIFFERENT')
E_ = ' '.join(r['en'] for r in rows); print('smith characters', sum(len(aq.SMITH[b]) for b in aq.SMITH), 'kept', len(E_)); print('lines', len(rows))
if A != B: sys.exit(1)
json.dump(rows, open(os.path.dirname(os.path.abspath(__file__)) + '/../base.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
