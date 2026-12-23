"""python3 -I test_structure.py : tests the rulings mechanism (structure.py, ../assemble.py, ../check.py). Exit 1 on a failure.

Each case is a folder of rulings of its own, assembled into a folder of its own, so nothing here is written. A good
change must land where it says and nowhere else; each bad one must be refused, for the reason named, with no file
written. The last cases take the real questions.json and findings.json with every answer.
"""
import contextlib
import io
import itertools
import json
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import assemble  # noqa: E402
import take  # noqa: E402

BASE = json.load(open(HERE.parent / 'Mem.json', encoding='utf-8'))
NODE = {n['id']: n for n in BASE}
P = '2.2.2.2.1.1'          # Mem II.5-6, "Manner of recollecting as to the things recollected"
LAST = '2.2.2.3'
RULING = {'by': 'John', 'date': '2026-01-01', 'where': 'a test'}


def new(**change):
    n = {'id': f'{P}.t1', 'parent': P, 'en': 'Summary', 'la': 'Ultimo autem epilogat', 'said': '2.6.13', 'first': '2.6.13',
         'ibi': None, 'broad': False}
    return {'op': 'add', 'node': {**n, **change}}


def heading(i, to, was=None):
    return {'op': 'set', 'id': i, 'was': {'en': was or NODE[i]['en']}, 'to': {'en': to}}


ARG = next(n['id'] for n in BASE if n.get('arg'))
UNDER_ARG = {'op': 'add', 'node': {'id': f'{ARG}.t', 'parent': ARG, 'en': 'A step', 'broad': False, 'ibi': None,
                                   **{k: NODE[ARG][k] for k in ('la', 'first')}, 'said': NODE[ARG]['first']}}
UNDER_ARG['node']['la'] = next(p['la'] for p in json.load(open(HERE.parent / 'in/Mem.json', encoding='utf-8'))
                               if p['k'] == NODE[ARG]['first'])[:40]
STUB = {'op': 'add', 'node': {'id': f'{P}.s', 'parent': P, 'en': 'A part not reached', 'la': 'Ultimo autem epilogat', 'said': '2.6.13',
                              'first': None, 'ibi': None, 'broad': False, 'unreached': True, 'mark': 'not reached by Aquinas'}}

# what it is, the finding's steps, words the refusal must hold (None: must be applied)
CASES = [
    ('a good heading', [heading(P, 'A new heading')], None),
    ('a good new part', [new()], None),
    ('a good move', [{'op': 'move', 'id': LAST, 'was': NODE[LAST]['parent'], 'to': '2.2'}], None),
    ('a good drop', [new(), {'op': 'drop', 'id': f'{P}.t1', 'was': {'en': 'Summary'}}, heading(P, 'A new heading')], None),
    ('a good part never reached', [STUB], None),
    ('a part sent to a lecture that is Aquinas\'s own', [{**STUB, 'node': {**STUB['node'], 'lecture': '1.1'}}], 'not one by another hand'),
    ('a part sent to a lecture that does not exist', [{**STUB, 'node': {**STUB['node'], 'lecture': '9.9'}}], 'not one by another hand'),
    ('a heading that is not there', [heading(P, 'New', was='Some other heading')], 'not'),
    ('a heading that would not change', [heading(P, NODE[P]['en'])], 'would not change'),
    ('a part that is not there', [{'op': 'move', 'id': '9.9', 'was': '2', 'to': '2.2'}], 'not in the tree'),
    ('an id already used', [new(id='2.2')], 'already used'),
    ('a parent that is not there', [new(parent='9.9')], 'not in the tree'),
    ('Latin that is not in the paragraph', [new(la='Ultimo autem non epilogat')], 'is not in 2.6.13'),
    ('a cue that is not in the paragraph', [new(ibi='haec non sunt')], 'is not in 2.6.13'),
    ('a paragraph that does not exist', [new(said='9.9.9')], 'is no paragraph'),
    ('a part with no heading', [new(en='')], 'no heading'),
    ('a field nobody knows', [new(colour='red')], 'unknown field'),
    ('a sibling that is not there', [{**new(), 'before': '2'}], 'is no sibling'),
    ('a part under itself', [{'op': 'move', 'id': '2.2', 'was': '2', 'to': P}], 'under itself'),
    ('a move from the wrong parent', [{'op': 'move', 'id': P, 'was': '2', 'to': '2.2'}], 'hangs under'),
    ('a drop that would lose parts', [{'op': 'drop', 'id': '2.2', 'was': {'en': NODE['2.2']['en']}}], 'still has parts under it'),
    ('a drop of the wrong heading', [{'op': 'drop', 'id': ARG, 'was': {'en': 'Something else'}}], 'is headed'),
    ('a step nobody knows', [{'op': 'rename', 'id': P}], 'unknown step'),
    ('no steps', [], 'nothing to apply'),
    ('a good step, then a bad one', [heading(P, 'A new heading'), new(parent='9.9')], 'not in the tree'),
    ('a broad part under one that is not', [new(parent=f'{P}.2', broad=True)], 'broad, but its parent'),
    ('a part before its parent begins', [new(first='2.1.1', said='2.1.1', la='Sicut')], 'before its parent'),
    ('a part under a listed argument, not ruled', [UNDER_ARG], 'child of the listed argument'),
    ('a part under one never reached', [STUB, new(parent=f'{P}.s')], 'a part never reached'),
]
# what it is, the entries of applied.json, words of the refusal
ENTRIES = [
    ('no such finding', [{'take': 'Nemo#1', **RULING}], 'no such finding'),
    ('nobody ruled', [{'take': 'T#1'}], 'no ruling'),
    ('another ruled', [{'take': 'T#1', **RULING, 'by': 'Claude'}], 'no ruling'),
    ('no date', [{'take': 'T#1', **RULING, 'date': 'today'}], 'no ruling'),
    ('no place', [{'take': 'T#1', **RULING, 'where': ''}], 'no ruling'),
    ('one finding twice', [{'take': 'T#1', **RULING}] * 2, 'applied twice'),
    ('one question answered twice', [{'take': '1A', **RULING}, {'take': '1B', **RULING}], 'already answered'),
    ('a finding that falls away with an answer', [{'take': 'T#1', **RULING}, {'take': '1B', **RULING}], 'falls away'),
    ('an answer that changes nothing', [{'take': '1B', **RULING}], None),
    ('a part under a listed argument, ruled by 1A', [{'take': 'T#2', **RULING}, {'take': '1A', **RULING}], None),
    ('one step he turned down', [{'take': 'T#3', **RULING, 'but': [LAST]}], None),
    ('a turned-down step that is not there', [{'take': 'T#3', **RULING, 'but': ['9.9']}], 'turned down, but not among'),
    ('every step turned down', [{'take': 'T#3', **RULING, 'but': [P, LAST]}], 'nothing to apply'),
    ('the owner\'s own words', [{'take': 'T#1', **RULING, 'ops': [heading(P, 'His own heading')]}], None),
]


