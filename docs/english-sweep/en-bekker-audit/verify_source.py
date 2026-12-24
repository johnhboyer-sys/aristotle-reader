"""Every proposed phrase against the pipeline's own prose of each translation (run from the repo root): python3 docs/english-sweep/en-bekker-audit/verify_source.py"""
import re, sys
sys.path.insert(0, 'pipeline')
import yaml
from pathlib import Path
from aristotle_pipeline import stage1_ostwald, stage1_ross
H = Path('docs/english-sweep/en-bekker-audit'); ok = True
def ostwald():
    prose, *_, titles = stage1_ostwald.parse_ostwald(Path('sources/ostwald/ostwald-ethics.md')); stage1_ostwald.renumber_by_book(prose, titles, {})
    return {k: stage1_ostwald._without_refs(t)[0] for k, t in prose.items()}
def ross():
    from aristotle_pipeline.align.reference import default_target
    return default_target('EN')[1]
for name, f in (('ostwald', ostwald), ('ross', ross)):
    prose = {k: re.sub(r'\[\^[^\]]+\]|\[\[[^\]]+\]\]', '', t) for k, t in f().items()}; E = yaml.safe_load(open(H / f'anchors-{name}-proposed.yaml', encoding='utf-8')); bad, last, back = [], (0, 0, -1), []
    for e in E:
        rx = r'\s+'.join(re.escape(w) for w in e['at'].split()); hits = [(k[0], k[1], m.start()) for k, t in prose.items() for m in re.finditer(rx, t)]
        if len(hits) != 1: bad.append((e['bekker'], len(hits), e['at'])); continue
        if hits[0] <= last: back.append(e['bekker'])
        last = hits[0]
    print(name, len(E), 'phrases; not found exactly once', bad, '; out of order', back); ok = ok and E and not bad and not back
sys.exit(not ok)
