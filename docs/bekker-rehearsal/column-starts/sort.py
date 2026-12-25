"""Which column starts are settled, and packets for the rest.
usage: sort.py TABLE.json SNAPSHOT(build/dist of main) OUTDIR [--per 60] [--sample N]
Writes sorted.json (every column start with its places as words of the whole text) and packets/NN.md + key.json.
A packet names no Bekker number, does not say what the lines are, and shows no proposed word.
With --sample N it writes a packet of N settled column starts drawn at random (after settle.py), for a fresh check."""
import collections, random
from common import *
import yaml
STOP = re.compile(r"[.\u00b7\u0387;\u037e:][)\]\"'”’»›>†*]*$")
table, snap, out = json.load(open(sys.argv[1])), Path(sys.argv[2]), Path(sys.argv[3])
per = int(sys.argv[sys.argv.index('--per') + 1]) if '--per' in sys.argv else 60
doc, files = A.load_config(vi2=True)
taps = {tuple(k.split()): v for k, v in yaml.safe_load((HERE / 'johns-taps.yaml').read_text(encoding='utf-8')).items()}
F, T, G = {f['dir']: f for f in files}, {}, {}
bare = lambda s: [w.lower().strip("'’") for w in W.findall(s)]


def greek(work):
    """[(column+line, words)] in the order of the page, and each word's place in its sentence."""
    if work not in G:
        lines = []
        for p in sorted((snap / work).glob('book-*.json')):
            for s in json.loads(p.read_text(encoding='utf-8'))['segments']:
                lines += [(f"{s['column']}{l['n']}", l.get('sub', ''), l['text']) for l in s['greek']]
        words = [(i, w) for i, l in enumerate(lines) for w in l[2].split() if re.search(r'\w', w)]
        start, spans = 0, {}
        for j, (i, w) in enumerate(words):
            if STOP.search(w) or j == len(words) - 1:
                for x in range(start, j + 1):
                    spans[x] = (x - start, j - start + 1)
                start = j + 1
        first = {}
        for j, (i, _) in enumerate(words):
            first.setdefault(i, spans[j])
        G[work] = lines, first
    return G[work]


rows, read = [], []
for t in table:
    if t['dir'] not in T:
        T[t['dir']] = Text(F[t['dir']], doc)
    tx = T[t['dir']]
    r = dict(dir=t['dir'], work=t['work'], n=t['n'], by=t['by'], rule=t['rule'], file=tx.settled(t['n']), readers=tx.word(t['n'], t['readers']),
             script=tx.word(t['n'], t['script']), r3=tx.word(t['n'], t['r3']))
    if r['readers'] is None:
        r['readers'] = r['file']
    key = (t['dir'], t['n'])
    if key in taps:
        w = bare(taps[key])
        hit = [i for i in range(r['file'] - 40, r['file'] + 40) if bare(' '.join(x[2] for x in tx.words[i:i + len(w)])) == w]
        r['tap'] = min(hit, key=lambda i: abs(i - r['file']))
        r['how'], r['to'] = "John's tap", r['tap']
    elif t['john']:
        r['how'], r['to'] = "John's tap", r['file']
    elif r['script'] is not None and abs(r['script'] - r['readers']) <= 2:
        r['how'], r['to'] = 'readers and script agree', r['readers']
    else:
        r['how'] = 'to read'
        read.append(r)
    rows.append(r)
out.mkdir(parents=True, exist_ok=True)
(out / 'packets').mkdir(exist_ok=True)
(out / 'sorted.json').write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding='utf-8')
print(collections.Counter(r['how'] for r in rows), 'settled and moving', sum(r['how'] == 'readers and script agree' and r['to'] != r['file'] for r in rows))
rng = random.Random(24)
if '--sample' in sys.argv:
    done = {(r['dir'], r['n']): r['to'] for r in json.loads((HERE / 'settled.json').read_text(encoding='utf-8'))}
    rows = [dict(r, file=done[r['dir'], r['n']], to=done[r['dir'], r['n']]) for r in rows]
    rng = random.Random(1224)
    read = rng.sample(rows, int(sys.argv[sys.argv.index('--sample') + 1]))
key, blocks = {}, []
for k, r in enumerate(read):
    tx = T[r['dir']]
    lines, first = greek(r['work'])
    here = [i for i, l in enumerate(lines) if l[0] == r['n']]
    if not here:
        print('no Greek line', r['dir'], r['n'])
        continue
    g = here[0]
    around = [x for x in (r['file'], r['readers'], r['script'], r['r3']) if x is not None]
    lo, hi = max(0, min(around) - 50 - rng.randrange(30)), min(len(tx.words), max(around) + 55 + rng.randrange(30))
    num = f'Q{k + 1:03}'
    key[num] = dict(dir=r['dir'], n=r['n'], lo=lo, hi=hi, **({'to': r['to']} if '--sample' in sys.argv else {}))
    b = [f"## {num}  ({F[r['dir']]['work']}, one passage)", '', 'Greek:', '']
    for i in range(max(0, g - 3), min(len(lines), g + 4)):
        star = i == g
        s = f"  [s {first[i][0]}/{first[i][1]}]" if star and i in first else ''
        b.append(f"{'★' if star else i - g:>3}  {lines[i][2]}{s}")
    b += ['', 'English:', '']
    txt, prev = '', None
    for i in range(lo, hi):
        kk, o, w = tx.words[i]
        if prev and prev[0] == kk:
            txt += re.sub(r'\s+', ' ', tx.prose[kk][prev[1]:o])
        elif prev:
            txt += tx.prose[prev[0]][prev[1]:].rstrip() + '\n\n[the next chapter]\n\n'
        if (i - lo) % 10 == 0:
            txt += f'‹{i - lo}›'
        txt += w
        prev = (kk, o + len(w))
    blocks.append('\n'.join(b + [A.NOTE.sub('', txt), '']))
order = list(range(len(blocks)))
names = list(key)
rng.shuffle(order)
packs = [order[i:i + per] for i in range(0, len(order), per)]
for p, idx in enumerate(packs, 1):
    (out / 'packets' / f'{p:02}.md').write_text('\n'.join(blocks[i] for i in idx), encoding='utf-8')
(out / 'key.json').write_text(json.dumps(dict(key=key, packs=[[names[i] for i in x] for x in packs])), encoding='utf-8')
print(len(blocks), 'to read in', len(packs), 'packets')
