"""John's rulings on R4-R6, applied to the audits' files without reading anything again.

The audits kept two words wherever a rule and its readers part: the rule's word and the readers'.
both_words() finds the two in each audit's result.json (every audit writes them its own way) and in
the lists of numbers the second readings only recorded. A rulings file says which to take:

  default: audit            # audit = what the audit's file has; rule; readers
  rules:   { R4: rule, R5: readers }
  works:   { Phys: { R5: rule }, pol-ellis: { R4: rule } }      # a work or one translation; wins over rules
  numbers: { "Meta 1060a25": "rule", "pol-jowett 1260a15": { at: "the words he tapped" } }      # wins over both

R3 is gone (John, 2026-12-24: "column starts are just like any other bekker line"). A column start has two words only
where R4 or R5 fixed it when it was read again: column-starts/settled.json, not the audits' files.

usage (repo root): uv run --project pipeline python docs/bekker-rehearsal/rulings.py
   prints the counts by file and rule and writes both-words.tsv.
apply.py --rulings FILE applies one."""
import json, re, sys
from collections import Counter
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
sys.path[:0] = ['pipeline', str(HERE)]
import apply as A

PIECES = ('gc-joachim', 'mete-webster', 'apr-jenkinson', 'apo-mure', 'int-edghill', 'cat-edghill')      # word numbers that part a dash
CHECK = 'docs/english-sweep/bekker-second-model-check/moves'
STARTS = HERE / 'column-starts' / 'settled.json'
POL = 'docs/english-sweep/pol-bekker-audit/r4-waiting-ellis.json'


def one(values):
    v = {x for x in values if x is not None}
    return v.pop() if len(v) == 1 else None


def from_row(f, r):
    """(rule, (rule's word number, its words), (readers' word number, its words)) or None."""
    fam = re.match(r'R[3-6]', r.get('rule') or '')
    i, how = r['i'], r.get('how') or ''
    b = r.get('better')
    b = (b['i'], b.get('w')) if isinstance(b, dict) else (b, None) if b is not None else None
    if f['branch'] == 'pa-parva':
        if not fam or r['rules_word'] is None or r['readers_better'] is None:
            return None
        return fam[0], (r['rules_word'], None), (r['readers_better'], None)
    if r.get('john') is not None or r.get('rule') == 'John' or how == 'John':
        return None                                                     # he has tapped it: no ruling by rule moves it
    if 'rule_word' in r:                                                # the Organon: its own two words, by name
        a, b = r['rule_word'], r['reader_word']
        return (fam[0], (a['i'], a.get('w')), (b['i'], b.get('w'))) if fam and a and b else None
    if r.get('both'):
        x = r['both']
        return x['rule'], (x['rule_word']['i'], x['rule_word']['w']), (x['other_word']['i'], x['other_word']['w'])
    if not fam or how in ('unsettled', 'vote: split', 'split'):
        return None
    rule = fam[0]
    if rule == 'R3':
        left = None                                                    # R3's word, where the file has the readers'
        if r['rule'] == 'R3 left' or how.startswith('R3 put aside') or how == 'two, over R3':
            left = (one(r['readers']) if one(r['readers']) is not None else r['script'], None)
        elif r['rule'] == 'R3 overruled':
            left = (r['r3']['i'], r['r3']['w'])
        elif r['rule'] == 'R3, read':
            left = (r['r3'], None)
        elif how == 'R3 both':
            left = (r['rules_word'], None)
        elif r.get('r3_word') is not None:
            left = (r['r3_word'], None)
        if left:
            return rule, left, (i, None)
    if f['branch'] == 'metaphysics' and r.get('other'):
        b = (r['other']['i'], r['other']['w'])
    if b is None and r.get('objections'):
        said = one([o[0] if isinstance(o, list) else o for o in r['objections']])
        b = (said, None) if said is not None else None
    return (rule, (i, None), b) if b else None


