"""The entries for docs/bekker-rehearsal/files.yaml, from works.py.   python3 -I entries.py COMMIT [KEY ...]  prints them"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from works import W
B = 'docs/english-sweep/bekker-audit-second'
print(f'# under `commits:`\n  second-translations: {sys.argv[1]}\n# under `files:`')
for k in sys.argv[2:] or W:
    w = W[k]; also = f", also_manifests: [{', '.join(w['also'])}]" if w.get('also') else ''
    print(f"  - {{ work: {w['work']}, dir: {w['dir']}, branch: second-translations, manifest: {w['manifest']}{also}, slot: {w['mslot']}, path: {B}/{k}/anchors-proposed.yaml }}")
