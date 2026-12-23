#!/usr/bin/env python3
"""A reader's own folder: the text by chapter, the brief, the checker. usage: make_folder.py <folder>"""
import json, os, shutil, sys
H = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; os.makedirs(D + '/text', exist_ok=True); os.makedirs(D + '/out', exist_ok=True)
f = {}
for r in json.load(open(H + '/../base.json', encoding='utf-8')): f.setdefault((r['b'], r['ch']), []).append(f"{r['id']}\t{r['gr']}\t{r['en']}")
for (b, c), v in f.items(): open(f'{D}/text/{b}-{c:02d}.txt', 'w', encoding='utf-8').write('\n'.join(v) + '\n')
[shutil.copy(H + "/../" + x, D) for x in ("BRIEF.md", "CONCEPTS.txt")]; shutil.copy(H + '/check.py', D); shutil.copy(H + '/../base.json', D)
