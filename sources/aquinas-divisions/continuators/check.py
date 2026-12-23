"""python3 -I check.py <Work> <out.json> --lectures 2.3,2.4 [--context ID,ID] : prints OK, or every problem (exit 1).

../check.py's checks on a continuator's outline, against in/<Work>.json here, and besides:
- `by` on every part (whose division it is), and it is the author of the part's own paragraph;
- `ibi` found in `said` or in `first` (the later authors often give the lemma only where the part opens);
- every lecture named has at least one part that begins in it, and no part lies outside the lectures named;
- a listed part (`arg`) headed only by its place; no two headings alike under one parent;
- headings of the kind the owner rejects ("... stated", "The doubt raised", "Statement of ...").
- in <out>.notes.json beside it, if there is one: the quotation found, a kind the brief names, and a pointer's `en` and `under`.
Refuses an empty list, or lectures the work does not have.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('check1', HERE.parent / 'check.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
flat = base.flat
ORD = r'(?:First|Second|Third|Fourth|Fifth|Sixth|Seventh|Eighth|Ninth|Tenth|Eleventh|Twelfth|Thirteenth|Fourteenth|Fifteenth|Sixteenth|Seventeenth|Eighteenth|Nineteenth|Twentieth)'
VERB = r'(?:stated|raised|given|set out|set down|shown|proposed|posed|put forward|presented|expounded|made plain|explained|pursued|introduced|laid down|determined|touched on|resumed|added|answered|solved)'
REJECT = re.compile(rf"\b{VERB}(?:$|:|,| and\b)|^(?:Statement|Presentation|Exposition|Proposal|Introduction|Setting out|Explanation) of\b|^(?:The )?(?:argument|doubt|question|solution|intention|conclusion|proof|example|opinion|reason)s?$|^He\b|\bAristotle|\bthe Philosopher\b", re.I)


class Here:   # ../check.py reads <here>/in/<Work>.json, ours, and <here>/lectures.json, its own
    def __truediv__(self, x):
        return HERE.parent / x if x == 'lectures.json' else HERE / x


def problems(work, out, lectures, context=('W',)):
    paras = json.load(open(HERE / f'in/{work}.json', encoding='utf-8'))
    text = {p['k']: p for p in paras}
    if not out:
        return ['empty: nothing checked']
    bad = []
    unknown = set(lectures) - {p['lectio'] for p in paras}
    if unknown or not lectures:
        return [f'no such lectures: {sorted(unknown)}' if unknown else 'no lectures named']
    # ../check.py looks for `ibi` in `said` only: give it a copy with the cues found in `first` taken out.
    plain = []
    for n in out:
        c, ibi = dict(n), n.get('ibi')
        if ibi and not any(flat(ibi) in flat(text[k]['la']) for k in (n.get('said'), n.get('first')) if k in text):
            bad.append(f"{n.get('id')}: ibi found neither in {n.get('said')} nor in {n.get('first')}: {ibi!r}")
        c['ibi'] = None
        plain.append(c)
    import contextlib
    import io
    import tempfile
    base.HERE = Here()
    with tempfile.NamedTemporaryFile('w', suffix='.json', encoding='utf-8') as t:
        json.dump(plain, t)
        t.flush()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            base.main([work, t.name, '--context', ','.join(context), '--listed-parts', 'yes', '--books', 'none'])
    bad += [x for x in buf.getvalue().strip().splitlines() if x != 'OK' and not x.startswith('no lectio of books')]
    seen = set()
    for n in out:
        t, first = n.get('id'), text.get(n.get('first'))
        if first and n.get('by') != first['by']:
            bad.append(f"{t}: by {n.get('by')!r}, but {n['first']} is {first['by']}'s")
        if first and first['lectio'] not in lectures:
            bad.append(f"{t}: begins in {first['lectio']}, outside the lectures named")
        en = n.get('en') or ''
        if n.get('arg'):
            if not re.fullmatch(rf'{ORD}(?: [a-z]+)+', en):
                bad.append(f'{t}: a listed part is headed only by its place, not {en!r}')
        elif REJECT.search(en):
            bad.append(f'{t}: a heading of the rejected kind: {en!r} (if the act or word is truly the matter, add "ok": why)') if not n.get('ok') else None
        if len(en.split()) > 16:
            bad.append(f'{t}: {len(en.split())} words in the heading')
        if (n.get('parent'), en) in seen:
            bad.append(f'{t}: the same heading as a sibling: {en!r}')
        seen.add((n.get('parent'), en))
    begun = {text[n['first']]['lectio'] for n in out if n.get('first') in text}
    bad += [f'{lec}: no part begins in it' for lec in lectures if lec not in begun]
    return bad


KINDS = {'pointer', 'corollary', 'closing', 'doubt', 'exposition', 'beyond', 'mismatch'}


def note_problems(work, notes, ids):
    text = {p['k']: p['la'] for p in json.load(open(HERE / f'in/{work}.json', encoding='utf-8'))}
    bad = []
    for i, n in enumerate(notes):
        t = f"note {i} ({n.get('k')})"
        if n.get('k') not in text or not n.get('la') or flat(n['la']) not in flat(text[n['k']]):
            bad.append(f'{t}: la not found: {n.get("la")!r}')
        if n.get('kind') not in KINDS:
            bad.append(f'{t}: kind {n.get("kind")!r}')
        if n.get('kind') == 'pointer' and (not n.get('en') or n.get('under') not in ids):
            bad.append(f'{t}: a pointer needs `en`, and `under`, the id of the part it stands in')
    return bad


def main(argv):
    work, path = argv[0], argv[1]
    opts = dict(zip(argv[2::2], argv[3::2]))
    out = json.load(open(path, encoding='utf-8'))
    bad = problems(work, out, [x for x in opts.get('--lectures', '').split(',') if x], ['W'] + [x for x in opts.get('--context', '').split(',') if x])
    beside = Path(path).with_suffix('.notes.json')
    if beside.exists():
        bad += note_problems(work, json.load(open(beside, encoding='utf-8')), {n.get('id') for n in out})
    print('\n'.join(bad) or 'OK')
    print(f"{len(out)} parts, {sum(1 for n in out if n.get('broad'))} broad, {sum(1 for n in out if n.get('arg'))} listed", file=sys.stderr)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
