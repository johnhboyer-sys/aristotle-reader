"""Join each work's draft files into one tree: python3 -I assemble.py -> <Work>.json here, and the counts.

The root W gets the heading its drafting agent proposed. Children are ordered by the paragraph where their exposition
begins, so the parts of several files fall into place. Repairs between files, each from the agents' reports:
Meta-3's top node (VII-XII, announced at 6.1.1) hangs under M2:0.2.2, as 6.1.1 divides it, not under M2:0.
Headings from grok/fixes.json replace the drafts' (the draft heading kept as en_draft).
Then the Bekker anchoring of anchor.py, and check.py over the whole work.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKS = {   # work: (root heading, files)
    'Int': ('The enunciation', ['Int']),
    'APo': ('The demonstrative syllogism', ['APo']),
    'Phys': ('The science of mobile being', ['Phys-1', 'Phys-2']),
    'Cael': ('The universe, called heaven or world, and its simple bodies', ['Cael']),
    'GC': ('Generation and corruption', ['GC']),
    'Mete': ('Meteorology: the passions of the elements', ['Mete']),
    'Sens': ('Sense and the sensible', ['Sens']),
    'Mem': ('Memory and recollection', ['Mem']),
    'Meta': ('The science of being in common and its first causes', ['Meta-1', 'Meta-2', 'Meta-3', 'Meta-4']),
    'EN': ("Moral science of one man's operations ordered to the end", ['EN-1', 'EN-2', 'EN-3']),
    'Pol': ('The science of the city', ['Pol']),
}
REPARENT = {'M3:0': 'M2:0.2.2'}
FIXES = json.load(open(HERE / 'grok/fixes.json', encoding='utf-8'))   # headings changed on the second reading (grok/README.md)


def main(only=None):
    for work, (head, files) in WORKS.items():
        if only and work not in only:
            continue
        paths = [HERE / f'out/{f}.json' for f in files]
        if not all(p.exists() for p in paths):
            print(work, 'waiting for', [p.name for p in paths if not p.exists()])
            continue
        paras = json.load(open(HERE / f'in/{work}.json', encoding='utf-8'))
        idx = {p['k']: i for i, p in enumerate(paras)}
        nodes = [n for p in paths for n in json.load(open(p, encoding='utf-8'))]
        for n in nodes:
            n['parent'] = REPARENT.get(n['id'], n['parent'])
        by_id = {n['id']: n for n in nodes}
        for fw, fid, en in FIXES:
            if fw == work:
                by_id[fid]['en_draft'], by_id[fid]['en'] = by_id[fid]['en'], en
        first = paras[0]
        root = {'id': 'W', 'parent': None, 'en': head or 'ROOT HEADING WANTED', 'la': first['la'].split('.')[0],
                'said': first['k'], 'first': first['k'], 'ibi': None, 'lectio': first['lectio'], 'broad': True}
        kids = {}
        for i, n in enumerate(nodes):
            kids.setdefault(n['parent'], []).append((idx[n['first']], i, n))
        out = []

        def walk(n, depth):
            n['depth'] = depth
            out.append(n)
            for _, _, c in sorted(kids.get(n['id'], [])):
                walk(c, depth + 1)
        walk(root, 0)
        lost = len(nodes) + 1 - len(out)
        dst = HERE / f'{work}.json'
        dst.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', str(HERE / 'check.py'), work, str(dst)], capture_output=True, text=True)
        a = subprocess.run([sys.executable, '-I', str(HERE / 'anchor.py'), work, str(dst)], capture_output=True, text=True)
        anchored = dst.with_suffix('.anchored.json')
        anchored.replace(dst)
        print(f'{work}: {len(out)} nodes, {lost} not reached from the root; check: {r.stdout.strip().splitlines()[0]}'
              f'{"" if r.returncode == 0 else " ... " + str(len(r.stdout.splitlines())) + " problems"}; {a.stdout.strip().split(": ", 1)[1]}')


if __name__ == '__main__':
    main(set(sys.argv[1:]))
