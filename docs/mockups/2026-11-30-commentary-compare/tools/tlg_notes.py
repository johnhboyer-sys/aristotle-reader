"""Notes of a CAG commentary on De anima, from the TLG, via the Diogenes XML export.

Usage: python3 tools/tlg_notes.py <tlgAAAAWWW.xml> <first page,line> <stop Bekker> > notes.json

The export is the one stage1_greek.py makes (perl xml-export.pl -c tlg -n AAAA -y); it is raw TLG
and never enters the repo (owner's rule, 2026-10-03), so it is read from wherever it was written.
What this prints is derived, line-level Greek, which may be committed.

The edition marks each lemma as a head, "p. 402a1 <lemma>". A note runs from its lemma to the line
before the next lemma. Its paragraphs are the edition's (a line set in by one), so the English, which
follows them, lines up beside the Greek. Words broken over a line end are joined on the first line;
the TLG's elision mark ' becomes ’ and XML escapes are undone (Hayduck's ⟨ ⟩ come as &lt; &gt;), as in the rest of our data; the text is NFC.

Each note carries its lines as the edition has them (`ed`: [page, line, text]), so a citation to a
page and line can be checked against the text, and the words the edition spaces out (Aristotle's own
words quoted in the comment) as `spaced`, for the quotation marks.
"""
import html
import json
import re
import sys
import unicodedata

LINE = re.compile(r'<div type="[Pp]age" n="(\d+)">|<l n="([^"]+)"([^>]*)>(.*?)</l>', re.S)
HEAD = re.compile(r'<label type="head"[^>]*>(.*?)</label>', re.S)
SPACED = re.compile(r'<hi rend="letter-spacing">(.*?)</hi>', re.S)
BEK = re.compile(r'^p\.\s*(\d{3}[ab]\d+)\s*')


def bkey(loc):
    m = re.match(r'(\d+)([ab])(\d+)$', loc)
    return int(m.group(1)), m.group(2), int(m.group(3))


def clean(t):
    t = re.sub(r'<hi rend="letter-spacing"/>', '', t)
    t = re.sub(r'<[^>]+>', '', t)
    t = html.unescape(t).replace("'", '’')
    return unicodedata.normalize('NFC', re.sub(r'\s+', ' ', t)).strip()


def read(path):
    s = open(path, encoding='utf-8').read()
    page, out = None, []
    for m in LINE.finditer(s):
        if m.group(1):
            page = int(m.group(1)); continue
        n, attrs, body = m.group(2), m.group(3), m.group(4)
        heads = [clean(h) for h in HEAD.findall(body)]
        out.append({'p': page, 'l': n, 'indent': 'indent(1)' in attrs, 'head': ' '.join(h for h in heads if h),
                    'text': clean(HEAD.sub('', body)), 'raw': body,
                    'spaced': [clean(x) for x in SPACED.findall(HEAD.sub('', body)) if clean(x)]})
    return out


def join_lines(texts):
    """Join the edition's lines into running text, mending words broken at a line end."""
    out = ''
    for t in texts:
        if not t:
            continue
        if out.endswith('-'):
            out = out[:-1] + t
        else:
            out = (out + ' ' + t) if out else t
    return out


def notes(lines, start, stop):
    p0, l0 = (int(x) for x in start.split(','))
    i = next(k for k, x in enumerate(lines) if x['p'] == p0 and x['l'] == str(l0))
    res, cur = [], None
    for x in lines[i:]:
        h = BEK.match(x['head'] or '')
        if h:
            if bkey(h.group(1)) >= bkey(stop):
                break
            cur = {'from': h.group(1), 'page': x['p'], 'line': x['l'], 'lem': [BEK.sub('', x['head'])],
                   'ed': [[x['p'], x['l'], '']], 'paras': [[]], 'spaced': [], 'inlem': True}
            res.append(cur)
            continue
        if cur is None:
            continue
        # the lemma runs on, tagged or not, until the comment begins on a line set in by one
        if cur['inlem'] and not x['indent']:
            cur['lem'].append(x['head'] or x['text'])
            cur['ed'].append([x['p'], x['l'], ''])
            continue
        cur['inlem'] = False
        if x['indent'] and cur['paras'][-1]:
            cur['paras'].append([])
        cur['paras'][-1].append(x['text'])
        cur['ed'].append([x['p'], x['l'], x['text']])
        cur['spaced'] += x['spaced']
    for n in res:
        n['lemma'] = join_lines(n.pop('lem')).rstrip('.').strip()
        n.pop('inlem')
        if len(n['ed']) > 0 and not n['orig' if 'orig' in n else 'paras']:
            raise SystemExit(f"{n['from']} {n['page']},{n['line']}: no comment found after the lemma")
        n['orig'] = '\n\n'.join(join_lines(p) for p in n['paras'] if p)
        if not n['orig'] or len(n['lemma'].split()) > 40:
            raise SystemExit(f"{n['from']} {n['page']},{n['line']}: lemma not closed by an indented line")
        n['lines'] = sum(1 for e in n['ed'])
        last = n['ed'][-1]
        n['cite'] = f"{n['page']},{n['line']}" + (f"–{last[0]},{last[1]}" if last[0] != n['page'] else f"–{last[1]}")
        del n['paras']
    return res


if __name__ == '__main__':
    path, start, stop = sys.argv[1:4]
    json.dump(notes(read(path), start, stop), sys.stdout, ensure_ascii=False, indent=1)
