"""Build page/rulings.html: four open questions on the division, each shown on the real outline in every form, for John to rule by tapping.
Runs page.py first (same folder, same inputs) for its tree, labels and lecture ranges. Taps are saved to the artifact's db, rulings/q1..q4."""
import json, os, html, re
here = os.path.dirname(os.path.abspath(__file__))
ns = {'__file__': f'{here}/page.py', '__name__': 'page'}
exec(open(f'{here}/page.py', encoding='utf-8').read(), ns)
byid, kids, order, ref, label, H, E = ns['byid'], ns['kids'], ns['order'], ns['ref'], ns['label'], ns['H'], html.escape
A = {p['n']: p for p in json.load(open(f'{here}/../../aquinas-de-anima.json'))}

def bkids(o): return [k for k in kids.get(o['id'], []) if k['broad']]
def bdepth(o):  # depth in the broad outline as page.py draws it: the root's children are 0
    d, p = 0, o
    while byid[p['parent']]['parent'] is not None: d += 1; p = byid[p['parent']]
    return d
def bindex(o): return bkids(byid[o['parent']]).index(o)
def line(o, ind, extra=''):
    return f'<li style="--d:{ind}"><span class="lab">{label(bdepth(o), bindex(o))}</span><div><span class="h">{H(o["en"])}</span>{extra} <span class="r">{ref(o)}</span></div></li>'

# Q2: the deepest stretch of the outline, sight to voice in Book II, drawn three ways
sens = byid['II.2.2.2.1.2.1.2.1.2']; sound = byid['II.2.2.2.1.2.1.2.1.2.2']; voice = byid['II.2.2.2.1.2.1.2.1.2.2.2']
chain, p = [], voice
while p['parent'] is not None: chain.insert(0, p); p = byid[p['parent']]
show = {o['id'] for o in chain} | {k['id'] for k in bkids(sens)} | {k['id'] for k in bkids(sound)}
seq = [o for o in order if o['id'] in show]
deep = max(bdepth(o) for o in seq) + 1
CAP = 6
q2 = {
 'A': ''.join(line(o, bdepth(o)) for o in seq),
 'B': ''.join(line(o, min(bdepth(o), CAP - 1)) for o in seq),
 'C': ''.join(line(o, bdepth(o)) for o in seq if bdepth(o) < CAP),
}

# Q1: series Aquinas counts that are not arguments
def cut(n, a, b):
    s = A[n]['la']; i = s.index(a); j = s.index(b, i) + len(b); return E(s[i:j])
def series(pid, count, listed):  # count: where Aquinas counts the series himself
    o = byid[pid]; rows = f'<li class="p"><span class="h">{H(o["en"])}</span> <span class="r">n. {o["first"]}</span><p class="la">n. {count[0]}: {cut(*count)}</p></li>'
    if listed: rows += ''.join(f'<li class="a"><span class="h">{H(k["en"])}</span> <span class="r">{k["from"]} · n. {k["first"]}</span></li>' for k in kids[pid] if k.get('arg'))
    return rows
Q1S = [('III.3.1.1.1.1.3.1', (720, 'Movet autem primo duas dubitationes', 'quarum prima talis est')),
       ('II.2.2.2.1.2.1.2.1.2.2.2.2.2.2', (478, 'signum huius est duplex', 'Unum, quia')),
       ('II.2.1.1.1.1.1', (214, 'Circa primum innuit tres divisiones', 'quarum prima est'))]
q1 = {'A': ''.join(series(i, c, True) for i, c in Q1S), 'B': ''.join(series(i, c, False) for i, c in Q1S)}

