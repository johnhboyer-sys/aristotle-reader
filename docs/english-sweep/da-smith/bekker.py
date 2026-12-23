"""Move the 33 Bekker numbers and carry Smith's line data over to the corrected text.

1. sources/da-smith/anchors.yaml: a phrase whose words a correction changed is read
   again from the new text; the column starts in columns.json are added as line-1
   entries (manifests/DA.yaml sets anchor_cuts, so the columns are cut there); 419b25
   gets its new phrase.
2. alignment-results/smith: offsets of the gloss map move with the text, the moved
   numbers go to their new places, and the per-book maps stay its union.

usage (repo root): python3 docs/english-sweep/da-smith/bekker.py <old.json>
(old.json: docs/english-sweep/apply/snapshot.py run before apply.py)"""
import json, re, sys
from pathlib import Path

sys.path[:0] = ['pipeline', 'docs/english-sweep/apply']
import yaml
from aristotle_pipeline import stage1_archive
from wordmap import Map

old = next(v for k, v in json.load(open(sys.argv[1], encoding='utf-8')).items() if k.startswith('da-smith|'))
old = {tuple(map(int, k.split(':'))): v for k, v in old.items()}
new = stage1_archive._load_prose({'dir': 'da-smith', 'books': 3, 'chapter_marker': 'part'})
maps = {k: Map(old[k], new[k]) for k in old}
rx = lambda p: re.compile(r'\s+'.join(re.escape(w) for w in p.split()))


def place(phrase, prose):
    hits = [(k, m.start()) for k, t in prose.items() for m in rx(phrase).finditer(t)]
    return hits


def moved(k, o):
    """Offset o of the old chapter in the new one, on the same letter."""
    n = maps[k].f(o)
    w = re.match(r'\W*(\w+)', old[k][o:]).group(1)
    if not re.match(r'\W*' + re.escape(w), new[k][n:]):   # inside a changed token
        m = re.compile(r'\b' + re.escape(w)).search(new[k], n)
        assert m and m.start() - n < 40, (k, o, w, new[k][n:n + 40])
        n = m.start()
    return n


def phrase_at(k, o, least=8):
    words = new[k][o:].split()
    for n in range(least, 30):
        p = ' '.join(words[:n])
        if len(place(p, new)) == 1:
            return p
    raise SystemExit(f'no unique phrase at {k} {o}')


Q = lambda s: json.dumps(s, ensure_ascii=False)
A = Path('sources/da-smith/anchors.yaml')
raw = A.read_text(encoding='utf-8')
entries = [(str(e['bekker']), e['at']) for e in yaml.safe_load(raw)]
assert ''.join(f'- bekker: "{k}"\n  at: {Q(a)}\n' for k, a in entries) == raw, 'layout of anchors.yaml'
cols = json.load(open(Path(__file__).parent / 'columns.json', encoding='utf-8'))['starts']
out, reread = {}, 0
for k, at in entries:
    hits = place(at, new)
    if len(hits) >= 1:
        out[k] = at
        continue
    was = place(at, old)
    if not was:                       # not whole in the old text either (435b25): the build finds its opening words
        out[k] = at
        print('left as it was:', k, at)
        continue
    assert len(was) == 1, (k, at, was)
    out[k] = phrase_at(was[0][0], moved(*was[0]), len(at.split()))
    reread += 1
spots = {}
for c in cols:
    was = place(c['at'], old)
    assert len(was) == 1, (c['bekker'], c['at'], len(was))
    key, o = was[0]
    spots[c['bekker']] = (key, moved(key, o), c['moved'])
    out[c['bekker']] = phrase_at(key, moved(key, o), 14)
order = lambda k: (int(k[:3]), k[3], int(k[4:]))
A.write_text(''.join(f'- bekker: "{k}"\n  at: {Q(out[k])}\n' for k in sorted(out, key=order)), encoding='utf-8')
print(len(entries), 'anchors ->', len(out), ';', reread, 'phrases read again;', sum(s[2] for s in spots.values()), 'numbers given new places')

# gloss map
G = Path('alignment-results/smith/DA_smith_gloss_map.json')
raw = G.read_text(encoding='utf-8')
gm = json.loads(raw)
assert json.dumps(gm, indent=1, ensure_ascii=True) == raw
n_moved = []
for ch, ent in gm.items():
    k = tuple(map(int, ch.split(':')))
    for a in ent['anchors']:
        a['offset'] = maps[k].f(a['offset']) if a['offset'] else a['offset']
        s = spots.get(a['citation'])
        if s and s[2] and s[0] == k and a['offset'] != s[1]:
            n_moved.append((a['citation'], a['offset'], s[1]))
            a['offset'] = s[1]
    # estimated lines on either side of a moved number are spread again between the placed ones
    an = ent['anchors']
    for i, a in enumerate(an):
        if a['citation'] not in {n[0] for n in n_moved}:
            continue
        for step in (-1, 1):
            j = i + step
            while an[j]['confidence'] == 'interpolated':
                j += step
            for h in range(i + step, j, step):
                o = round(a['offset'] + (an[j]['offset'] - a['offset']) * (h - i) / (j - i))
                an[h]['offset'] = new[k].rfind(' ', 0, o) + 1
    ent['ross_len'] += len(new[k]) - len(old[k])
G.write_text(json.dumps(gm, indent=1, ensure_ascii=True), encoding='utf-8')
print('gloss map:', len(n_moved), 'numbers moved:', n_moved)
for p in sorted(Path('alignment-results/smith/maps/DA').glob('book-*.json')):
    r = p.read_text(encoding='utf-8')
    d = json.loads(r)
    for ind, ea in ((i, e) for i in (None, 1, 2) for e in (True, False)):
        if json.dumps(d, indent=ind, ensure_ascii=ea) == r.rstrip('\n'):
            break
    else:
        raise SystemExit(f'layout of {p}')
    p.write_text(json.dumps({c: gm[c] for c in d}, indent=ind, ensure_ascii=ea) + r[len(r.rstrip('\n')):], encoding='utf-8')
