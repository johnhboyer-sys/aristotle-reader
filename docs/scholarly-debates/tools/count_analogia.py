#!/usr/bin/env python3
"""Count the words in ἀναλογ- in corpus/greek (joining words cut at a line end). usage: count_analogia.py CORPUS_DIR"""
import collections, glob, os, re, sys, unicodedata
bare = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))
n = collections.Counter()
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.tsv'))):
    rows = [l.rstrip('\n').split('\t') for l in open(f) if not l.startswith('#')]
    text = re.sub(r'-\n', '', '\n'.join(bare(r[2]) for r in rows if len(r) > 2))
    n[os.path.basename(f)[:-4]] = len(re.findall(r'\bαναλογ|\bανολογ', text))
assert sum(n.values()), 'nothing counted'
print(sum(n.values()), 'words in', sum(v > 0 for v in n.values()), 'works:', n.most_common(12), 'Meta', n['Meta'])
