"""The numbers that wait for a ruling, each with its place on the site today and its two candidate words: writes waiting.yaml.
r4/settle.py and then r5/settle.py must be run again after it: they write what was settled on R4 and R5 over this list.
usage (repo root, the repairs merged): PIPELINE_PYTHON docs/bekker-rehearsal/waiting.py MAIN_DIST
MAIN_DIST is a copy of build/dist of the main the numbers go onto; "today" is where it has the number.
Waiting: every number with two words under R4 or R5 (rulings.py, both_words), and the audits' open numbers (result.json, how: open).
apply.py puts every one of them at `today`, or at `instead` where today's place would stand at or past a neighbour's new one.
R6's pairs are in the list too, with `stands: rule`: they are not held back."""
import bisect, json, re, sys
from collections import Counter
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
sys.path[:0] = ['pipeline', str(HERE)]
import apply as A
import landed as L
import rulings as R

solid = L.solid


def todays(f, prose, dist, man):
    """{number: (chapter, place) on the site today}, on the start of a word."""
    text, ticks = L.read(dist, f['work'])[L.slot_name(f, man)]
    flat, where = [], []
    for k in sorted(prose):
        for m in re.finditer(r'\S', prose[k]):
            flat.append(m.group())
            where.append((k, m.start()))
    whole = ''.join(flat)
    to = (lambda i: i) if whole == text else L.carry(text, whole)
    out = {}
    for n, p, real in ticks:
        k, o = where[min(to(p), len(where) - 1)]
        if o and prose[k][o - 1].isalnum() and prose[k][o].isalnum():        # an estimate inside a word: that word
            o = max(m.start() for m in re.finditer(r'\S+', prose[k]) if m.start() <= o)
        out.setdefault(n, (k, o))
    return out


def main():
    dist = sys.argv[1]
    doc, files = A.load_config()
    out, tally, notes = [], Counter(), []
    for f in files:
        man = yaml.safe_load(Path('manifests', f['manifest']).read_text(encoding='utf-8'))
        rows, _, bad = A.build_file(f, doc, waiting=False)
        if bad:
            sys.exit(f"{f['dir']}: {bad}")
        old, new, result = A.prose_of(f, doc['text_before']), A.prose_of(f), A.result_of(f)
        primary = f['slot'] == 'primary' and not f.get('perseus')
        place = {}
        for r in rows:
            p = A.places(new, r['at'])
            place[r['bekker']] = p[0] if len(p) == 1 else A.by_word(f, new, result[r['bekker']]) if r['bekker'] in result else None
        order = [r['bekker'] for r in rows if r.get('number') is not False]
        was = [place[n] for n in order]
        today = todays(f, new, dist, man)
        pairs = {n: (rule, a, b) for n, (rule, a, b, src) in R.both_words(f, result).items()}
        for n, r in result.items():
            if r.get('how') == 'open' and f['branch'] == 'second-translations':
                pairs[n] = ('open', (r['i'], r['words']), (r['other']['i'], r['other']['w']))
        for n in A.johns_of(f):                               # he has placed these himself
            pairs.pop(n, None)
        held = []
        for n, (rule, a, b) in pairs.items():
            if n not in order:
                notes.append(f"{f['dir']} {n}: not in the file")
                continue
            e = dict(dir=f['dir'], work=f['work'], bekker=n, waits_on=rule.rstrip('?'))
            if rule.endswith('?'):
                e['unclear'] = "the record does not say which word is the rule's; `rule` is the one in the audit's file"
            spots = {}
            for name, w in (('rule', a), ('readers', b)):
                at = R.find(f, old, result[n], w)
                spots[name] = at and (at[0], A.carry(old, new, *at))
            e['spots'] = spots
            spots['today'] = today.get(n)
            held.append(e)
        now = dict(place)
        for e in held:
            if e['waits_on'] != 'R6' and e['spots']['today']:
                now[e['bekker']] = e['spots']['today']
        # a number that cannot stay: its candidate nearest to today's place that fits
        again = True
        while again:
            again = False
            for e in held:
                n, s = e['bekker'], e['spots']
                if e['waits_on'] == 'R6' or 'instead' in e:
                    continue
                line = [now[x] for x in order]
                hit = R.order_kept(order, line, was, order.index(n), now[n]) if s['today'] else 'no place today'
                if hit:
                    e['why_not_today'] = hit
                    free = [c for c in ('rule', 'readers') if s[c] and not R.order_kept(order, line, was, order.index(n), s[c])]
                    far = lambda c: 0 if not s['today'] else abs(len(A.WORD.findall(new[s['today'][0]][min(s['today'][1], s[c][1]):max(s['today'][1], s[c][1])]))) if s[c][0] == s['today'][0] else 999
                    e['instead'] = min(free, key=far) if free else 'rule'
                    if not free:
                        notes.append(f"{f['dir']} {n}: neither word fits either")
                    now[n], again = s[e['instead']] or place[n], True
        for e in held:
            n, s = e['bekker'], e.pop('spots')
            for name in ('today', 'rule', 'readers'):
                if s[name]:
                    p, early = A.phrase_at(new, *s[name], primary)
                    if p and not early:
                        e[name] = p
                        if len(A.places(new, p)) > 1:           # a chapter's last words: the build looks in their column
                            e['chapter'] = '.'.join(map(str, s[name][0]))
                        continue
                notes.append(f"{f['dir']} {n}: no phrase for {name}")
            in_file = 'readers' if s['readers'] == place[n] else 'rule'
            e['stands'] = in_file if e['waits_on'] == 'R6' else e.get('instead') or 'today'
            if e['stands'] not in e:
                sys.exit(f"{f['dir']} {n}: stands on {e['stands']}, which has no phrase")
            tally[e['waits_on'], e['stands'] if e.get('instead') is None else 'cannot stay'] += 1
            out.append(e)
    text = "# Numbers that wait for John, by docs/bekker-rehearsal/waiting.py. Each phrase starts on the word that would carry the number.\n"
    text += "# waits_on: R4 or R5 (rule = the rule's word, readers = the readers'), R6 (not held back), open (rule = the word in the audit's file, readers = the other).\n"
    for e in out:
        text += '- { ' + ', '.join(f'{k}: {json.dumps(e[k], ensure_ascii=False)}' for k in
                                   ('dir', 'work', 'bekker', 'waits_on', 'stands', 'today', 'rule', 'readers', 'chapter', 'why_not_today', 'unclear') if k in e) + ' }\n'
    (HERE / 'waiting.yaml').write_text(text, encoding='utf-8')
    print(*notes, sep='\n')
    print(len(out), 'numbers', dict(tally))


if __name__ == '__main__':
    main()