def both_words(f, result):
    """{number: (rule, rule's, readers', source)}, the two words given as (word number, its first words)."""
    out = {}
    starts = [r for r in json.loads(STARTS.read_text(encoding='utf-8')) if r['dir'] == f['dir']]
    # where script and readers agree the audit's own R4 or R5 pair still stands
    skip = {r['n'] for r in starts if not (r['how'] == 'readers and script agree' and r.get('fixed_by') in ('R4', 'R5') and r['to'] == r['file'])}
    for n, r in result.items():
        if n not in skip and (x := from_row(f, r)) and x[0] != 'R3' and x[1][0] != x[2][0]:
            out[n] = (*x, 'audit')
    recorded = []
    doc = yaml.safe_load((HERE / 'files.yaml').read_text(encoding='utf-8'))
    if f['dir'] == 'pol-ellis':
        for x in json.loads(A.git('show', f"{f['commit']}:{POL}")):
            recorded.append((x['n'], 'R4', x['rule4'][:2], x['settled'][:2]))
    # the second readings covered one translation of a work: these
    if f['dir'] in ('meta-ross', 'phys-hardie', 'cael-stocks', 'da-wallace', 'gc-joachim', 'mete-webster', 'rhet-roberts',
                'pol-jowett') or f['branch'] == 'pa-parva':
        here = f"{CHECK}/{f['work']}.json"
        pin = doc['commits']['pa-parva']
        listed = A.git('ls-tree', '--name-only', pin, here).strip()          # two short works had none to read
        for x in json.loads(A.git('show', f'{pin}:{here}')).get('record', []) if listed else []:
            m = re.search(r'turns on (?:the )?(R[3-6])', x['why'])
            if not m:
                sys.exit(f"{f['dir']} {x['n']}: recorded, but for no rule: {x['why']}")
            a, o = ([x[k]['word'], x[k]['words']] for k in ('audit', 'other'))
            # which of the two is that rule's word: the one read under it; if neither says so, the
            # record does not tell, and no ruling moves it
            if x['audit']['rule'] == m[1] != x['other']['rule']:
                recorded.append((x['n'], m[1], a, o))
            elif x['other']['rule'] == m[1] != x['audit']['rule']:
                recorded.append((x['n'], m[1], o, a))
            else:
                recorded.append((x['n'], m[1] + '?', a, o))
    if f['dir'] == 'rhet-freese':                                       # recorded in his own audit; the notes say R4, not whose word is whose
        for n, x in json.loads(A.git('show', f"{f['commit']}:{f['path'].replace('anchors-proposed.yaml', 'second-notes.json')}"))['record'].items():
            recorded.append((n, 'R4?', (x['settled'], None), (x['other'], None)))
    for n, rule, a, b in recorded:
        if n not in out and n not in skip:
            out[n] = (rule, tuple(a), tuple(b), 'second reading')
    for r in starts:
        if r.get('places'):
            a, b = (((x[0], x[1]), x[2]) for x in r['places'])
            out[r['n']] = (r['fixed_by'], (r['to'], a), (r['other'], b), 'column start')
    return out


def norm(s):
    return re.findall(r"[a-z0-9α-ωά-ώ]+", s.lower().replace('’', '').replace("'", ''))


def find(f, prose, row, word):
    """The place of a word given by its number, checked against its words where the audit gives them."""
    i, w = word
    if isinstance(w, tuple):                                            # a column start: its place itself
        return w
    if i == row['i']:
        at = A.places(prose, row['at']) if row.get('at') else []
        if len(at) == 1:
            return at[0]
    place = None if f['dir'] == 'meta-ross' else A.by_word(f, prose, row, i)
    if not w:
        return place if f['dir'] not in ('meta-ross', *PIECES) else by_piece(f, prose, row, i)
    want = norm(w)
    if place and norm(prose[place[0]][place[1]:place[1] + 200])[:1] == want[:1]:
        return place                                                   # the first word: Greek between is counted by neither
    book, chaps = row['chapter'].split('.')[-2:]
    hits = []
    for k in [(int(book), int(x)) for x in chaps.split('-')]:
        ms = [(m.start(), n) for m in re.finditer(r"[A-Za-z0-9’'α-ωά-ώΑ-Ω]+", prose.get(k, '')) for n in [norm(m.group())] if n]
        hits += [(k, ms[j][0]) for j in range(len(ms)) if [x for _, n in ms[j:j + len(want)] for x in n] == want]
    if len(hits) > 1:
        near = by_piece(f, prose, row, i) or place
        hits = sorted((h for h in hits if near and h[0] == near[0]), key=lambda h: abs(h[1] - near[1]))[:1]
    return hits[0] if hits else None


def by_piece(f, prose, row, i):
    """Three audits part a hyphen that stands for a dash, so their numbers run ahead of the build's words.
    Count from the settled word, whose place its phrase gives: right unless such a hyphen stands between,
    and then the words between are counted by piece."""
    at = A.places(prose, row['at'])
    if len(at) != 1:
        return None
    k, off = at[0]
    piece = re.compile(r"[A-Za-z’']+(?:-[A-Za-z’']+)*" if f['dir'] != 'meta-ross' else r"[A-Za-z’'-]*[A-Za-z’']")
    starts = [m.start() for m in piece.finditer(prose[k])]
    here = min(range(len(starts)), key=lambda j: abs(starts[j] - off))
    j = here + i - row['i']
    return (k, starts[j]) if 0 <= j < len(starts) else None


