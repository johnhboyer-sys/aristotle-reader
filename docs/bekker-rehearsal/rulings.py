"""The audits' two words, and John's rulings on them.

both_words() finds, in each audit's result.json and in the lists of numbers its second reading only recorded, every number
where a rule and the readers part: the rule's word and the readers'. waiting.py writes them out with today's place
(waiting.yaml); until he rules, a number under R4 or R5 stays where the site has it today.

A rulings file, for apply.py --rulings:

  rules:   { R4: readers, R5: rule, R6: rule }                    # rule, readers or today
  works:   { Phys: { R5: readers }, pol-ellis: { R4: rule } }     # a work or one translation; wins over rules
  numbers: { "meta-ross 994b25": readers, "apo-owen 93b20": { at: "the words he tapped" } }      # wins over both

A number no line names stays as it is. `R4: rule` covers the numbers marked "R4, provisional" too (r4/): put a better rule there.
R3 is gone (John, 2026-12-24: "column starts are just like any other bekker line"):
a column start has two words only where R4 or R5 fixed it when it was read again (column-starts/settled.json)."""
import json, re, sys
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


def order_kept(order, now, was, j, to):
    """None, or the neighbour that the place `to` would meet or pass for the entry j of the file's order. `was` is where the
    audit's file has them all: a moved line stands the other way round there, and is held to that."""
    for x in (*range(max(0, j - 3), j), *range(j + 1, min(len(order), j + 4))):
        if now[x] and was[x] and was[j] and ((to == now[x] and was[j] != was[x]) or (to != now[x] and (now[x] < to) != (was[x] < was[j]))):
            return order[x]
    return None


def law_of(path):
    law = (yaml.safe_load(Path(path).read_text(encoding='utf-8')) or {}) if path else {}
    if odd := set(law) - {'rules', 'works', 'numbers'}:
        sys.exit(f'{path}: {sorted(odd)}?')
    if odd := set(law.get('rules') or {}) | {r for w in (law.get('works') or {}).values() for r in w}:
        if odd - {'R4', 'R5', 'R6'}:
            sys.exit(f'{path}: a ruling is on R4, R5 or R6, not {sorted(odd)}; an open number is named under numbers')
    for v in [*(law.get('rules') or {}).values(), *(x for w in (law.get('works') or {}).values() for x in w.values()), *(law.get('numbers') or {}).values()]:
        if v not in ('rule', 'readers', 'today') and not (isinstance(v, dict) and set(v) == {'at'}):
            sys.exit(f'{path}: {v!r} is none of rule, readers, today, {{ at: "words" }}')
    return law


def place_waiting(f, rows, prose, entries, law, used):
    """Give each waiting number of the translation its phrase, in place. Returns the notes."""
    by_n = {r['bekker']: j for j, r in enumerate(rows)}
    within = {e['bekker']: tuple(map(int, e['chapter'].split('.'))) for e in entries if 'chapter' in e}

    def spot(phrase, n=None):
        hits = A.places(prose, phrase)
        if len(hits) > 1 and n in within:                 # a chapter's last words, found in others too
            hits = [h for h in hits if h[0] == within[n]]
        return hits[0] if len(hits) == 1 else None
    was = [spot(r['at'], r['bekker']) for r in rows]
    order, notes, asked = [r['bekker'] for r in rows], [], {}
    for e in entries:
        rows[by_n[e['bekker']]]['at'] = e[e['stands']]
        works = law.get('works') or {}
        for take in ((works.get(f['dir']) or {}).get(e['waits_on'].split(',')[0]), (works.get(f['work']) or {}).get(e['waits_on'].split(',')[0]), (law.get('rules') or {}).get(e['waits_on'].split(',')[0])):
            if take:
                asked.setdefault(e['bekker'], take)
    two = {e['bekker']: e for e in entries}
    for key, take in (law.get('numbers') or {}).items():
        who, n = key.rsplit(' ', 1)
        if who == f['dir']:
            if n not in by_n or (isinstance(take, str) and take not in two.get(n, {})):
                sys.exit(f"{key}: {take!r} cannot be taken there")
            asked[n] = take
            used.add(key)
    phrase = {n: t['at'] if isinstance(t, dict) else two[n].get(t) for n, t in asked.items()}
    old = {n: rows[by_n[n]]['at'] for n in asked}
    for n, p in phrase.items():
        if p is None or spot(p, n) is None:
            sys.exit(f"{f['dir']} {n}: {p!r} is not found once")
        rows[by_n[n]]['at'] = p
    again = True
    while again:                                      # a word that would meet or pass a neighbour's is not taken
        again = False
        now = [spot(r['at'], r['bekker']) for r in rows]
        for n in asked:
            j = by_n[n]
            if rows[j]['at'] != old[n] and (hit := order_kept(order, now, was, j, now[j])):
                rows[j]['at'], again = old[n], True
                notes.append(f"  {n}: KEPT, {asked[n]!r} would stand at or past {hit}")
                break
    notes += [f"  {n}: ruled {asked[n]!r}: {old[n][:40]!r} -> {rows[by_n[n]]['at'][:40]!r}" for n in asked if rows[by_n[n]]['at'] != old[n]]
    return notes
