"""python3 -I assemble.py [Work ...] -> <Work>.json and <Work>.notes.json here: each continuator's division, one tree a work.

Joins the drafts (drafts/<run>/<Work>.json; never changed), hangs the top parts of a later run under the part of an
earlier one that announced them (joins.json, `within`), applies headings.json (the second reader's changes, and
American spelling), marks the parts that take up a part of Aquinas's (joins.json, `takes_up`: his id in ../<Work>.json),
runs check.py over the whole, and adds Bekker references (anchor.py). Writes nothing for a work that fails.

joins.json, for each work:
  notes:    [{k, old, en, under}]              a pointer's proposed heading, or its place, corrected (or `drop`)
  unannounced: [id]                            parts the author does not announce, kept to carry what he counts or divides beneath
                                               them, or (Meteora IV) because John ruled that such steps are parts
  settled:  [id]                               parts whose doubt a ruling of John's has settled
  within:   [{part, under, why, la, k}]        part of a later run, and the part it hangs under
  add:      [{node, before}]                   a part announced in one run whose members lie in others
  takes_up: [{part, aquinas, la, k, note}]     `la` is found in paragraph `k`; aquinas must be one he announced and left unreached
  differs:  [{aquinas, his, theirs, k, note}]  where the plans differ (`his` found in his `said`, `theirs` in `k`)
"""
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = {'Int': ['Int'], 'Cael': ['Cael'], 'Pol': ['Pol-1', 'Pol-2', 'Pol-3', 'Pol-4', 'Pol-5'], 'GC': ['GC'], 'Mete': ['Mete']}
spec = importlib.util.spec_from_file_location('ccheck', HERE / 'check.py')
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
flat = check.flat
US = {r'\b([Nn])eighbour': r'\1eighbor', r'\b([Hh])onour': r'\1onor', r'\b([Dd])efence': r'\1efense', r'\b([Cc])olour': r'\1olor', r'\b([Vv])apour': r'\1apor',
      r'\b([Ff])avour': r'\1avor', r'\b([Ll])abour': r'\1abor', r'\b([Cc])entre': r'\1enter', r'\b([Jj])udgement': r'\1udgment', r'\b([Oo])ffence': r'\1ffense', r'\b([Rr])igour\b': r'\1igor', r"’": "'"}


FORMS = {r'^The matter to be treated: ': 'Intention: ', r'^The matter and its order: ': 'Intention and order: '}   # as ../fixes/headings/ready.json words Aquinas's


def load(p, default=None):
    return json.load(open(p, encoding='utf-8')) if Path(p).exists() else default


