"""python3 -I validate.py out-X.json | check-X.json ... Exit 1 on a fault, or if nothing was read. Notes are not faults."""
import importlib.util
import json
import re
import sys
from pathlib import Path

H = Path(__file__).resolve().parent


def load(path, name):   # both folders have a packs.py
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


short = load(H.parent / 'short/validate.py', 'short_validate')
packs = load(H / 'packs.py', 'answers_packs')
flat, heading = short.flat, short.heading
ASK = re.compile(r'^(Whether|Why|How|What|Which|Where|When|Who)\b')


def main(files):
    bad, note, n = [], [], 0
    for f in files:
        kind, name = re.fullmatch(r'(out|check)-(.+)\.json', Path(f).name).groups()
        es = json.load(open(H / Path(f).name, encoding='utf-8'))
        items = packs.share(name)
        if kind == 'check':
            chg = {(e['work'], e['id']): e['new'] for e in json.load(open(H / f'out-{name}.json', encoding='utf-8')) if e['do'] == 'change'}
            items = [h for h in items if (h['work'], h['id']) in chg]
        want, got = [(h['work'], h['id']) for h in items], [(e['work'], e['id']) for e in es]
        if sorted(want) != sorted(got):
            bad.append(f'{f}: not the marked headings once each; missing {[x for x in want if x not in got][:5]}, extra {[x for x in got if x not in want][:5]}, twice {[x for x in set(got) if got.count(x) > 1][:5]}')
        now = {(h['work'], h['id']): h['new'] for h in packs.HEADS}
        if kind == 'check':
            now |= chg
        new = {(e['work'], e['id']): e.get('new' if kind == 'out' else 'better') for e in es}
        for w in dict.fromkeys(e['work'] for e in es):
            W = packs.Work(w)
            la = flat(' '.join(p['la'] for p in W.ps))
            say = lambda i: new.get((w, i)) or now.get((w, i)) or W.by[i]['en']
            for e in (e for e in es if e['work'] == w):
                n, t, c, q = n + 1, f'{w} {e["id"]}', new[w, e['id']], e.get('la')
                old = now.get((w, e['id']), '')
                if kind == 'out':
                    if e.get('kind') not in ('question', 'answer', 'topic') or e.get('do') not in ('keep', 'change'): bad.append(f'{t}: kind or do'); continue
                    if e['do'] == 'keep' and c: bad.append(f'{t}: kept, with a new heading'); continue
                    if e['kind'] == 'question' and not ASK.search(old) and 'uestion' not in old and 'oubt' not in old: note.append(f'{t}: called a question: {old}')
                    if old.startswith('Whether') and e['kind'] != 'question': bad.append(f'{t}: "Whether" asks: {old}')
                    if e['do'] == 'keep' and e['kind'] == 'topic' and not q: continue
                    if e['do'] == 'change' and not (c and e.get('why')): bad.append(f'{t}: a change without a heading or a reason'); continue
                else:
                    if e.get('verdict') == 'fine': continue
                    if e.get('verdict') != 'fault' or not c or not e.get('why'): bad.append(f'{t}: no verdict, reason, or better heading'); continue
                if not q or flat(q) not in la: bad.append(f'{t}: the Latin quoted is not in the text')
                if not c: continue
                if flat(c) == flat(old): bad.append(f'{t}: the same as it was: {c}')
                heading(c, t, bad, note)
                up = W.by[e['id']]['parent']
                near = [('parent', up)] + [('sibling', m['id']) for m in W.ns if m['parent'] == up and m['id'] != e['id']] + [('child', m['id']) for m in W.ns if m['parent'] == e['id']]
                bad += [f'{t}: the same as a {k}: {c}' for k, i in near if flat(c) == flat(say(i))]
    print(f'{n} entries, {len(bad)} faults, {len(note)} notes', *bad[:40], *(f'note  {x}' for x in note[:40]), sep='\n')
    return 1 if bad or not n else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