def chooser(path):
    law = yaml.safe_load(Path(path).read_text(encoding='utf-8')) or {}
    if odd := set(law) - {'default', 'rules', 'works', 'numbers'}:
        sys.exit(f'{path}: {sorted(odd)}?')
    words = {'audit', 'rule', 'readers'}
    for v in [law.get('default', 'audit'), *(law.get('rules') or {}).values(), *(x for w in (law.get('works') or {}).values() for x in w.values())]:
        if v not in words:
            sys.exit(f'{path}: {v!r} is none of {sorted(words)}')

    def ruled(f, n, rule):
        for key in (f"{f['dir']} {n}", f"{f['work']} {n}"):
            if key in (law.get('numbers') or {}):
                return law['numbers'][key]
        for key in (f['dir'], f['work']):
            if rule in ((law.get('works') or {}).get(key) or {}):
                return law['works'][key][rule]
        return (law.get('rules') or {}).get(rule, law.get('default', 'audit'))

    def choose(f, rows, prose, result):
        both, notes = both_words(f, result), []
        by_n = {r['bekker']: j for j, r in enumerate(rows)}
        first = f['slot'] == 'primary'
        # a number of its own ruling, whatever rule placed it
        for key, v in (law.get('numbers') or {}).items():
            who, n = key.rsplit(' ', 1)
            if who in (f['dir'], f['work']) and n in by_n and isinstance(v, dict):
                if len(A.places(prose, v['at'])) != 1:
                    sys.exit(f"{key}: {v['at']!r} is not found once in {f['dir']}")
                both[n] = ('tap', None, None, v['at'])
            elif who in (f['dir'], f['work']) and n in by_n and n not in both:
                sys.exit(f"{key}: {f['dir']} has no two words to choose from there; name the words with at:")
        place = [A.places(prose, r['at']) for r in rows]
        place = [p[0] if len(p) == 1 else A.by_word(f, prose, result[r['bekker']]) if r['bekker'] in result else None
                 for p, r in zip(place, rows)]
        before, changed = list(place), {}
        for n, (rule, a, b, src) in both.items():
            if n not in by_n:
                continue
            j = by_n[n]
            if rule == 'tap':
                to, take = A.places(prose, src)[0], 'tap'
            else:
                take = ruled(f, n, rule)
                if take == 'audit' or rule.endswith('?'):
                    continue
                to = find(f, prose, result[n], a if take == 'rule' else b)
            if to and (m := re.search(r'(?:\b[A-Za-z]\.)+$', prose[to[0]][:to[1]])):
                to = (to[0], m.start())                               # never inside "e.g."
            if to is None:
                notes.append(f"  {n}: KEPT, the {take}'s word was not found")
            elif before[j] is None:                                    # nothing to hold it against
                notes.append(f"  {n}: KEPT, its place in the audit's file was not found")
            elif to != place[j]:
                changed[j], place[j] = (n, rule, take), to
        # a word that would cross or meet its neighbour's is not taken
        again = True
        while again:
            again = False
            for j in list(changed):
                # the nearest numbers on either side, three deep: a moved line stands before the one it follows in the file
                near = [x for x in range(max(0, j - 3), min(len(rows), j + 4)) if x != j and place[x] and before[x] and before[j]]
                bad = any((before[x] < before[j]) != (place[x] < place[j]) or place[x] == place[j] != before[x] for x in near)
                if bad:
                    n, rule, take = changed.pop(j)
                    place[j], again = before[j], True
                    notes.append(f"  {n}: KEPT, the {take}'s word ({rule}) would stand at or past a neighbour's")
        for j, (n, rule, take) in changed.items():
            p, early = A.phrase_at(prose, *place[j], first)
            if p is None:
                notes.append(f"  {n}: KEPT, no phrase found once at the {take}'s word ({rule})")
                continue
            notes.append(f"  {n}: {rule}, the {take}'s word: {rows[j]['at'][:40]!r} -> {p[:40]!r}")
            rows[j]['at'] = p
        return notes
    return choose


if __name__ == '__main__':
    doc, files = A.load_config()
    out, tally = ['translation\tnumber\trule\tthe rule\'s word\tthe readers\' word\twords apart\tin the file\tfrom'], Counter()
    for f in files:
        result, prose = A.result_of(f), A.prose_of(f, doc['text_before'])
        for n, (rule, a, b, src) in both_words(f, result).items():
            row = result[n]
            words = []
            for w in (a, b):
                at = find(f, prose, row, w)
                words.append(' '.join(prose[at[0]][at[1]:].split()[:5]) if at else '(not found)')
            here = "the rule's" if src == 'column start' or row['i'] == a[0] else "the readers'" if row['i'] == b[0] else 'neither'
            out.append('\t'.join([f['dir'], n, rule, *words, f'{b[0] - a[0]:+d}', here, src]))
            tally[f['dir'], rule, 'all'] += 1
            tally[f['dir'], rule, 'over two'] += abs(b[0] - a[0]) > 2
            tally[f['dir'], rule, "readers' now"] += here == "the readers'"
            tally[f['dir'], rule, 'not found'] += '(not found)' in words
    (HERE / 'both-words.tsv').write_text('\n'.join(out) + '\n', encoding='utf-8')
    for d, rule in sorted({k[:2] for k in tally}):
        print(d, rule, {k: tally[d, rule, k] for k in ('all', 'over two', "readers' now", 'not found') if tally[d, rule, k]})
    print(len(out) - 1, 'numbers with two words')