def run(findings, applied, questions=None, only=('Mem',)):
    """(exit code, what was printed, the trees written)"""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / 'out').mkdir()
        for name, data in (('findings', findings), ('applied', applied), ('questions', questions or {})):
            (t / f'{name}.json').write_text(json.dumps(data), encoding='utf-8')
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            code = assemble.main(set(only), fixes=t, dest=t / 'out')
        return code, said.getvalue(), {p.stem: json.load(open(p, encoding='utf-8')) for p in (t / 'out').glob('*.json')}


def judge(name, words, code, said, trees):
    if words is None:
        return None if code == 0 and trees else f'{name}: should have been applied: {said.strip()[-300:]}'
    if code == 0 or trees:
        return f'{name}: should have been refused, and was applied'
    return None if words in said else f'{name}: refused for another reason: {said.strip()[-300:]}'


def case(job):
    kind, i = job
    if kind == 'step':
        name, ops, words = CASES[i]
        code, said, trees = run([{'finding': 'T#1', 'work': 'Mem', 'ops': ops}], [{'take': 'T#1', **RULING}])
        bad = judge(name, words, code, said, trees)
        if not bad and words is None:   # it changed what it names and nothing else
            named = {s.get('id') or s['node']['id'] for s in ops}
            strip = lambda n: {k: v for k, v in n.items() if k not in ('depth', 'fixed', 'from', 'from_how')}
            now = {n['id']: strip(n) for n in trees['Mem']}
            old = {n['id']: strip(n) for n in BASE}
            diff = {k for k in now.keys() | old.keys() if now.get(k) != old.get(k)}
            if not diff or not diff <= named:
                bad = f'{name}: changed {sorted(diff)}, and named {sorted(named)}'
        return bad
    if kind == 'entry':
        name, applied, words = ENTRIES[i]
        findings = [{'finding': 'T#1', 'work': 'Mem', 'ops': [heading(P, 'New')], 'when': {'1B': []}},
                    {'finding': 'T#2', 'work': 'Mem', 'ops': [UNDER_ARG]},
                    {'finding': 'T#3', 'work': 'Mem', 'ops': [heading(P, 'New'), heading(LAST, 'Newer')]}]
        return judge(name, words, *run(findings, applied, {'1A': {'ops': {}}, '1B': {'ops': {}}}))
    findings, questions, heads = (json.load(open(HERE / f'{f}.json', encoding='utf-8')) for f in ('findings', 'questions', 'headings/ready'))
    answers = set(i)
    ready = [f for f in findings if f['verdict'] in ('right', 'doubtful') and (f['ops'] or not f.get('headings'))]   # the rest is with the headings
    done = {e['take'] for e in json.load(open(HERE / 'applied.json', encoding='utf-8')) if e['take'] in questions}
    heads = heads if done <= answers else []   # they were drafted on the answers already given
    findings += heads
    take = [f for f in ready if not any(set(k.split('+')) <= answers and not v for k, v in f.get('when', {}).items())]
    applied = [{'take': x, **RULING} for x in (*i, *(f['finding'] for f in take), *(h['finding'] for h in heads))]
    code, said, trees = run(findings, applied, questions, only=assemble.WORKS)
    if code or len(trees) != len(assemble.WORKS):
        return f'{i} with {len(take)} findings: ' + '\n'.join(x for x in said.splitlines() if 'check: OK' not in x)[-600:]
    now = {(w, n['id']): n['en'] for w, t in trees.items() for n in t}
    lost = [(h['work'], o['id']) for h in heads for o in h['ops'] if (h['work'], o['id']) in now and not {'5A', '5B'} & answers and now[h['work'], o['id']] != o['to']['en']]
    if lost:
        return f'{i}: new headings that are not there: {lost[:9]}'
    left = [n['en'] for n in trees['Int'] if 'nunciation' in n['en']]
    if left and '5C' not in answers:
        return f'{i}: the old word is left in {left}'
    return None


