"""Changes to the drafts that are more than a heading: the owner's rulings, applied by ../assemble.py after joining.

The drafts in ../out/ are never edited. What changes them is kept in three files here:
  findings.json   the 432 findings of ../review/, each with a verdict, a reason and the exact change it would make
  questions.json  the exact change each answer to each general question would make ("1A", "2B", ...)
  headings/ready.json   the new headings, one entry to a work ("headings-Phys"), made by headings/ready.py
  applied.json    what is applied: a list of {"take": "Phys-1#2" or "1A", "by", "date", "where"}

Only what applied.json names is applied, questions first, then findings, each in the order listed. An entry must say
who ruled, when, and where; `by` must be the owner. A finding the owner words differently carries "ops" of its own.
An entry for a work's headings may carry "but": the ids of those he turned down, which are left as they are.
An answer may change nothing ("2A": left out, as drafted); it is still recorded. A finding may carry "when": the
steps it takes instead if a question is answered so ({"5A": [...]}, or {"1B+4B": [...]} for both together). An empty
list there means the finding falls away with that answer. An answer may carry "when" too, by work: the parts 2B adds to
the Peri hermeneias are headed with the word question 5 chooses.

A change is a list of steps:
  {"op": "set",  "id", "was": {field: value}, "to": {field: value}}      null in "to" removes the field
  {"op": "move", "id", "was": parent, "to": parent}
  {"op": "add",  "node": {...}, "before": sibling id (optional)}
  {"op": "drop", "id", "was": {"en": heading}}                           its children must have been moved first
"was" is what the step expects to find. If the tree says otherwise the step is refused, so that a ruling made on one
reading of the drafts cannot land on another. Every refusal stops the whole work: nothing is half applied.
"""
import json
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = 'John'
SETTABLE = {'en', 'la', 'ibi', 'said', 'first', 'broad', 'arg', 'unsure'}
NODE = {'id', 'parent', 'en', 'la', 'said', 'first', 'ibi', 'broad', 'arg', 'unreached', 'lecture', 'mark'}


class Refused(Exception):
    pass


def flat(s):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s)).strip().lower()


def load(folder=HERE):
    """(applied entries with their steps, {ref: entry}); refuses an entry without a ruling or that names nothing."""
    applied = json.load(open(folder / 'applied.json', encoding='utf-8'))
    findings = {f['finding']: f for f in json.load(open(folder / 'findings.json', encoding='utf-8'))}
    if (folder / 'headings/ready.json').exists():
        findings.update({f['finding']: f for f in json.load(open(folder / 'headings/ready.json', encoding='utf-8'))})
    questions = json.load(open(folder / 'questions.json', encoding='utf-8'))
    out, chosen, seen, asked = [], [], set(), {}
    for e in applied:
        ref = e.get('take')
        if ref not in findings and ref not in questions:
            raise Refused(f'{ref!r}: no such finding or answer')
        if ref in seen:
            raise Refused(f'{ref}: applied twice')
        seen.add(ref)
        if e.get('by') != OWNER or not re.fullmatch(r'\d{4}-\d\d-\d\d', e.get('date') or '') or not e.get('where'):
            raise Refused(f'{ref}: no ruling (needs by {OWNER!r}, a date, and where)')
        if ref in questions:
            if ref[0] in asked:
                raise Refused(f'{ref}: question {ref[0]} is already answered {asked[ref[0]]}')
            asked[ref[0]] = ref
        else:
            f = findings[ref]
            chosen.append((ref, f, e))
    answers = set(asked.values())
    for ref in asked.values():
        q = questions[ref]
        worded = next((q['when'][a] for a in sorted(answers) if a in q.get('when', {})), {})
        for work, ops in q['ops'].items():
            out.append((ref, work, worded.get(work, ops)))
    for ref, f, e in sorted(chosen, key=lambda c: c[1].get('verdict') == 'headings'):   # after the loop: an answer may stand anywhere in the file; headings come last
        ops, without = e.get('ops', f['ops']), e.get('but')   # "but": the headings of this work he turned down
        fits = sorted((k for k in f.get('when', {}) if set(k.split('+')) <= answers), key=lambda k: -k.count('+'))
        if fits and 'ops' not in e:
            ops = f['when'][fits[0]]
            if not ops:
                raise Refused(f'{ref}: falls away, because {fits[0]} was answered')
        if without:
            if set(without) - {o.get('id') for o in ops}:
                raise Refused(f'{ref}: turned down, but not among its steps: {sorted(set(without) - {o.get("id") for o in ops})}')
            ops = [o for o in ops if o.get('id') not in without]
        if not ops:
            raise Refused(f'{ref}: nothing to apply (it waits on question {f.get("question")})')
        if f.get('verdict') == 'headings':   # a part that another ruling drops needs no heading
            dropped = {o['id'] for _, w, steps in out for o in steps if w == f['work'] and o['op'] == 'drop'}
            ops = [o for o in ops if o['id'] not in dropped]
        out.append((ref, f['work'], ops))
    return out, seen


