"""The owner's taps -> applied.json: python3 -I take.py SAVED.json DATE [--write]

SAVED.json holds what the question pages (rulings) and the cards page (findings, bulk) saved, put together by hand: {"rulings": {"q1": {"choice": "A"}}, "findings": {"EN-1_3": {"choice":
"accept"}}, "bulk": {"EN": {"ids": [...]}}}. Without --write it only says what it would take. A finding's own ruling stands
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


def main(argv):
    read = lambda p: json.load(open(p, encoding='utf-8'))
    applied = read(HERE / 'applied.json')
    new, left = take(read(argv[0]), argv[1], read(HERE / 'findings.json'), read(HERE / 'questions.json'), applied)
    print(f'{len(new)} to take: {[e["take"] for e in new]}')
    print('\n'.join(f'{why}: {refs}' for why, refs in left.items() if refs) or 'none left')
    if '--write' in argv:
        (HERE / 'applied.json').write_text(json.dumps(applied + new, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        print('written to applied.json; now run assemble.py')


if __name__ == '__main__':
    main(sys.argv[1:])
