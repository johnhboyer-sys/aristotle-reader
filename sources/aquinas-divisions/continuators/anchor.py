"""python3 -I anchor.py <Work> <outline.json> : adds `from`, a Bekker reference, to each part (<outline>.anchored.json).

Int, Pol, GC, Mete: as ../anchor.py does, each part's lemma is looked for in Moerbeke's Latin (../../moerbeke/), and the
part takes the reference of the block that holds it: the start of the block, so it is approximate. Two things differ,
because these authors sometimes print one lemma where they announce a part and another where it opens:
- both are tried: `ibi`, and the words after "cum dicit" where the part's own paragraph opens with it;
- all the lemmas of a work are placed together, so that as many as possible stand in the order of the text. A lemma that
  could only stand out of order (one that recurs, or is misprinted) is left unplaced instead of pulling the rest with it.
`from_how`: "cue" (its own lemma placed), "child" (its first part's), "near" (the last lemma placed before it in the
text, or at the very beginning the start of its lecture), "none".
Cael: no Latin of Aristotle is printed after 302b20, so the references are real lines, from cael-bekker.json, where each
lemma was found by reading the Greek (../../../corpus/greek/Cael.tsv); `from_how` is "greek".
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('anchor1', HERE.parent / 'anchor.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
OPENS = re.compile(r'^\W*(?:\w+\s+){0,2}cum (?:dicit|autem dicit)\W+(.{5,80})', re.I)


def hits(words, cue, lo, hi):
    """Blocks lo..hi holding the longest run of the cue's first words (four, three, or two; one only if the cue is one long word)."""
    for size in (4, 3, 2) if len(cue) > 1 else (1,):
        c = cue[:size]
        if len(c) < size or size == 1 and len(c[0]) < 5:
            continue
        found = [j for j in range(lo, hi) if any(words[j][k:k + size] == c for k in range(len(words[j]) - size + 1))]
        if found:
            return found, size
    return [], 0


def place(work, out):
    text = {p['k']: p for p in json.load(open(HERE / f'in/{work}.json', encoding='utf-8'))}
    order = {k: i for i, k in enumerate(text)}
    blocks = json.load(open(HERE.parent.parent / f'moerbeke/{work}.json', encoding='utf-8'))
    words, labels, refs, last = [], [], [], ''
    for b in blocks:
        x, y = re.findall(r'\d+', b['book']), re.findall(r'\d+', b['lecture'])
        labels.append(f"{x[0] if x else 'pr'}.{y[0] if y else '0'}")
        words.append(base.norm_words(b['la']))
        last = b['ref'] or last
        refs.append(last)
    up = {n['id']: n['parent'] for n in out}

    def above(t):
        while t in up:
            t = up[t]
            yield t
    seq = sorted(range(len(out)), key=lambda i: (order[out[i]['first']], i))
    begun, cand = {}, []
    for i in seq:
        n, votes = out[i], {}
        opens = all(o in set(above(n['id'])) for o in begun.get(n['first'], []))   # nothing but its parents begins here before it
        begun.setdefault(n['first'], []).append(n['id'])
        same = [j for j, lab in enumerate(labels) if lab == n['lectio']]
        lo, hi = (max(0, same[0] - 1), same[-1] + 2) if same else (0, len(blocks))   # its lecture's text, and a block to each side
        m = OPENS.match(text[n['first']]['la']) if opens else None
        for cue in (n.get('ibi'), m and m[1]):
            found, size = hits(words, base.norm_words(cue or ''), lo, min(hi, len(blocks)))
            for j in found:
                votes[j] = votes.get(j, 0) + size / 4 / len(found) + .5
        cand.append(votes)
    # the heaviest run of placings that never goes backwards
    best = [(0, None)] * len(blocks)    # best[j]: weight of the best run ending at a block <= j
    for i, votes in zip(seq, cand):
        new = list(best)
        for j, v in votes.items():
            w = best[j][0] + v
            for k in range(j, len(blocks)):
                if w > new[k][0]:
                    new[k] = (w, (i, j, best[j][1]))
        best = new
    found, run = {}, best[-1][1]
    while run:
        found[out[run[0]]['id']] = run[1]
        run = run[2]
    kids = {}
    for n in out:
        kids.setdefault(n['parent'], []).append(n['id'])
    near, ref = {}, None
    for i in seq:
        ref = refs[found[out[i]['id']]] if out[i]['id'] in found else ref
        first = next((refs[j] for j, lab in enumerate(labels) if lab == out[i]['lectio']), None)
        near[out[i]['id']] = ref or first

    def child(t):
        for c in kids.get(t, [])[:1]:
            return refs[found[c]] if c in found else child(c)
    lemmas = 0
    for n in out:
        t = n['id']
        lemmas += bool(n.get('ibi'))
        if t in found:
            n['from'], n['from_how'] = refs[found[t]], 'cue'
        elif child(t):
            n['from'], n['from_how'] = child(t), 'child'
        else:
            n['from'], n['from_how'] = near[t], 'near' if near[t] else 'none'
    return lemmas, [n['id'] for n in out if n.get('ibi') and n['id'] not in found]


def main(work, path):
    out = json.load(open(path, encoding='utf-8'))
    if not out:
        sys.exit('no parts')
    if work == 'Cael':
        refs = json.load(open(HERE / 'cael-bekker.json', encoding='utf-8'))
        lost = [n['id'] for n in out if n['id'] not in refs]
        if lost:
            sys.exit(f'no reference for {lost[:10]}')
        for n in out:
            n['from'], n['from_how'] = refs[n['id']], 'greek'
        said = 'all from the Greek'
    else:
        lemmas, lost = place(work, out)
        how = [n['from_how'] for n in out]
        said = f'{lemmas} with a lemma, {len(lost)} of them not placed; from: { {h: how.count(h) for h in dict.fromkeys(how)} }'
        if '--list' in sys.argv:
            said += '\n' + '\n'.join(f"  {n['id']} {n['first']} {n['ibi']!r} -> {n['from']}" for n in out if n['id'] in set(lost))
    Path(path).with_suffix('.anchored.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'{path}: {len(out)} parts, {said}')


if __name__ == '__main__':
    main(*sys.argv[1:3])
