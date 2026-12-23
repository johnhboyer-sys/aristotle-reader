"""The owner's taps -> applied.json: python3 -I take.py SAVED.json DATE [--write]

SAVED.json holds what the question pages (rulings) and the cards page (findings, bulk) saved, put together by hand: {"rulings": {"q1": {"choice": "A"}}, "findings": {"EN-1_3": {"choice":
"accept"}}, "bulk": {"EN": {"ids": [...]}}}. The headings page adds "no" and "ok" as it saved them: {"no": {"Phys_P1_2.2": {"no": true}},
"ok": {"Phys": {"keys": [...]}}}; a work is taken only when he accepted its rest, without what he turned down. Without --write it only says what it would take. A finding's own ruling stands
before a bulk one; a rejected finding is not taken; one that falls away with an answer, or that only an answer settles, is
named and left. Entries already in applied.json stay. assemble.py then applies them, or refuses.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def take(saved, date, findings, questions, applied):
    """(the entries to add, {why: [refs]} for what is left)"""
    if not re.fullmatch(r'\d{4}-\d\d-\d\d', date):
        raise SystemExit(f'{date}: no date')
    known = {f['finding'].replace('#', '_'): f for f in findings}
    have = {e['take'] for e in applied}
    answers = {a for a in have if a in questions} | {k[1] + v['choice'] for k, v in saved.get('rulings', {}).items()}
    strange = [a for a in answers if a not in questions]
    said = {i: 'accept' for b in saved.get('bulk', {}).values() for i in b.get('ids', [])}
    said.update({i: v['choice'] for i, v in saved.get('findings', {}).items()})
    strange += [i for i, c in said.items() if i not in known or c not in ('accept', 'reject')]
    if strange:
        raise SystemExit(f'not known: {strange}')
    new, left = sorted(answers - have), {'rejected': [], 'falls away with an answer': [], 'waits on a question': []}
    for i, f in known.items():
        gone = any(not v and set(k.split('+')) <= answers for k, v in f.get('when', {}).items())
        why = ('rejected' if said.get(i) == 'reject' else 'falls away with an answer' if gone else
               'waits on a question' if f['verdict'] == 'question' else None)
        if i in said and why:
            left[why].append(f['finding'])
        elif i in said and f['finding'] not in have:
            new.append(f['finding'])
    return [{'take': t, 'by': 'John', 'date': date, 'where': 'its question page' if t in questions else 'the cards page'} for t in new], left


def heads(saved, date, ready, have):
    """an entry for each work whose headings he accepted; "but" holds every heading of it that he did not"""
    known = {e['work']: {f'{e["work"]}_{o["id"]}'.replace(':', '_'): o['id'] for o in e['ops']} for e in ready}
    no = {k for k, v in saved.get('no', {}).items() if v.get('no')}
    ok = {w: set(v['keys']) for w, v in saved.get('ok', {}).items() if v.get('keys')}
    strange = (no | {k for ks in ok.values() for k in ks}) - {k for d in known.values() for k in d}
    if strange:
        raise SystemExit(f'not known: {sorted(strange)}')
    out = []
    for w, keys in ok.items():
        if f'headings-{w}' not in have:
            but = [i for k, i in known[w].items() if k in no or k not in keys]
            out.append({'take': f'headings-{w}', 'by': 'John', 'date': date, 'where': 'the headings page', **({'but': but} if but else {})})
    return out


def main(argv):
    read = lambda p: json.load(open(p, encoding='utf-8'))
    applied = read(HERE / 'applied.json')
    new, left = take(read(argv[0]), argv[1], read(HERE / 'findings.json'), read(HERE / 'questions.json'), applied)
    new += heads(read(argv[0]), argv[1], read(HERE / 'headings/ready.json'), {e['take'] for e in applied})
    print(f'{len(new)} to take: {[e["take"] for e in new]}')
    print('\n'.join(f'{why}: {refs}' for why, refs in left.items() if refs) or 'none left')
    if '--write' in argv:
        (HERE / 'applied.json').write_text(json.dumps(applied + new, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        print('written to applied.json; now run assemble.py')


if __name__ == '__main__':
    main(sys.argv[1:])
