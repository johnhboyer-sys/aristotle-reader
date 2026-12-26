"""Steps 2 and 3 on R5 (choices.json, provisional), written into waiting.yaml. Run after waiting.py and r4/settle.py, then apply.py.
usage (repo root): PIPELINE_PYTHON docs/bekker-rehearsal/r5/settle.py
A number that was settled is marked "R5, provisional"; one that moved stands on `new`, with today's place and both old words kept beside it."""
import json, sys
from collections import Counter
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
sys.path[:0] = ['pipeline', str(HERE.parent)]
import apply as A
choices = json.loads((HERE / 'choices.json').read_text(encoding='utf-8'))
text = A.WAITING.read_text(encoding='utf-8')
head = [l for l in text.split('\n') if l.startswith('#') and 'R5, provisional' not in l]
entries, tally, used = yaml.safe_load(text), Counter(), set()
for e in entries:
    if e['waits_on'].split(',')[0] != 'R5':
        continue
    c = choices[f"{e['dir']} {e['bekker']}"]
    used.add(f"{e['dir']} {e['bekker']}")
    if c['take'] in ('moved', 'there already'):
        e['waits_on'], e['by'] = 'R5, provisional', {'2': 'clean break', '3': 'percentage'}[c['step']]
        if c['take'] == 'moved':
            e['stands'], e['new'] = 'new', c['at']
    elif c['take'] == 'left':
        e['left'] = c['why']
    tally[e['waits_on'], c['take'], c['step']] += 1
if used != set(choices):
    sys.exit(f'not on the list: {sorted(set(choices) - used)}')
head.append('# "R5, provisional": steps 2 and 3 of 2026-12-24 (r5/README.md), drawn from his taps; he has not approved the wording. `new` is where a moved one went.')
A.WAITING.write_text('\n'.join(head) + '\n' + ''.join('- { ' + ', '.join(f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in e.items()) + ' }\n' for e in entries), encoding='utf-8')
print(*(f'{n:4}  {k}' for k, n in sorted(tally.items())), sep='\n')
