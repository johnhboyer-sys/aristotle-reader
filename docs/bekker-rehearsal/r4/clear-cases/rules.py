"""The three "clear cases" rules for a Bekker number, by script. Tested in README.md; NOT applied to any number.
usage (repo root): PIPELINE_PYTHON docs/bekker-rehearsal/r4/clear-cases/rules.py LINKS      prints the test against John's taps
LINKS as for ../measure.py; ../links.patch writes the fields used here. Keys are the audits', the second translations' are 2-<name>."""
import json, re, sys, unicodedata
from collections import Counter
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = ['pipeline', str(ROOT), str(ROOT / 'column-starts'), str(HERE.parent)]
import apply as A
import table as T
from measure import bare, find
STEP = set('a an the of to in on for by with from at as into upon'.split())
norm = lambda w: ''.join(c for c in unicodedata.normalize('NFD', w.lower()) if c.isalpha())
POST = {norm(x) for x in "δέ δ' γάρ μέν οὖν τε τ' δή ἄρα ἄν γε γ'".split()}
CLEAN, MESSY = 2, 5


def breaks(r, drop=()):
    """(the lowest count of words on the wrong side, the word each best place stands on). Literal and loose links, lines within six."""
    rel = [[k for k in x if -6 <= k <= 6] if l and j not in drop else [] for j, (x, l) in enumerate(zip(r['rel'], r['linked']))]
    count = [sum(bool(x) and max(x) < 0 for x in rel)]
    for x in rel:
        count.append(count[-1] - (bool(x) and max(x) < 0) + (bool(x) and min(x) >= 0))
    near = [j for j, x in enumerate(rel) if x and min(map(abs, x)) <= 2]
    if not near:
        return None, []
    a, b = near[0], near[-1] + 1
    low, out, p = min(count[a:b]), [], a
    while p < b:
        if count[p] != low:
            p += 1
            continue
        q = p
        while q + 1 <= b and count[q + 1] == low:
            q += 1
        # a tie over several words: the first that renders this line, and up to three short words that open its phrase
        f = next((j for j in range(p, min(q + 1, len(rel))) if 0 in rel[j]), min(q, len(rel) - 1))
        for _ in range(3):
            if f > p and ''.join(bare(r['words'][f - 1])) in STEP:
                f -= 1
        out.append(f)
        p = q + 1
    return low, out


def closing(r):
    """The words that end a sentence at the head of the line: four at most, postpositives aside, with more after them."""
    if not r['ends'] or r['ends'][0] + 1 >= len(r['mine']):
        return None
    head = r['mine'][:r['ends'][0] + 1]
    return head if sum(norm(w) not in POST for w, _ in head) <= 4 else None


def rule(r):
    low, places = breaks(r)
    if low is None:
        return None
    if low <= CLEAN:
        return 'rule 1', low, places
    if head := closing(r):
        low2, places2 = breaks(r, {w - r['lo'] for _, ws in head for w in ws})
        if low2 is not None and low2 <= CLEAN:
            return 'rule 2', low2, places2
    if low >= MESSY and r['frac'] is not None:
        return 'rule 3', low, [r['frac'] - r['lo']]
    return 'grey', low, places


def taps(links):
    doc = yaml.safe_load((ROOT / 'files.yaml').read_text(encoding='utf-8'))
    name = {'apr': 'APr', 'apo': 'APo', 'cat': 'Cat', 'int': 'Int', 'top': 'Top', 'se': 'SE', 'poet': 'Poet', 'dm': 'DM'}
    for f in doc['files']:
        w, _, who = f['dir'].partition('-')
        key = f'2-{name[w]}-{who}' if f['branch'] == 'second-translations' else T.key_of(f) + '-C'
        rows = {}
        for line in open(Path(links) / key / 'dump.jsonl', encoding='utf-8'):
            r = json.loads(line)
            rows.setdefault(r['n'], r)
        for n, x in A.result_of(dict(f, commit=doc['commits'][f['branch']])).items():
            if x.get('how') == 'John':
                r = rows[n]
                yield f['dir'], n, r, find(r, x['words']) if x.get('words') else x['i'] - r['lo']


if __name__ == '__main__':
    tally = Counter()
    for d, n, r, tap in taps(sys.argv[1]):
        name, low, places = rule(r)
        here = r['pos'] - r['lo']                                # of several best places, the one nearest the present rule's
        off, now = min(places, key=lambda p: abs(p - here)) - tap, here - tap
        for k in ((name, 'all'), (name, 'where the present rule is ' + r['rule'])):
            tally[(*k, 'taps')] += 1
            tally[(*k, 'new within 2')] += abs(off) <= 2
            tally[(*k, 'present within 2')] += abs(now) <= 2
        if name != 'rule 1':
            print(f'{name}  {d} {n}: lowest {low}, new {off:+d}, present ({r["rule"]}) {now:+d}')
    for k in sorted({k[:2] for k in tally}):
        print(*k, '|', *(f'{x}: {tally[(*k, x)]}' for x in ('taps', 'new within 2', 'present within 2')))
