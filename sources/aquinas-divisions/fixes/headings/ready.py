"""The new headings as entries that ../structure.py can apply: python3 -I ready.py -> ready.json. Run it after answers/merge.py: it takes
the shorter headings John chose the manner of (answers/headings.json), not the longer ones here.

One entry to a work, "headings-Phys", with a step for each heading. If question 5 is answered, the heading takes the word it
chooses. Nothing here is applied until ../applied.json names it, with John's ruling.
"""
import json
from pathlib import Path

H = Path(__file__).resolve().parent
WORD = {'5A': [('nunciations', 'statements'), ('nunciation', 'statement')], '5B': [('nunciations', 'nunciative speeches'), ('nunciation', 'nunciative speech')]}


def word(text, answer):
    for a, b in WORD[answer]:
        for e in 'Ee':
            text = text.replace(e + a, (b[0].upper() if e == 'E' else b[0]) + b[1:] if answer == '5A' else e + b)
    return text


def main():
    new = json.load(open(H / 'answers/headings.json', encoding='utf-8'))
    questions = json.load(open(H.parent / 'questions.json', encoding='utf-8'))
    out = []
    for w in dict.fromkeys(h['work'] for h in new):
        mine = [h for h in new if h['work'] == w]
        step = lambda h, was, to: {'op': 'set', 'id': h['id'], 'was': {'en': was}, 'to': {'en': to}}
        e = {'finding': f'headings-{w}', 'work': w, 'verdict': 'headings', 'ops': [step(h, h['old'], h['new']) for h in mine]}
        for a in WORD:
            asked = {o['id']: o['to']['en'] for o in questions[a]['ops'].get(w, []) if o['op'] == 'set' and 'en' in o['to']}
            if asked:
                e.setdefault('when', {})[a] = [step(h, asked.get(h['id'], h['old']), word(h['new'], a)) for h in mine]
        out.append(e)
    (H / 'ready.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print({e['finding']: len(e['ops']) for e in out})


if __name__ == '__main__':
    main()
