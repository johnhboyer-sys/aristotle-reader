"""Carry the gloss maps' anchors over the moved English breaks: each stays on its letter, in the chapter that has it now.
usage (repo root): PIPELINE_PYTHON docs/english-sweep/chapter-breaks/carry_gloss.py COMMIT      the last commit before the breaks moved; once"""
import bisect, json, subprocess, sys, tempfile
from pathlib import Path
import yaml
sys.path[:0] = ['pipeline']
from aristotle_pipeline import stage1_archive as S
base = sys.argv[1]
tmp = tempfile.mkdtemp()
tar = subprocess.run(['git', 'archive', base, 'sources'], capture_output=True, check=True).stdout
subprocess.run(['tar', '-x', '-C', tmp], input=tar, check=True)
now = S.SOURCES_DIR
seen = set()
for man in sorted(Path('manifests').glob('*.yaml')):
    m = yaml.safe_load(man.read_text(encoding='utf-8'))
    for slot, cfg in (m.get('english') or {}).items():
        for c in cfg if isinstance(cfg, list) else [cfg]:
            p = Path('alignment-results') / str(c.get('id')) / f"{m['work']['id']}_{c.get('id')}_gloss_map.json"
            if not c.get('dir') or c.get('file') or not p.exists() or p in seen:
                continue
            conf = dict(c, books=c.get('books', 1))
            S.SOURCES_DIR = Path(tmp, 'sources')
            old = S._load_prose(conf)
            S.SOURCES_DIR = now
            new = S._load_prose(conf)
            moved = [k for k in old if old[k] != new.get(k)]
            if not moved:
                continue
            seen.add(p)
            g = json.loads(p.read_text(encoding='utf-8'))
            if stale := [k for k in old if f'{k[0]}:{k[1]}' in g and abs(len(old[k]) - g[f'{k[0]}:{k[1]}']['ross_len']) > 4]:
                print(p, 'did not fit its text before this either, left alone:', stale[:4])
                continue
            for book in sorted({b for b, _ in moved}):
                keys = [k for k in sorted(old) if k[0] == book]
                where = lambda prose: [(k, i) for k in keys for i, ch in enumerate(prose[k]) if not ch.isspace()]
                a, b = where(old), where(new)
                assert ''.join(old[k][i] for k, i in a) == ''.join(new[k][i] for k, i in b), (p, book)
                lists = {k: [] for k in keys}
                for k in keys:
                    e = g.get(f'{k[0]}:{k[1]}')
                    if not e:
                        continue
                    assert abs(len(old[k]) - e['ross_len']) <= 4, (p, k)
                    for x in e['anchors']:
                        k2, i2 = b[min(bisect.bisect_left(a, (k, x['offset'])), len(b) - 1)]
                        lists[k2].append(dict(x, offset=i2))
                for k in keys:
                    e = g.get(f'{k[0]}:{k[1]}')
                    if e and k in moved:
                        e['ross_len'] += len(new[k]) - len(old[k])
                        e['anchors'] = lists[k]
            text = p.read_text(encoding='utf-8')
            indent = 2 if text.startswith('{\n  "') else 1 if text.startswith('{\n "') else None
            p.write_text(json.dumps(g, ensure_ascii='\\u' in text, indent=indent) + ('\n' if text.endswith('\n') else ''), encoding='utf-8')
            print(p, 'chapters', len(moved))