def one(work, joins, heads):
    text = {p['k']: p['la'] for p in load(HERE / f'in/{work}.json')}
    order = {k: i for i, k in enumerate(text)}
    his = {n['id']: n for n in load(HERE.parent / f'{work}.json')}
    his_text = {p['k']: p['la'] for p in load(HERE.parent / f'in/{work}.json')}
    j, bad, nodes, notes = joins.get(work, {}), [], [], []
    for r in RUNS[work]:
        nodes += load(HERE / f'drafts/{r}/{work}.json')
        notes += load(HERE / f'drafts/{r}/{work}.notes.json', [])
    nodes = [x['node'] for x in j.get('add', [])] + nodes
    ids = {n['id']: n for n in nodes}
    if len(ids) != len(nodes):
        return [f'{work}: an id used in two runs']

    def quoted(la, k, where, texts):
        if not la or k not in texts or flat(la) not in flat(texts[k]):
            bad.append(f'{work}: {where}: not found in {k}: {la!r}')
    for x in j.get('within', []):
        if x['part'] not in ids or x['under'] not in ids:
            bad.append(f"{work}: within {x['part']} / {x['under']}: no such part")
            continue
        ids[x['part']]['parent'] = x['under']
        if x.get('la'):   # the place that announced it
            quoted(x['la'], x['k'], x['part'], text)
            ids[x['part']].update(la=x['la'], said=x['k'], ibi=x.get('ibi'))
    for x in j.get('takes_up', []):
        if x['part'] not in ids or not his.get(x['aquinas'], {}).get('unreached'):
            bad.append(f"{work}: takes_up {x['part']} / {x['aquinas']}: no such part, or not one Aquinas left unreached")
            continue
        quoted(x['la'], x['k'], x['part'], text)
        ids[x['part']].setdefault('takes_up', []).append(x['aquinas'])
    for x in j.get('differs', []):
        quoted(x['his'], x['his_k'], 'differs', his_text)
        quoted(x['theirs'], x['k'], 'differs', text)
    taken = {x['aquinas'] for x in j.get('takes_up', [])} | set(j.get('not_taken_up', {}))
    bad += [f'{work}: {i} ({n["en"]}): Aquinas left it unreached, and joins.json says nothing of it' for i, n in his.items() if n.get('unreached') and i not in taken]
    for h in heads.get(work, []):
        n = ids.get(h['id'])
        if not n or n['en'] != h['old']:
            bad.append(f"{work}: headings.json {h['id']}: the draft has {n and n['en']!r}, not {h['old']!r}")
        else:
            n['en'], n['en_draft'] = h['new'], h['old']
    for x in j.get('notes', []):   # a note's heading or place corrected
        hit = [n for n in notes if n['k'] == x['k'] and n.get('en') == x['old']]
        if len(hit) != 1:
            bad.append(f"{work}: notes {x['k']}: {len(hit)} notes headed {x['old']!r}")
        for n in hit:
            n.update({f: x[f] for f in ('en', 'under') if f in x})
            if x.get('drop'):
                notes.remove(n)
    for i in j.get('settled', []):
        ids[i].pop('unsure', None)
    for i in j.get('unannounced', []):
        if i not in ids:
            bad.append(f'{work}: unannounced {i}: no such part')
        else:
            ids[i]['unannounced'] = True
    for n in nodes:
        if not re.search(r'\w', n.get('unsure') or ''):
            n.pop('unsure', None)
        for p, q in (US | FORMS).items():
            n['en'] = re.sub(p, q, n['en'])
    kids = {}
    for i, n in enumerate(nodes):
        kids.setdefault(n['parent'], []).append((order.get(n['first'], 0), i, n))
    out = []

    def walk(p, depth):
        for _, _, n in sorted(kids.get(p, []), key=lambda x: x[:2]):
            n['depth'] = depth
            out.append(n)
            walk(n['id'], depth + 1)
    walk('W', 1)
    if len(out) != len(nodes):
        bad.append(f'{work}: {len(nodes) - len(out)} parts not reached from the top')
    who = [x['k'] for x in load(HERE.parent / 'lectures.json')[work] if set(x['authors']) - {'Thomas Aquinas'}]
    problems = check.problems(work, out, who) + check.note_problems(work, notes, set(ids))
    bad += [f'{work}: {x}' for x in problems if x != '2.10: no part begins in it']   # Mete 2.10b ends a part of Aquinas's
    if bad:
        return bad
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / f'{work}.json'
        f.write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
        a = subprocess.run([sys.executable, '-I', str(HERE / 'anchor.py'), work, str(f)], capture_output=True, text=True)
        if a.returncode:
            return [f'{work}: {a.stderr[-800:]}']
        (HERE / f'{work}.json').write_bytes(f.with_suffix('.anchored.json').read_bytes())
    notes.sort(key=lambda n: order[n['k']])
    (HERE / f'{work}.notes.json').write_text(json.dumps(notes, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f"{work}: {len(out)} parts ({sum(1 for n in out if n['broad'])} broad, {sum(1 for n in out if n.get('arg'))} listed), {len(notes)} notes; "
          f"{len(j.get('takes_up', []))} of Aquinas's parts taken up; {a.stdout.strip().split(': ', 1)[1]}")
    return []


def main(only):
    joins, heads, bad = load(HERE / 'joins.json', {}), load(HERE / 'headings.json', {}), []
    for w in RUNS:
        if not only or w in only:
            bad += one(w, joins, heads)
    print('\n'.join(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