def taps():
    """what the page saved -> entries: a rejection stands before a bulk tap, a finding that falls away is left, a stranger stops it"""
    findings = [{'finding': f'T#{i}', 'verdict': 'question' if i == 4 else 'right', 'when': {'1B': []} if i == 3 else {}} for i in range(1, 5)]
    saved = {'rulings': {'q1': {'choice': 'B'}}, 'bulk': {'Mem': {'ids': ['T_1', 'T_2', 'T_3', 'T_4']}}, 'findings': {'T_2': {'choice': 'reject'}}}
    new, left = take.take(saved, '2026-01-01', findings, {'1B': {}}, [])
    if [e['take'] for e in new] != ['1B', 'T#1'] or list(left.values()) != [['T#2'], ['T#3'], ['T#4']]:
        return [f'taps: {new} {left}']
    try:
        take.take({'findings': {'T_9': {'choice': 'accept'}}}, '2026-01-01', findings, {}, [])
    except SystemExit:
        ready = [{'work': 'Phys', 'ops': [{'id': 'P1:1'}, {'id': 'P1:2'}, {'id': 'P1:3'}]}, {'work': 'EN', 'ops': [{'id': 'E1:1'}]}]
        saved = {'no': {'Phys_P1_1': {'no': True}, 'Phys_P1_2': {'no': False}, 'EN_E1_1': {'no': True}}, 'ok': {'Phys': {'keys': ['Phys_P1_1', 'Phys_P1_2']}, 'EN': {'keys': []}}}
        got = take.heads(saved, '2026-01-01', ready, set())
        return [] if [(e['take'], e.get('but')) for e in got] == [('headings-Phys', ['P1:1', 'P1:3'])] else [f'taps on headings: {got}']
    return ['taps: a finding nobody knows was taken']


def main():
    before = {w: (HERE.parent / f'{w}.json').read_bytes() for w in assemble.WORKS}
    q = json.load(open(HERE / 'questions.json', encoding='utf-8'))
    by = {}
    for a in q:
        by.setdefault(a[0], []).append(a)
    if not by:
        print('questions.json holds no answers: the real rulings were not tried')
        return 1
    # each answer once with every finding, the answers of the different questions side by side
    real = [tuple(v[i % len(v)] for v in by.values()) for i in range(max(map(len, by.values())))]
    done = {e['take'][0]: e['take'] for e in json.load(open(HERE / 'applied.json', encoding='utf-8')) if e['take'] in q}
    rest = [[done[k]] if k in done else v for k, v in by.items()]
    real += [t for t in itertools.product(*rest) if t not in real]   # what is still open, every way, with the new headings too
    jobs = [('step', i) for i in range(len(CASES))] + [('entry', i) for i in range(len(ENTRIES))] + [('real', r) for r in real]
    with ProcessPoolExecutor(3) as pool:
        bad = [b for b in pool.map(case, jobs) if b] + taps()
    if any((HERE.parent / f'{w}.json').read_bytes() != b for w, b in before.items()):
        bad.append('a tree in the folder itself was changed')
    print('\n'.join(bad) or 'OK')
    good = sum(1 for c in CASES + ENTRIES if c[2] is None)
    print(f'{len(CASES)} steps and {len(ENTRIES)} entries tried, {good} to be applied and {len(CASES) + len(ENTRIES) - good} to be '
          f'refused; every answer with every finding, in {len(real)} sets of answers: {real}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
