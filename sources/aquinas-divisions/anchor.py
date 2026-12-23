"""Give each drafted part a Bekker reference: python3 -I anchor.py <Work> <out.json> [...] -> prints the counts;
writes <out>.anchored.json beside each input.

A part's `ibi` cue quotes Aristotle's Latin where the part begins. It is looked for in Moerbeke's Latin
(../moerbeke/<Work>.json, blocks as aquinas.cc sets them, each with aquinas.cc's Bekker reference for the block's
start): words levelled for spelling, the cue's first four words (fewer if it is shorter) as a run. Parts are taken
in text order. A hit in a block of the part's own lectio (aquinas.cc's lecture label, where it numbers lectures as
Corpus Thomisticum does), else of the lectio where the part is announced, is taken first, the next one after the last
block found; failing both, the first hit within 40 blocks after the last block found. `from` is the reference of the block holding the cue (or of the nearest block before it with one): the
start of the block, not the line of the cue, so it is approximate. A part with no cue, or whose cue is not found,
takes the reference of its first child that has one, else its parent's; `from_how` says which.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
WINDOW = 40   # blocks ahead of the last one found, where the lecture labels do not match Aquinas's


def norm_words(s):
    t = unicodedata.normalize('NFKD', s)
    t = ''.join(c for c in t if not unicodedata.combining(c)).lower()
    t = t.replace('j', 'i').replace('v', 'u').replace('ae', 'e').replace('oe', 'e').replace('y', 'i').replace('h', '')
    t = re.sub(r'(.)\1', r'\1', t)
    return re.findall(r'[a-z]+', t)


def main(argv):
    work, files = argv[0], argv[1:]
    paras = json.load(open(HERE / f'in/{work}.json', encoding='utf-8'))
    idx = {p['k']: i for i, p in enumerate(paras)}
    blocks = json.load(open(HERE.parent / f'moerbeke/{work}.json', encoding='utf-8'))
    words = [norm_words(b['la']) for b in blocks]
    labels = []
    for b in blocks:
        x, y = re.findall(r'\d+', b['book']), re.findall(r'\d+', b['lecture'])
        labels.append(f"{x[0] if x else 'pr'}.{y[0] if y else '0'}")
    refs, last = [], ''
    for b in blocks:
        last = b['ref'] or last
        refs.append(last)
    for f in files:
        out = json.load(open(f, encoding='utf-8'))
        order = sorted((i for i in range(len(out)) if not out[i].get('unreached')), key=lambda i: (idx[out[i]['first']], i))
        cursor, found = 0, {}
        for i in order:
            cue = norm_words(out[i].get('ibi') or '')[:4]
            if not cue:
                continue
            hits = [j for j, w in enumerate(words)
                    if any(w[k:k + len(cue)] == cue for k in range(len(w) - len(cue) + 1))]
            j = None
            for lec in (out[i]['lectio'], paras[idx[out[i]['said']]]['lectio']):
                same = [h for h in hits if labels[h] == lec]
                if same:
                    j = next((h for h in same if h >= cursor), same[0])
                    break
            if j is None:
                near = [h for h in hits if cursor <= h <= cursor + WINDOW]
                j = near[0] if near else None
            if j is not None:
                found[out[i]['id']] = j
                cursor = j
        by_id = {n['id']: n for n in out}
        kids = {}
        for n in out:
            kids.setdefault(n['parent'], []).append(n['id'])

        def first_child_ref(t):
            for c in kids.get(t, []):   # a part never reached is never found, and has no children
                if c in found:
                    return refs[found[c]]
                r = first_child_ref(c)
                if r:
                    return r
            return None

        how = {'cue': 0, 'child': 0, 'parent': 0, 'none': 0}
        for n in out:     # pre-order, so a parent is placed before its children
            t = n['id']
            if n.get('unreached'):     # no text of Aquinas stands under it
                n['from'], n['from_how'] = None, 'none'
            elif t in found and refs[found[t]]:
                n['from'], n['from_how'] = refs[found[t]], 'cue'
            elif (r := first_child_ref(t)):
                n['from'], n['from_how'] = r, 'child'
            elif n['parent'] in by_id and by_id[n['parent']].get('from'):
                n['from'], n['from_how'] = by_id[n['parent']]['from'], 'parent'
            else:
                n['from'], n['from_how'] = None, 'none'
            how[n['from_how']] += 1
        cues = sum(1 for n in out if n.get('ibi'))
        dst = Path(f).with_suffix('.anchored.json')
        dst.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        print(f'{f}: {len(out)} parts, {cues} with a cue, {len(found)} cues found in Moerbeke; from: {how}')


if __name__ == '__main__':
    main(sys.argv[1:])