def apply(nodes, steps, paras):
    """Apply [(ref, ops)] to one work's joined nodes, the root among them, in place; returns the ids touched."""
    idx = {p['k']: i for i, p in enumerate(paras)}
    by_id = {n['id']: n for n in nodes}
    touched = []

    def above(i):
        while i is not None and i in by_id:
            yield i
            i = by_id[i]['parent']

    def quoted(ref, n):
        if n['said'] not in idx or (n['first'] not in idx and not n.get('unreached')):
            raise Refused(f'{ref}: {n["id"]}: said {n["said"]!r} or first {n["first"]!r} is no paragraph')
        text = flat(paras[idx[n['said']]]['la'])
        for f in ('la', 'ibi'):
            if n.get(f) and flat(n[f]) not in text:
                raise Refused(f'{ref}: {n["id"]}: {f} is not in {n["said"]}: {n[f][:60]!r}')
        if not n.get('la') or not n.get('en'):
            raise Refused(f'{ref}: {n["id"]}: no heading or no Latin')
        if n.get('unreached'):
            n['lectio'] = None
        else:
            n['lectio'] = paras[idx[n['first']]]['lectio']

    for ref, ops in steps:
        if not ops:
            raise Refused(f'{ref}: no steps')
        for s in ops:
            op = s.get('op')
            if op == 'add':
                n = dict(s['node'])
                if set(n) - NODE:
                    raise Refused(f'{ref}: unknown field {sorted(set(n) - NODE)}')
                if n['id'] in by_id:
                    raise Refused(f'{ref}: id {n["id"]} is already used')
                if n['parent'] not in by_id:
                    raise Refused(f'{ref}: parent {n["parent"]} of the new part is not in the tree')
                quoted(ref, n)
                at = len(nodes)
                if s.get('before'):
                    b = by_id.get(s['before'])
                    if b is None or b['parent'] != n['parent']:
                        raise Refused(f'{ref}: {s["before"]} is no sibling of the new part')
                    at = next(i for i, m in enumerate(nodes) if m is b)
                n['fixed'] = [ref]
                nodes.insert(at, n)
                by_id[n['id']] = n
                touched.append(n['id'])
                continue
            n = by_id.get(s.get('id'))
            if n is None:
                raise Refused(f'{ref}: part {s.get("id")!r} is not in the tree')
            if op == 'set':
                if not s['to'] or set(s['to']) - SETTABLE or set(s['was']) != set(s['to']):
                    raise Refused(f'{ref}: {n["id"]}: bad fields {sorted(set(s["was"]) | set(s["to"]))}')
                for f, v in s['was'].items():
                    have = bool(n.get(f)) if f == 'arg' else n.get(f)
                    if have != v:
                        raise Refused(f'{ref}: {n["id"]}: {f} is {have!r}, not {v!r}')
                    if v == s['to'][f]:
                        raise Refused(f'{ref}: {n["id"]}: {f} would not change')
                for f, v in s['to'].items():
                    if f in ('arg', 'unsure') and not v:
                        n.pop(f, None)
                    else:
                        n[f] = v
                quoted(ref, n)
            elif op == 'move':
                if n['parent'] != s['was']:
                    raise Refused(f'{ref}: {n["id"]} hangs under {n["parent"]}, not {s["was"]}')
                if s['to'] not in by_id:
                    raise Refused(f'{ref}: {n["id"]}: new parent {s["to"]} is not in the tree')
                if n['id'] in above(s['to']):
                    raise Refused(f'{ref}: {n["id"]} cannot hang under itself')
                n['parent'] = s['to']
            elif op == 'drop':
                if n['en'] != s['was'].get('en'):
                    raise Refused(f'{ref}: {n["id"]} is headed {n["en"]!r}, not {s["was"].get("en")!r}')
                kids = [m['id'] for m in nodes if m['parent'] == n['id']]
                if kids:
                    raise Refused(f'{ref}: {n["id"]} still has parts under it: {kids}')
                nodes.remove(n)
                del by_id[n['id']]
                touched.append(n['id'])
                continue
            else:
                raise Refused(f'{ref}: unknown step {op!r}')
            n.setdefault('fixed', []).append(ref) if ref not in n.get('fixed', []) else None
            touched.append(n['id'])
    return touched
