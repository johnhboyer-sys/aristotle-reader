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
OPENS = re.compile(r'^(To |In |Of |From |Among |By |With |Through )?(Whether|Why|How|What|Which|Where|When|Who|Whom)\b', re.I)
WORDS = ('ask', 'tell', 'fix')


def faults(e, old, opens):
    """What is wrong with the fields of a first reading."""
    m = e.get('mode')
    if m not in ('problem', 'answer', 'none'): return ['no mode']
    has = {x for x in WORDS if e.get(x)}
    out = []
    if m == 'none':
        if opens: out.append('opens with a question word, so problem or answer')
        if has - {'fix'}: out.append('mode none takes no ask or tell')
    else:
        if not e.get('mode_la'): out.append('no Latin for the mode')
        if 'ask' not in has or 'fix' in has: out.append('needs ask, and no fix')
        if m == 'problem' and 'tell' in has: out.append('problem mode takes the question alone')
        if m == 'answer' and 'tell' not in has and (not e.get('no_tell') or old.startswith('Whether')): out.append('answer mode needs tell')
        if e.get('ask') and not OPENS.search(e['ask']) and not re.search('[Qq]uestion|[Dd]oubt', e['ask']) and old != e['ask']: out.append(f'ask does not ask: {e["ask"]}')
        if e.get('tell') and OPENS.search(e['tell']) and e['tell'].startswith('Whether'): out.append(f'tell asks: {e["tell"]}')
    if has & {'tell', 'fix'} and not e.get('la'): out.append('no Latin for tell or fix')
    if ({e.get('ask', old), e.get('fix', old)} != {old}) and not e.get('why'): out.append('no reason for the change')
    return out


def main(files):
    bad, note, n = [], [], 0
    for f in files:
        kind, name = re.fullmatch(r'(out|check)-(.+)\.json', Path(f).name).groups()
        es = json.load(open(H / Path(f).name, encoding='utf-8'))
        items = packs.share(name)
        first = {}
        if kind == 'check':
            first = {(e['work'], e['id']): e for e in json.load(open(H / f'out-{name}.json', encoding='utf-8'))}
            items = [h for h in items if packs.judged(first[h['work'], h['id']])]
        want, got = [(h['work'], h['id']) for h in items], [(e['work'], e['id']) for e in es]
        if sorted(want) != sorted(got):
            bad.append(f'{f}: not the marked headings once each; missing {[x for x in want if x not in got][:5]}, extra {[x for x in got if x not in want][:5]}, twice {[x for x in set(got) if got.count(x) > 1][:5]}')
        now = {(h['work'], h['id']): h['new'] for h in packs.HEADS}
        whole = {(e['work'], e['id']): (first.get((e['work'], e['id']), {}) | {k: x for k, x in e.items() if x}) for e in es}
        for w in dict.fromkeys(e['work'] for e in es):
            W = packs.Work(w)
            la = flat(' '.join(p['la'] for p in W.ps))
            for e in (e for e in es if e['work'] == w):
                n, k = n + 1, (w, e['id'])
                t, old = ' '.join(k), now.get(k, '')
                if kind == 'check':
                    if e.get('verdict') == 'fine': continue
                    if e.get('verdict') != 'fault' or not e.get('why') or not e.get('la') or not any(e.get(x) for x in (*WORDS, 'mode')):
                        bad.append(f'{t}: no verdict, or a fault without reason, Latin, or a change'); continue
                    if e.get('mode') and e['mode'] != first[k]['mode']:   # what the new mode has no place for falls away
                        for x in {'problem': ('tell', 'no_tell', 'fix'), 'answer': ('fix',), 'none': ('ask', 'tell')}[e['mode']]: whole[k].pop(x, None)
                r = whole[k]
                bad += [f'{t}: {x}' for x in faults(r, old, bool(OPENS.search(old)))]
                bad += [f'{t}: the Latin quoted is not in the text: {e[x][:60]}' for x in ('la', 'mode_la') if e.get(x) and flat(e[x]) not in la]
                up = W.by[e['id']]['parent']
                near = [('parent', up)] + [('sibling', m['id']) for m in W.ns if m['parent'] == up and m['id'] != e['id']] + [('child', m['id']) for m in W.ns if m['parent'] == e['id']]
                for x in WORDS:
                    if not r.get(x): continue
                    if kind == 'out' or e.get(x): heading(r[x], f'{t} {x}', bad, note)
                    for rel, i in near:
                        o = whole.get((w, i), {})
                        theirs = {flat(o.get(x) or o.get('fix') or now.get((w, i)) or W.by[i]['en'])}
                        if flat(r[x]) in theirs: bad.append(f'{t}: {x} is the same as a {rel}: {r[x]}')
    print(f'{n} entries, {len(bad)} faults, {len(note)} notes', *bad[:40], *(f'note  {x}' for x in note[:40]), sep='\n')
    return 1 if bad or not n else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
