#!/usr/bin/env python3
"""Every place in the Greek with the wording of a question or a puzzle, and whether a questions file covers it.
usage: candidates.py [questions.json ...]   Neither reader saw this list."""
import json, os, re, sys, unicodedata
R = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../base.json', encoding='utf-8')); IX = {r['id']: i for i, r in enumerate(R)}
bare = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))
P = re.compile(r'[;;]|\bποτερον|\bαπορ|\bδιαπορ|\bζητ[εηο]|\bεπιζητ|\bσκεπτ|\bεπισκεπτ|\bεπισκοπ|\bλεκτεον|\bδια τι\b|\bδιοριστεον|\bδιορισαι|\bδιοριζομ|\bπως ποτ|\bειποι τις|\bαδηλον|\bληπτεον|\bδιελειν|\bχαλεπον')
C = [i for i, r in enumerate(R) if P.search(bare(r['gr']))]
if len(C) < 60: sys.exit(f'only {len(C)} found; the pattern is broken')
cov = set()
for f in sys.argv[1:]:
    for q in json.load(open(f, encoding='utf-8')):
        for x in q.get('raised', []): cov |= set(range(IX[x['from']] - 1, IX[x['to']] + 2))
miss = [i for i in C if i not in cov]; print(len(C), 'lines with question wording;', len(miss), 'not within a line of a listed question')
for i in miss: print(R[i]['id'], '|', R[i]['gr'], '|', R[i]['en'])
