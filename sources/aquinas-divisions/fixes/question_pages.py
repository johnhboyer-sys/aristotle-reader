"""One page for each general question: python3 -I question_pages.py -> ../page/q1/index.html .. q5 (not tracked).

Each page holds one question: a sentence, the Latin, each choice as an outline, and one line of recommendation. The outlines
are not written by hand: each answer in questions.json is applied to the draft, and the parts named in ROWS are read from
the tree that comes out. Each page saves to its own database: rulings/<q1..q5> {choice, at}.
"""
import contextlib
import io
import json
import sys
import tempfile
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import assemble  # noqa: E402
import page  # noqa: E402

# question: (number and title for the owner, the question, the work, the parts to show, a line he would not expect)
ASK = {
    'q1': ('14. A counted argument Aquinas divides further',
           'When Aquinas counts his arguments and then divides one of them, how is that one shown?', 'Meta',
           lambda i: i.startswith('M3:0.1.1.2.2.3.1.2.3.1'),
           'C would take 431 parts out of the outlines.'),
    'q2': ('15. Parts finished by another hand',
           'When Aquinas announces parts that he never reached, and another author wrote them, how are they shown?', 'GC',
           lambda i: i in ('2', '2.1', '2.1.1', '2.1.1.1', '2.1.1.2', '2.1.q2.1', '2.q2.1'),
           'Nobody continued one part, on Metaphysics XIII, so even under B it reads “not reached by Aquinas”.'),
    'q3': ('16. A closing summary he does not announce',
           'When Aquinas notes that Aristotle sums up, but his division never counted it, is the summary a part?', 'Sens',
           lambda i: i in ('2.1.1', '2.1.1.1', '2.1.1.2', '2.1.1.2.1', '2.1.1.2.2', '2.1.1.2.3', '2.1.1.q3.1.2.15'),
           'A also takes out 8 such summaries that the drafts made parts, and keeps Metaphysics 1.9.12, because he divides that one himself.'),
    'q4': ('17. The plan of Metaphysics XI–XII',
           'Aquinas’s plans for these two books do not agree: which one does the outline follow?', 'Meta',
           lambda i: i in ('M4:2', 'M4:2.q4.1', 'M4:2.1', 'M4:2.1.1', 'M4:2.1.2', 'M4:2.1.3', 'M4:2.2', 'M4:2.2.1', 'M4:2.2.2',
                           'M4:2.2.2.1', 'M4:2.2.2.2', 'M4:2.2.2.2.1', 'M4:2.2.2.2.2'),
           'B splits Book XII’s own division between the two parts, and the reviewer leaned to A.'),
    'q5': ('18. The English for “enunciatio”', 'Which English word stands for “enunciatio” in the headings of the Peri hermeneias?', 'Int',
           lambda i: i in ('W', '2.2.1', '2.2.2', '2.2.2.1.2', '2.2.2.1.2.1', '2.2.2.1.3.1'),
           'Under A, the headings that already begin “Statement of” are reworded, so that the word has one sense.'),
}


def tree(work, answer, questions):
    """the work's rows as the drafts page shows them, with its nodes, after this answer (None: the draft)"""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / 'out').mkdir()
        taken = [{'take': answer, 'by': 'John', 'date': '2026-01-01', 'where': 'a drawing, not a ruling'}] if answer else []
        for name, data in (('findings', []), ('applied', taken), ('questions', questions)):
            (t / f'{name}.json').write_text(json.dumps(data), encoding='utf-8')
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            code = assemble.main({work}, fixes=t, dest=t / 'out')
        if code:
            sys.exit(f'{answer}: {said.getvalue()}')
        nodes = json.load(open(t / f'out/{work}.json', encoding='utf-8'))
    paras = json.load(open(HERE.parent / f'in/{work}.json', encoding='utf-8'))
    return nodes, page.rows(work, nodes, paras)


def outline(work, answer, questions, shown, draft):
    nodes, rows = tree(work, answer, questions)
    old = {n['id']: (n['en'], n['parent'], bool(n.get('arg'))) for n in draft}
    now = {n['id'] for n in nodes}
    items = [(n, r, '') for n, r in zip(nodes, rows) if shown(n['id'])]
    lost = [n for n in draft if shown(n['id']) and n['id'] not in now]
    if lost and all(n['id'] in old for n, _, _ in items):   # dropped parts are drawn, struck out, where they stood
        order = [n['id'] for n in draft]
        items = sorted(items + [(n, None, 'gone') for n in lost], key=lambda x: order.index(x[0]['id']))
    above = {n['id']: n['parent'] for n, _, _ in items} | {n['id']: n['parent'] for n in nodes}
    seen, out = {n['id'] for n, _, _ in items}, []
    for n, r, mark in items:
        d, p = 0, above.get(n['id'])
        while p:
            d, p = d + (p in seen), above.get(p)
        moved = old.get(n['id']) != (n['en'], n['parent'], bool(n.get('arg')))
        where = '' if r is None else r[2] if n['broad'] or n.get('reached') else r[3]
        out.append([d, n['en'], where, mark or ('new' if moved else ''), int(bool(n['broad']))])
    return out


def main():
    questions = json.load(open(HERE / 'questions.json', encoding='utf-8'))
    template = (HERE / 'question-template.html').read_text(encoding='utf-8')
    for q in json.load(open(HERE / 'questions-shown.json', encoding='utf-8')):
        title, ask, work, shown, note = ASK[q['id']]
        draft = tree(work, None, questions)[0]
        opts = [{'k': o['k'], 'label': o['label'], 'rows': outline(work, q['id'][1] + o['k'], questions, shown, draft)} for o in q['opts']]
        data = {'id': q['id'], 'opts': opts}
        latin = ''.join(f'<p><span class="k">{escape(k)}</span> <span lang="la">{escape(t)}</span></p>' for k, t in q['latin'])
        text = template.replace('/*DATA*/', json.dumps(data, ensure_ascii=False).replace('<', '\\u003c'))
        for k, v in (('TITLE', escape(title)), ('ASK', escape(ask)), ('LATIN', latin),
                     ('REC', escape(f'I recommend {q["rec"][0]}. {q["rec"][1]}')), ('NOTE', escape(note))):
            text = text.replace('{{' + k + '}}', v)
        out = HERE.parent / 'page' / q['id']
        out.mkdir(parents=True, exist_ok=True)
        (out / 'index.html').write_text(text, encoding='utf-8')
        print(title)
        for o in opts:
            print(' ', o['k'], o['label'])
            for d, h, w, m, b in o['rows']:
                print('    ' + '  ' * d, h, '|', w, '|', m)


if __name__ == '__main__':
    main()
