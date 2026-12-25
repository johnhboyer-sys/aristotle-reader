"""python3 -I doubtful.py -> DOUBTFUL.md: every part marked `unsure` by its drafter or `doubtful` by the second reader."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = {'Int': 'Peri hermeneias (Cajetan)', 'Cael': 'De caelo (Peter of Auvergne)', 'Pol': 'Politics (Peter of Auvergne)',
         'GC': 'De generatione (unnamed)', 'Mete': 'Meteora (unnamed)'}
out = ['# The doubtful places', '', 'Made by `doubtful.py`. "Drafter" is the reader who drafted the part, "second reader" the one who checked it against the Latin; '
       'both are Claude models. The few that matter most are in `HANDOFF-CONTINUATORS.md`. An item stays here even where the doubt was acted on.', '']
for w, name in NAMES.items():
    review = {r['id']: r for f in sorted((HERE / 'review').glob(f'{w}*.json')) for r in json.load(open(f, encoding='utf-8')) if r.get('id')}
    parts = json.load(open(HERE / f'{w}.json', encoding='utf-8'))
    rows = []
    settled = set(json.load(open(HERE / 'joins.json', encoding='utf-8')).get(w, {}).get('settled', []))
    for n in parts:
        if n['id'] in settled:   # by a ruling of John's
            continue
        r = review.get(n['id'], {})
        says = [f"Drafter: {n['unsure']}"] if n.get('unsure') else []
        if r.get('verdict') == 'doubtful':
            says.append(f"Second reader: {r['why']}" + (f" Proposes: \"{r['new']}\"." if r.get('new') else ''))
        if says:
            rows.append(f"- **{n['first']}, {n['from']}** · {n['en']} (`{n['id']}`)" + ''.join(f'\n  - {s}' for s in says))
    out += [f'## {name}: {len(rows)} of {len(parts)} parts', ''] + rows + ['']
(HERE / 'DOUBTFUL.md').write_text('\n'.join(out), encoding='utf-8')
print([x for x in out if x.startswith('## ')])
