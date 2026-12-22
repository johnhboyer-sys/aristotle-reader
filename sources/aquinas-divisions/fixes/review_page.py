"""The page on which the owner rules: python3 -I review_page.py -> ../page/review/index.html, cards.json (not tracked).

The questions, each with its choices drawn as outlines (questions-shown.json) and the number of parts each choice touches
(counted from questions.json), then a card for each finding that no question settles: where it stands, the Latin,
what is there now, what would stand there, and what is recommended. The page saves to its own database:
rulings/<q1..q5> {choice}, findings/<ref, with _ for #> {choice: accept|reject}, bulk/<work> {ids}: one tap for
all the findings of a work it names. A finding's own ruling stands before a bulk one. take.py turns them into applied.json.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from page import ROMAN, WORKS  # noqa: E402

FIELDS = {'la': 'Words quoted', 'ibi': 'Cue', 'said': 'Where he says it', 'first': 'Where the part begins',
          'broad': 'In the broad outline', 'arg': 'Listed in a counted series', 'unsure': 'Doubt noted'}
NUM = 'no one two three four five six seven eight nine ten eleven'.split()


def load(name):
    return json.load(open(HERE / name, encoding='utf-8'))


def place(work, k):
    if k.startswith('pr'):
        return 'Prooemium'
    b, l, *_ = k.split('.')
    unit = 'cap.' if work == 'Mete' else 'lect.'
    return f'{unit} {l}' if work in ('Sens', 'Mem') else f'Book {ROMAN[int(b)]}, {unit} {l}'


def say(v):
    return {True: 'yes', False: 'no', None: 'none'}.get(v, v) if isinstance(v, (bool, type(None))) else v


def lines(ops, nodes):
    """[what, now, proposed] for each step, in words"""
    head = {i: n['en'] for i, n in nodes.items()}
    head.update({o['node']['id']: o['node']['en'] for o in ops if o['op'] == 'add'})
    out = []
    for o in ops:
        if o['op'] == 'add':
            n = o['node']
            out.append([f'New part{", listed" if n.get("arg") else ""}, under “{head[n["parent"]]}”', None, n['en']])
        elif o['op'] == 'drop':
            out.append(['Part dropped', head[o['id']], None])
        elif o['op'] == 'move':
            out.append([f'“{head[o["id"]]}” moved', f'under “{head[o["was"]]}”', f'under “{head[o["to"]]}”'])
        else:
            if 'en' in o['to']:
                out.append(['Heading', o['was']['en'], o['to']['en']])
            for f, what in FIELDS.items():
                if f in o['to']:
                    of = '' if 'en' in o['to'] else f' of “{head[o["id"]]}”'
                    out.append([what + of, say(o['was'][f]), say(o['to'][f])])
    return out


def effect(ops):
    n = {'headings changed': set(), 'parts added': set(), 'parts dropped': set(), 'parts moved': set()}
    every = set()
    for w, steps in ops.items():
        for o in steps:
            key = (w, o.get('id') or o['node']['id'])
            every.add(key)
            what = {'add': 'parts added', 'drop': 'parts dropped', 'move': 'parts moved'}.get(o['op'])
            if what or 'en' in o['to']:
                n[what or 'headings changed'].add(key)
    if not every:
        return 'Changes nothing in the drafts.'
    word = lambda c, s: f'{c} {s.replace("parts", "part").replace("headings", "heading") if c == 1 else s}'
    bits = ', '.join(word(len(v), k) for k, v in n.items() if v)
    works = f'{NUM[len(ops)]} work{"s" if len(ops) > 1 else ""}'
    return f'Touches {word(len(every), "parts")} in {works}' + (f': {bits}.' if bits else '.')


def main():
    findings, questions, shown = load('findings.json'), load('questions.json'), load('questions-shown.json')
    review = {f['n']: f for f in json.load(open(HERE.parent / 'review/findings.json', encoding='utf-8'))}
    for q in shown:
        settles = sum(1 for f in findings if str(f.get('question')) == q['id'][1])
        q['settles'] = settles
        for o in q['opts']:
            o['effect'] = effect(questions[q['id'][1] + o['k']]['ops'])
    cards = []
    for work, title in WORKS:
        nodes = {n['id']: n for n in json.load(open(HERE.parent / f'{work}.json', encoding='utf-8'))}
        for f in findings:
            if f['work'] != work or f['verdict'] == 'question':
                continue
            r = review[f['finding']]
            la, seen = [[r['key'], r['la']]], r['la']
            for o in f['ops']:
                n = o.get('node') or o.get('to')
                if isinstance(n, dict) and n.get('la') and n['la'] not in seen:
                    la.append([n.get('said') or nodes[o['id']]['said'], n['la']])
                    seen += ' ' + n['la']
            cards.append({'id': f['finding'].replace('#', '_'), 'ref': f['finding'], 'work': work, 'title': title,
                          'place': place(work, r['key']), 'group': 'judge' if f['verdict'] != 'right' else work,
                          'yes': f['verdict'] == 'right' or f.get('lean') == 'accept', 'doubt': f['verdict'] == 'doubtful',
                          'why': f['reason'], 'la': la, 'steps': lines(f['ops'], nodes),
                          'gone': [k for k, v in f.get('when', {}).items() if not v]})
    waiting = [f['finding'] for f in findings if f['verdict'] == 'question' and not f.get('question')]
    if waiting or len(cards) + sum(q['settles'] for q in shown) != len(findings):
        sys.exit(f'{len(findings)} findings, and {len(cards)} cards + {[q["settles"] for q in shown]} settled by a question')
    out = HERE.parent / 'page/review'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'cards.json').write_text(json.dumps({'questions': shown, 'cards': cards}, ensure_ascii=False, separators=(',', ':')),
                                    encoding='utf-8')
    (out / 'index.html').write_text((HERE / 'review-template.html').read_text(encoding='utf-8'), encoding='utf-8')
    print(f'{len(shown)} questions settle {sum(q["settles"] for q in shown)} findings; {len(cards)} cards, '
          f'{sum(1 for c in cards if c["group"] == "judge")} of them to judge; {(out / "cards.json").stat().st_size} bytes')


if __name__ == '__main__':
    main()
