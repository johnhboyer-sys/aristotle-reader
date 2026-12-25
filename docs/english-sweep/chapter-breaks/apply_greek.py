"""Move the Greek chapter openings of proposed-changes.json, in the manifests. usage (repo root): python3 docs/english-sweep/chapter-breaks/apply_greek.py   (once)"""
import json, re
from collections import defaultdict
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
by = defaultdict(list)
for c in json.loads((HERE / 'proposed-changes.json').read_text(encoding='utf-8'))['changes']:
    if c['change'] == 'greek start':
        by[c['work']].append(c)
for work, cs in by.items():
    for p in [q for q in (Path('manifests', f'{work}.yaml'), Path('manifests', f'{work}-public.yaml')) if q.exists()]:
        t = p.read_text(encoding='utf-8')
        ch = yaml.safe_load(t)['chapters']
        cs.sort(key=lambda c: (c['book'], int(c['chapter'])))
        if ch.get('source') == 'explicit':
            for c in cs:
                books = '(?=[^}]*book: %d\\b)' % c['book'] if any('book' in e for e in ch['list']) else ''
                pat = re.compile(r'^( +- \{%s[^}]*?\bn: %s,\s*bekker: )"([^"]+)"((?:, word: \d+)?)([^\n]*)$' % (books, c['chapter']), re.M)
                m = pat.findall(t)
                assert len(m) == 1 and m[0][1] == c['from']['bekker'], (c['ref'], m)
                t = pat.sub(lambda m: f'{m[1]}"{c["to"]["bekker"]}", word: {c["to"]["word"]}{m[4]}', t)
        else:
            rows = ''.join(f'    - {{ book: {c["book"]}, n: {c["chapter"]}, bekker: "{c["to"]["bekker"]}", word: {c["to"]["word"]} }}   # {c["to"]["text"]}; was {c["from"]["bekker"]}\n' for c in cs)
            note = '    # Openings moved on 2026-12-24 to where the translators and the Berlin edition have them: docs/english-sweep/chapter-breaks/.\n'
            block = re.search(r'^chapters:\n(?:[ ]+[^\n]*\n|\n(?=[ ]))*', t, re.M)
            b = block[0]
            if m := re.search(r'^  extra:\n(?:    [^\n]*\n)+', b, re.M):
                new = b[:m.end()] + note + rows + b[m.end():]
            else:
                new = b.rstrip('\n') + '\n  extra:\n' + note + rows
                new += '\n' * (len(b) - len(b.rstrip('\n')) - 1)
            t = t[:block.start()] + new + t[block.end():]
        after = yaml.safe_load(t)
        entries = after['chapters'].get('list') or after['chapters']['extra']
        for c in cs:
            assert [e for e in entries if str(e['n']) == c['chapter'] and e.get('book', 1) == c['book'] and e['bekker'] == c['to']['bekker'] and e['word'] == c['to']['word']], c['ref']
        p.write_text(t, encoding='utf-8')
        print(p, len(cs))
