"""Headings outside the 1,128 that have the same fault or come near it: python3 -I others.py -> others.txt. A list only; nothing here is changed.
Numbered arguments ("First argument") are left out: the owner's rule has them listed so."""
import json
import re
from pathlib import Path

H = Path(__file__).resolve().parent
ROOT = H.parents[2]
BARE = re.compile(r"^(the |a |an )?((argument|proof|intention|conclusion|reason|solution|determination|exposition|demonstration|refutation|objection|reply)s?)( itself| in detail| brought)?$|^(proof|reason|exposition|demonstration) (of|for) (the )?(thesis|proposition|minor|major|intention|truth|opinion|solution|difference)$|^refutation of the opinion$", re.I)
ACT = re.compile(r"^(the )?(determination|exposition|conclusion|reason|intention|link|statement|manifestation|pursuit)s?\b( of| to| for|:)|\b(stated|concluded|shown|made plain|explained|raised|proved|excluded|determined|assigned)\b", re.I)
# named by the drafters, and not caught by the patterns
NAMED = {'Meta': ['M2:0'], 'GC': ['2.1.1.1.3.2'], 'Cael': ['2.1.1.2.2.2.2.2', '2.3.2.1.1.2.1.1.1.2'],
         'EN': ['E3:2.2.2.2.1.2.2.2.3', 'E3:2.3.2.3.2', 'E3:2.3.1.1.2.1.1.2.2.2']}


def main():
    new = {(h['work'], h['id']) for h in json.load(open(H / 'headings.json', encoding='utf-8'))}
    kinds = {'A bare name of a step': [], 'Opens with an act, or has an act word': [], 'Named by a drafter for another reason (too long, or near its parent)': []}
    for w in 'Int APo Phys Cael GC Mete Sens Mem Meta EN Pol'.split():
        for n in json.load(open(ROOT / f'{w}.json', encoding='utf-8')):
            if (w, n['id']) in new or not n['parent']:
                continue
            k = 0 if BARE.search(n['en']) else 1 if ACT.search(n['en']) else 2 if n['id'] in NAMED.get(w, []) else None
            if k is not None:
                list(kinds.values())[k].append(f'{w} {n["first"]}  {n["en"]}  [{n["id"]}]')
    (H / 'others.txt').write_text('\n\n'.join(f'{k}: {len(v)}\n' + '\n'.join(v) for k, v in kinds.items()) + '\n', encoding='utf-8')
    print({k: len(v) for k, v in kinds.items()})


if __name__ == '__main__':
    main()
