"""python3 -I corrections.py -> headings.json: the second reader's changes (review/), and the few made on top of them.

A `change` in review/ is taken as it stands, unless DECIDED below says otherwise. A `doubtful` one is not applied: it is
listed in DOUBTFUL.md. EXTRA are changes no review asked for by itself: one English word for one Latin word across the
runs, and corrections of sense. Each entry has the drafted heading, so assemble.py stops if a draft has changed since.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = [('Int', 'Int', 'Int'), ('Cael', 'Cael', 'Cael'), ('GC', 'GC', 'GC'), ('Mete', 'Mete', 'Mete')] + [('Pol', f'Pol-{i}', f'Pol-{i}') for i in range(1, 6)]
DECIDED = {}   # id: heading to use in place of the reviewer's
EXTRA = {
    'A:3.2.2.2.2.2.1.1.3.2': ('Red, green, and blue from refraction growing weaker with distance', 'He glosses halurgus himself: "halurgum, id est caeruleum" (3.6.4).'),
    'A:4': ('Things generated deep in the earth by alteration: minerals and metals', '"Fossils" would be read in the modern sense; "fossibilia" are whatever is dug up, stones and colored earths.'),
    'A:4.1': ('Distinction of minerals and metals by the twofold exhalation in the earth', 'As A:4.'),
    'A:4.2': ('Causes of minerals and metals', 'As A:4.'),
    'A:4.2.1': ('Cause of minerals (_fossibilia_): the dry exhalation kindled by heat', 'As A:4.'),
    'C:1.1': ('Likeness of finite universal enunciations to indefinite ones',
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
    'C:1.2': ('Unlikeness of finite universal enunciations to indefinite ones: the truth of diagonal enunciations',
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
    'C:1.3': ('Number of the oppositions among finite universal enunciations: two',
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
    'C:2.2': ('No more oppositions of enunciations than those already distinguished',
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
    'C:7.2': ('Dependence of the question of contrary enunciations on another, about opinions',
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
    'P1:2.2.2.2.2': ('Whether rule is distributed by excess in any of the goods that make up the city',
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
    'P2:1.2.1.1.2.2': ('The several kinds of democracy, oligarchy, and aristocracy, in general and one by one',
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
    'P2:1.2.1.1.2.2.2': ('The kinds of democracy, oligarchy, and aristocracy one by one',
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
    'P2:1.2.1.1.2.2.2.1.1.1.a5.1.2.2': ('How the demagogues bring about democracy that rules by decree',
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
    'P2:1.2.1.4.2.2.3.2.1.1.1.1.1': ("The five matters of oligarchy's excluding laws: assembly, magistracies, judgment, arms, and exercise",
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
    'P2:1.2.1.4.2.2.3.2.1.1.1.1.2': ("Oligarchy's excluding laws on each of the five matters",
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
    'P3:2.1.2.1.2.2.2.2.2.1.2.3': ('Comparison with the free and venerable: the tyrant as delighting in neither',
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
    'P3:2.1.2.1.2.2.2.2.2.1.3': ('Reduction of all the modes of intensifying tyranny to three aims',
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
    'A:2.2.1.1.2.2.2.3.1': ('All other tangible qualities as reduced to hot, cold, moist, and dry',
        '"These", "this", or "them" pointed to a noun that stands only in another heading.'),
}
WORDS = [   # within the Politics: one word for one Latin word
    (r'\bliberty\b', 'freedom', 'One word for libertas, as in Aquinas\'s outline.'), (r'\bLiberty\b', 'Freedom', 'One word for libertas, as in Aquinas\'s outline.'),
    (r'\blessons?\b', None, 'One word for documentum: "precept", as in Book V.'), (r'\bLessons?\b', None, 'One word for documentum: "precept", as in Book V.')]


def main():
    out = {}
    for work, run, rev in RUNS:
        parts = json.load(open(HERE / f'drafts/{run}/{work}.json', encoding='utf-8'))
        review = {r['id']: r for r in json.load(open(HERE / f'review/{rev}.json', encoding='utf-8')) if r.get('id')}
        for n in parts:
            new, why, r = n['en'], [], review[n['id']]
            if r['verdict'] == 'change':
                new, why = DECIDED.get(n['id'], r['new']), [r['why']]
            if n['id'] in EXTRA:
                new, why = EXTRA[n['id']][0], [EXTRA[n['id']][1]]
            if work == 'Pol':
                for pat, to, reason in WORDS:
                    sub = re.sub(pat, to or (lambda m: m[0].replace('esson', 'recept').replace('lr', 'pr').replace('Lr', 'Pr')), new)
                    if sub != new:
                        new, why = sub, why + [reason]
            if new != n['en']:
                out.setdefault(work, []).append({'id': n['id'], 'old': n['en'], 'new': new, 'why': ' '.join(why)})
    (HERE / 'headings.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print({w: len(v) for w, v in out.items()})


if __name__ == '__main__':
    main()
