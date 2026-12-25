"""John's ruling on R4 (2026-12-24, provisional), written into waiting.yaml from choices.json. Run once after waiting.py, then apply.py.
usage (repo root): PIPELINE_PYTHON docs/bekker-rehearsal/r4/settle.py
A number is marked "R4, provisional" and stands on the rule's word (the percentage) or the readers' (the line's own first words). One whose
word would meet or pass a neighbour's, and one that could not be settled, stays where it stood and goes on waiting on R4."""
import json, sys
from collections import Counter
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
sys.path[:0] = ['pipeline', str(HERE.parent)]
import apply as A
import rulings as R
choices = json.loads((HERE / 'choices.json').read_text(encoding='utf-8'))
text = A.WAITING.read_text(encoding='utf-8')
head = [l for l in text.split('\n') if l.startswith('#')]
entries, tally = yaml.safe_load(text), Counter()
doc, files = A.load_config()
if not doc['moved_lines_in']:
    sys.exit('run it with moved_lines_in: true, so that every translation is there')
for f in files:
    mine = [e for e in entries if e['dir'] == f['dir']]
    if not any(e['waits_on'] == 'R4' for e in mine):
        continue
    rows = [dict(r, bekker=str(r['bekker'])) for r in yaml.safe_load(Path('sources', f['dir'], 'anchors.yaml').read_text(encoding='utf-8'))]
    asked = {f"{f['dir']} {e['bekker']}": choices[f"{f['dir']} {e['bekker']}"]['take'] for e in mine if e['waits_on'] == 'R4' and choices[f"{f['dir']} {e['bekker']}"]['take'] != 'today'}
    notes = R.place_waiting(f, rows, A.prose_of(f), mine, {'numbers': asked}, set())
    kept = {n.split(':')[0].strip(): n for n in notes if 'KEPT' in n}
    for e in mine:
        if e['waits_on'] != 'R4':
            continue
        c = choices[f"{f['dir']} {e['bekker']}"]
        e['by'] = c['by']
        if 'score' in c:
            e['score'] = c['score']
        if e['bekker'] in kept:
            print(f['dir'], kept[e['bekker']].strip())
            e['by'] = 'neighbour in the way'
        elif c['take'] != 'today':
            e['waits_on'], e['stands'] = 'R4, provisional', c['take']
        tally[e['waits_on'], e['stands'], e['by']] += 1
head = [h for h in head if 'provisional' not in h] + ['# "R4, provisional": John ruled on it on 2026-12-24, "Best we have so far that is." `stands` is where it went; `by` how; `score` is explained in README.md.']
A.WAITING.write_text('\n'.join(head) + '\n' + ''.join('- { ' + ', '.join(f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in e.items()) + ' }\n' for e in entries), encoding='utf-8')
print(*(f'{n:4}  {k}' for k, n in sorted(tally.items())), sep='\n')
