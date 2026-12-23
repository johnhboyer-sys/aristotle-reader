"""Join each work's draft files into one tree: python3 -I assemble.py -> <Work>.json here, and the counts.

The root W gets the heading its drafting agent proposed. Children are ordered by the paragraph where their exposition
begins, so the parts of several files fall into place. Repairs between files, each from the agents' reports:
Meta-3's top node (VII-XII, announced at 6.1.1) hangs under M2:0.2.2, as 6.1.1 divides it, not under M2:0.
Headings from grok/fixes.json replace the drafts' (the draft heading kept as en_draft).
Then the owner's rulings, from fixes/applied.json (fixes/structure.py says how); a part they change carries `fixed`.
Then check.py over the whole work, and the Bekker anchoring of anchor.py. If a ruling cannot be applied, or a part is
lost, or the check fails, the work's file is left as it was and the script exits 1.
"""
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'fixes'))   # python3 -I leaves this directory out
import structure  # noqa: E402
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


def one(work, rulings, taken, dest):
    """Assemble one work; returns (1 if it was not written, what to say)."""
    head, files = WORKS[work]
    paths = [HERE / f'out/{f}.json' for f in files]
    if not all(p.exists() for p in paths):
        return 1, f'{work} waiting for {[p.name for p in paths if not p.exists()]}'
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
    nodes.insert(0, root)
    try:
        touched = structure.apply(nodes, [(ref, ops) for ref, w, ops in rulings if w == work], paras)
    except structure.Refused as e:
        return 1, f'{work}: REFUSED {e}'
    kids = {}
    for i, n in enumerate(nodes):
        kids.setdefault(n['parent'], []).append((len(paras) if n.get('unreached') else idx[n['first']], i, n))
    out = []

    def walk(n, depth):
        n['depth'] = depth
        n.setdefault('by', 'Thomas Aquinas')   # whose division this is
        out.append(n)
        for _, _, c in sorted(kids.get(n['id'], [])):
            walk(c, depth + 1)
    walk(root, 0)
    lost = len(nodes) - len(out)
    dst = Path(dest) / f'{work}.json'
    with tempfile.TemporaryDirectory() as tmp:
        new = Path(tmp) / f'{work}.json'
        new.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        opts = ['--listed-parts', 'yes'] if '1A' in taken else []
        r = subprocess.run([sys.executable, '-I', str(HERE / 'check.py'), work, str(new), *opts], capture_output=True, text=True)
        if r.returncode or lost:
            return 1, f'{work}: NOT WRITTEN, {lost} parts not reached from the root\n' + (r.stdout.strip() or r.stderr.strip())
        a = subprocess.run([sys.executable, '-I', str(HERE / 'anchor.py'), work, str(new)], capture_output=True, text=True, check=True)
        dst.write_bytes(new.with_suffix('.anchored.json').read_bytes())
    return 0, (f'{work}: {len(out)} nodes, {lost} not reached from the root, {len(set(touched))} changed by rulings; '
               f'check: {r.stdout.strip().splitlines()[0]}; {a.stdout.strip().split(": ", 1)[1]}')


def main(only=None, fixes=None, dest=HERE):
    """fixes: the folder of rulings (tests give their own); dest: where the trees are written."""
    try:
        rulings, taken = structure.load(*([fixes] if fixes else []))
    except structure.Refused as e:
        print('REFUSED', e)
        return 1
    print(f'{len(taken)} rulings to apply' if taken else 'no rulings to apply: the drafts as they are')
    works = [w for w in WORKS if not only or w in only]
    with ThreadPoolExecutor(max_workers=4) as pool:   # each work is its own files
        done = list(pool.map(lambda w: one(w, rulings, taken, dest), works))
    for _, text in done:
        print(text)
    if not works:
        print('no such work: nothing assembled')
    return 1 if not works or any(bad for bad, _ in done) else 0


if __name__ == '__main__':
    sys.exit(main(set(sys.argv[1:])))