# Q4: the count in the heading of every numbered list. Count wording drafted for the three shown; the rest follow once ruled.
NUM = ['', '', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten']
Q4 = {'I.2.2.1.1.1.2.1.2': None, 'I.2.2.1.2.1.1': None, 'I.2.2.2.1': None}
def counted(o):
    n = sum(1 for k in kids[o['id']] if k.get('arg')); w = o['en']
    if w.startswith('Objections'): return f'{NUM[n]} objections{w[len("Objections"):]}'
    if w.startswith('Arguments'): return f'{NUM[n]} arguments{w[len("Arguments"):]}'
    raise ValueError(w)
def q4rows(withcount):
    r = ''
    for i in Q4:
        o = byid[i]; args = [k for k in kids[i] if k.get('arg')]
        r += f'<li class="p"><span class="h">{H(counted(o) if withcount else o["en"])}</span> <span class="r">n. {o["first"]}</span></li>'
        r += f'<li class="a"><span class="h">{" · ".join(E(k["en"]) for k in args[:2])}{" · … · " + E(args[-1]["en"]) if len(args) > 2 else ""}</span></li>'
    return r
q4 = {'A': q4rows(False), 'B': q4rows(True)}

# Q3: where the intellective part hangs, n. 309 against n. 565
top, sensp, hid, intel, loco = byid['II.2.2.2.1'], byid['II.2.2.2.1.2'], byid['S2'], byid['III.3'], byid['III.4']
veg = byid['II.2.2.2.1.1']
def t(o, d, lab): return f'<li style="--d:{d}"><span class="lab">{lab}</span><div><span class="h">{H(o["en"])}</span> <span class="r">n. {o["first"]}</span></div></li>'
q3 = {
 'A': t(top, 0, '') + t(veg, 1, 'A.') + t(sensp, 1, 'B.') + t(hid, 2, '…') + ''.join(t(k, 3, f'{i+1}.') for i, k in enumerate(bkids(hid))) + t(intel, 1, 'C.') + t(loco, 1, 'D.'),
 'B': t(top, 0, '') + t(veg, 1, 'A.') + t(sensp, 1, 'B.') + t(hid, 2, '…') + ''.join(t(k, 3, f'{i+1}.') for i, k in enumerate(bkids(hid))) + t(intel, 3, '3.') + t(loco, 1, 'C.'),
}
L309 = cut(309, 'Prima dividitur in partes quatuor', 'ibi, de movente autem, quod forte animae sit')
L565 = cut(565, 'Dividitur ergo pars ista in partes tres', 'ibi, de parte autem animae')

Q = [
 ('q1', 'Other series Aquinas counts', 'Divisions, conclusions, impediments, signs, questions, middle terms, and doubts: 18 items in Books II and III.',
  [('A', 'Listed one by one, like the arguments', q1['A']), ('B', 'Named in the heading only', q1['B'])], 'A', 'list'),
 ('q2', 'How deep the outline is drawn', f'Here the outline runs {deep} levels deep (Book II, the chain down to voice); Berquist’s runs 5. Each level steps right, so on a phone the deepest headings start halfway across. The question: what to do below the sixth level.',
  [('A', 'As now: every level steps right', q2['A']), ('B', 'Every heading kept; below the sixth level they stop stepping right, and only the letter shows the level', q2['B']), ('C', 'Headings below the sixth level left out of this outline; they appear in each lecture’s own division further down the page', q2['C'])], 'B', 'broad'),
 ('q3', 'Where the intellective part hangs', f'<span class="lq">n. 309: {L309}</span><span class="lq">n. 565: {L565}</span>',
  [('A', 'n. 309: the third of four treatises (as now)', q3['A']), ('B', 'n. 565: the third part of the section that opens Book III', q3['B'])], 'A', 'broad'),
 ('q4', 'The count in the heading', 'Every heading over a numbered list; three shown.',
  [('A', 'As now', q4['A']), ('B', 'The count in every such heading', q4['B'])], 'B', 'list'),
]
secs = []
for qid, title, lede, opts, sug, cls in Q:
    tabs = ''.join(f'<button type="button" class="tab" data-o="{o}" aria-pressed="{str(i == 0).lower()}">{o}{" · suggested" if o == sug else ""}</button>' for i, (o, _, _) in enumerate(opts))
    pics = ''.join(f'<div class="pic" data-o="{o}"{"" if i == 0 else " hidden"}><p class="cap">{E(cap)}</p><ol class="{cls}">{body}</ol><button type="button" class="rule" data-o="{o}">Rule {o}</button></div>' for i, (o, cap, body) in enumerate(opts))
    secs.append(f'<section id="{qid}" data-q="{qid}"><h2>{E(title)}</h2><p class="lede">{lede}</p><div class="tabs" role="group">{tabs}</div>{pics}<p class="got" aria-live="polite"></p></section>')
page = open(f'{here}/rulings-template.html', encoding='utf-8').read().replace('{{SECS}}', '\n'.join(secs))
os.makedirs(f'{here}/page', exist_ok=True)
open(f'{here}/page/rulings.html', 'w', encoding='utf-8').write(page)
print('wrote page/rulings.html', len(page), 'deep', deep)
