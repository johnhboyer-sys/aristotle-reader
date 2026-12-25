"""Move the English chapter breaks of proposed-changes.json in sources/. Only the chapter's own mark moves; it stops if a word would change.
usage (repo root): python3 docs/english-sweep/chapter-breaks/apply_breaks.py [--skip REF:TRANSLATION ...]      run once, on the text as it stood"""
import html, json, re, sys
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
GAP = r'(?:\s|<[^>]+>)+'
WORDS = lambda t: re.findall(r'\S+', re.sub(r'<[^>]+>', ' ', t))


def folder(c):
    p = Path('manifests', f"{c['work']}-public.yaml")
    e = yaml.safe_load((p if p.exists() else Path('manifests', f"{c['work']}.yaml")).read_text(encoding='utf-8'))['english']
    k = {'english': 'primary', 'ross': 'secondary', 'third': 'third'}.get(c['slot'])
    return (e[k] if k else next(o for o in e['overlays'] if o['id'] == c['slot'].split('.')[1]))['dir']


def once(phrase, text, start=0):
    hits = list(re.finditer(GAP.join(re.escape(html.escape(w, quote=False)) for w in phrase.split()), text[start:]))
    return hits, start


def stretch(c, t, mark):
    """Where the words that change chapter begin and end: beside the chapter's mark, and as many as the audit counted."""
    out = []
    for h in once(c['begins'], t)[0]:
        for e in once(c['ends'].rstrip('.'), t, h.start())[0]:
            a, b = h.start(), h.start() + e.end()
            b += re.match(r'(?:\[\^\w+\])?[.\'’"”]*(?:\[\^\w+\])?', t[b:]).end()             # its stop, and a note's mark
            if c['move'].startswith('start'):
                m = [x for x in mark.finditer(t, 0, a)]
                beside = m and not WORDS(re.sub(r'"|\[\[\w+\]\]', '', t[m[-1].end():a]))
            else:
                m = mark.search(t, b)
                beside = m and not WORDS(re.sub(r'\[\^\w+\]', '', t[b:m.start()]))
            count = len(re.findall(r"[A-Za-z’']+", re.sub(r'<[^>]+>|\[\^?\[?\w+\]?\]', ' ', t[a:b])))
            if beside and abs(count - c['words']) <= 3 + c['words'] / 10:
                out.append((abs(count - c['words']), a, b))
    out.sort()
    assert out and (len(out) == 1 or out[0][0] < out[1][0]), f"{c['ref']} {c['translation']}: {out}"
    return out[0][1:]


def move(c, t):
    n = re.escape(c['chapter'])
    mark = re.compile(rf'(?:<a name="?\d+"?></a>)?(?:<B>Part {n}</B>|^Part {n}$|<p class="chapter"><a name="chap{n}">{n}</a></p>)', re.I | re.M)
    a, b = stretch(c, t, mark)
    if c['move'].startswith('start'):
        if t[:a].endswith(']] '):                                   # a section mark of the edition goes with its words
            a = t.rindex('[[', 0, a)
        m = [x for x in mark.finditer(t, 0, a)][-1]
        assert not WORDS(t[m.end():a].replace('"', '')), (c['ref'], t[m.end():a])
        pre, block, T, rest = t[:m.start()], t[m.start():a], t[a:b], t[b:]
        if block.endswith('<p>') and rest.startswith('</p>'):        # the words are a paragraph of their own
            return pre + '<p>' + T + '</p>\n\n' + block[:-3] + rest[4:].lstrip('\n')
        if block.lower().endswith('<p class="indent">'):
            return pre + '<P class="indent">' + T + '</p>\n' + block + rest.lstrip()
        return pre + T + ('\n<BR><BR>\n' if '<BR>' in block else '\n\n') + block + rest.lstrip()
    m = mark.search(t, b)
    assert m and not WORDS(t[b:m.start()]), (c['ref'], t[b:b + 60])
    k = m.end() + len(t[m.end():]) - len(t[m.end():].lstrip())
    pre, T, block, rest = t[:a], t[a:b], t[b:k], t[k:]
    return pre.rstrip() + '\n\n' + block.lstrip() + T + '\n\n' + rest


if __name__ == '__main__':
    skip = set(sys.argv[2:]) if sys.argv[1:2] == ['--skip'] else set()
    done, files = 0, {}
    for c in json.loads((HERE / 'proposed-changes.json').read_text(encoding='utf-8'))['changes']:
        if c['change'] != 'english break' or f"{c['ref']}:{c['translation']}" in skip:
            continue
        p = Path('sources', folder(c), f"book-{c['book']:02d}.html")
        t = files.get(p) or p.read_text(encoding='utf-8')
        new = move(c, t)
        letters = lambda t: sorted(w for w in (x.strip('"') for x in WORDS(t)) if w)       # the archive's Metaphysics prints a stray " after each mark
        assert letters(t) == letters(new), c['ref']
        assert re.sub(r'\s', '', re.sub(r'<[^>]+>', '', t)) != re.sub(r'\s', '', re.sub(r'<[^>]+>', '', new)), c['ref']
        files[p] = new
        done += 1
    for p, t in files.items():
        p.write_text(t, encoding='utf-8')
    print(done, 'breaks moved, no word changed')
