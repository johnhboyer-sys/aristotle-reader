"""Put the audits' proposed Bekker numbers into sources/ and manifests/.

usage (repo root, pipeline's python, after the repairs are merged):
  uv run --project pipeline python docs/bekker-rehearsal/apply.py [--rulings FILE [--waiting-only]] [--only DIR,DIR] [--check]

files.yaml names each audit's file, the commit it is read at (git show; its branch is not merged),
and what the manifest needs. The numbers go in as proposed, but for four things:
  1. a phrase the English repairs changed is set again on the same word of the mended text (it stops
     if the place cannot be told);
  2. the entries of `extra` are added (column breaks, numbers the site lacks);
  3. a number that waits for John stands where waiting.yaml says, today's place for most; with
     --rulings, on the word he chose (rulings.py);
  4. the places John gave line by line (johns-places.yaml) go in over all of that.
Every phrase must be found once in the translation, or nothing is written."""
import argparse, difflib, json, re, subprocess, sys
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
sys.path[:0] = ['pipeline', str(HERE)]
from aristotle_pipeline import config, stage1_archive, stage1_english, stage1_ostwald

WORD = re.compile(r"[A-Za-z’'-]+")
WAITING = HERE / 'waiting.yaml'
JOHNS = HERE / 'johns-places.yaml'
STARTS = HERE / 'column-starts' / 'places.yaml'
flat = lambda s: re.sub(r'\s+', ' ', str(s)).strip()
git = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True, check=True).stdout


def load_config(only=None, vi2=True):          # vi2: Ethics VI.2 opens at 1139a17 since 2026-12-24; kept for the older tools
    doc = yaml.safe_load((HERE / 'files.yaml').read_text(encoding='utf-8'))
    out = [dict(f, commit=doc['commits'][f['branch']]) for f in doc['files'] if not f.get('wait')]
    if not doc['moved_lines_in']:                             # this pipeline cannot place them yet
        out = [f for f in out if f.get('needs_moved_lines') is not True]
        for f in out:
            late = f.get('needs_moved_lines') or []
            f.pop('moved_lines', None)
            mine = {str(r['bekker']) for r in f.get('extra', [])}
            f['extra'] = [r for r in f.get('extra', []) if str(r['bekker']) not in late]
            f['replace'] = {n: v for n, v in (f.get('replace') or {}).items() if str(n) not in late}
            f['leave_out'] = [*f.get('leave_out', []), *(n for n in late if n not in mine)]
            f['as_on_main'] = late
    if only:
        out = [f for f in out if f['dir'] in only]
    if not out:
        sys.exit('no file to apply')
    return doc, out


def slot(manifest, path):
    node = manifest['english']
    for k in path.split('.'):
        node = node[int(k)] if isinstance(node, list) else node.get(k, {})
    return node


def prose_of(f, base=None):
    """{(book, chapter): text} as the build reads it, from the working tree or, with base, from that commit."""
    if f.get('perseus'):                                      # no repair touches these texts
        if f['dir'] not in _PERSEUS:
            m = config.Manifest.for_work(f['work'], public=True)
            books, heads = {}, {}
            for c in stage1_english.parse_english(m.perseus_eng(), m)['chunks']:
                base = len(books[c['book']]) + 1 if books.get(c['book']) else 0
                books[c['book']] = f"{books[c['book']]} {c['text']}" if base else c['text']
                heads.setdefault(c['book'], []).extend((base + x['offset'], int(x['n'])) for x in c['markers'] if x['kind'] == 'section')
            out = {}
            for b, text in books.items():
                at = sorted(heads[b])
                for j, (off, n) in enumerate(at):
                    out[b, n] = text[0 if j == 0 else off:at[j + 1][0] if j + 1 < len(at) else len(text)]
            _PERSEUS[f['dir']] = out
        return _PERSEUS[f['dir']]
    man = Path('manifests', f['manifest'])
    cfg = slot(yaml.safe_load(man.read_text(encoding='utf-8')), f['slot'])
    keep = stage1_archive.SOURCES_DIR
    try:
        if base:
            root = Path('build/rehearsal-base') / base[:12]
            if not (root / 'sources' / cfg['dir']).exists():
                root.mkdir(parents=True, exist_ok=True)
                tar = subprocess.run(['git', 'archive', base, f"sources/{cfg['dir']}"], capture_output=True, check=True).stdout
                subprocess.run(['tar', '-x', '-C', str(root)], input=tar, check=True)
            stage1_archive.SOURCES_DIR = root / 'sources'
        if cfg.get('file'):
            prose, *_, titles = stage1_ostwald.parse_ostwald(stage1_archive.SOURCES_DIR / cfg['dir'] / cfg['file'])
            stage1_ostwald.renumber_by_book(prose, titles, {})
            return prose
        return stage1_archive._load_prose(dict(cfg, books=cfg.get('books', 1)))
    finally:
        stage1_archive.SOURCES_DIR = keep


_INDEX, _OPS, _WORDS, _PERSEUS = {}, {}, {}, {}


def _indexed(prose):
    """Each chapter with its white space collapsed, and where each kept letter stood."""
    if id(prose) not in _INDEX:
        out = {}
        for k, t in prose.items():
            keep, where, gap = [], [], False
            for i, c in enumerate(t):
                if c.isspace():
                    gap = True
                    continue
                if gap and keep:
                    keep.append(' ')
                    where.append(i - 1)
                gap = False
                keep.append(c)
                where.append(i)
            out[k] = (''.join(keep), where)
        _INDEX[id(prose)] = (prose, out)          # the prose too, so its id is not used again
    return _INDEX[id(prose)][1]


def places(prose, phrase):
    p, out = flat(phrase), []
    for k, (t, where) in _indexed(prose).items():
        i = t.find(p)
        while p and i >= 0:
            out.append((k, where[i]))
            i = t.find(p, i + 1)
    return out


def phrase_at(prose, key, off, primary=True):
    """(phrase, words it starts early). The shortest run of five words or more from `off` found once in
    the work. Near a chapter's end, where there is none: for a first translation, whose numbers the build
    looks for in their column, the run to the chapter's end if the chapter has it once; else it starts
    up to three words early."""
    text = prose[key]
    w = text[off:].split()
    for n in range(min(5, len(w)), min(90, len(w)) + 1):
        p = ' '.join(w[:n])
        if len(places(prose, p)) == 1:
            return p, 0
    if primary and len(w) < 90 and [k for k, _ in places(prose, ' '.join(w))].count(key) == 1:
        return ' '.join(w), 0
    starts = [m.start() for m in re.finditer(r'\S+', text[:off])]
    for back in range(1, 4):
        if len(starts) >= back:
            p = ' '.join(text[starts[-back]:].split()[:12])
            if len(places(prose, p)) == 1:
                return p, back
    return None, 0


NOTE = re.compile(r'\[\^[^\]]+\]|\[\[[^\]]+\]\]')


def result_of(f):
    """The audit's own record of every number: {number: row}."""
    d, b = f['path'].rsplit('/', 1)
    path = (f"{d}/result-{b.split('-')[1]}.json" if 'en-bekker-audit' in d
            else (d.rsplit('/', 1)[0] if d.endswith('/proposed') else d) + '/result.json')
    return {str(r['n']): r for r in json.loads(git('show', f"{f['commit']}:{path}")) if r.get('work') in (None, f['work'])}


def by_word(f, prose, row, i=None):
    """The place of the audit's word number `i` (or the settled one)."""
    book, chaps = row['chapter'].split('.')[-2:]
    i = row.get('anchor', row['i']) if i is None else i
    pat = re.compile(r"[A-Za-z’']+(?:-(?![A-Za-z]))?") if f['dir'] == 'meta-ross' else WORD
    if (id(prose), row['chapter']) not in _WORDS:
        _WORDS[id(prose), row['chapter']] = [
            (k, m.start()) for x in chaps.split('-') for k in [(int(book), int(x))]
            for m in pat.finditer(NOTE.sub(lambda m: ' ' * len(m.group()), prose.get(k, '')))]
    at = _WORDS[id(prose), row['chapter']]
    return at[i] if i < len(at) else None


def carry(old, new, key, off):
    """The place in new[key] of the word that stands at `off` in old[key]. None if it cannot be told."""
    a, b = old[key], new.get(key)
    if b is None:
        return None
    if a == b:
        return off
    if (id(old), key) not in _OPS:
        A, B = list(re.finditer(r'\S+', a)), list(re.finditer(r'\S+', b))
        _OPS[id(old), key] = A, B, difflib.SequenceMatcher(None, [m.group() for m in A], [m.group() for m in B], autojunk=False).get_opcodes()
    A, B, ops = _OPS[id(old), key]
    i = max((n for n, m in enumerate(A) if m.start() <= off), default=None)
    if i is None:
        return None
    inner = off - A[i].start()
    for tag, i1, i2, j1, j2 in ops:
        if i1 <= i < i2:
            if tag == 'equal':
                return B[j1 + i - i1].start() + inner
            if tag == 'delete':
                return None                                   # its word was taken out: for a person
            bare = lambda s: re.sub(r"\W+", '', s).lower()
            same = [j for j in range(j1, j2) if bare(B[j].group()) == bare(A[i].group())]
            if len(same) == 1:                                # a stop or a mark changed
                return B[same[0]].start()
            if i2 - i1 == j2 - j1:                            # word for word
                return B[j1 + i - i1].start() + (inner if inner < len(B[j1 + i - i1].group()) else 0)
            return None
    return None


def johns_of(f):
    return {e['bekker']: e for e in yaml.safe_load(JOHNS.read_text(encoding='utf-8')) if e['dir'] == f['dir']}


def waiting_of(f):
    done = {*f.get('leave_out', []), *johns_of(f)}
    return [e for e in yaml.safe_load(WAITING.read_text(encoding='utf-8')) if e['dir'] == f['dir'] and e['bekker'] not in done]


def build_file(f, doc, waiting=True, law=None, used=None):
    """(entries, notes): what goes into sources/<dir>/anchors.yaml."""
    rows = yaml.safe_load(git('show', f"{f['commit']}:{f['path']}"))
    rows = [dict(r, bekker=str(r['bekker']).strip()) for r in rows]
    extra = [dict(r, bekker=str(r['bekker'])) for r in f.get('extra', [])]
    have = {r['bekker'] for r in rows}
    if twice := have & {r['bekker'] for r in extra}:
        sys.exit(f"{f['dir']}: `extra` repeats {sorted(twice)}")
    if gone := set(f.get('leave_out', [])) - have:
        sys.exit(f"{f['dir']}: `leave_out` names {sorted(gone)}, not in the file")
    if late := set(f.get('as_on_main', [])):                  # a column's first line cannot keep its own: anchor_cuts would cut there
        for e in yaml.safe_load(git('show', f"{doc['main']}:sources/{f['dir']}/anchors.yaml")) or []:
            if str(e['bekker']) in late and not re.search(r'[ab]1$', str(e['bekker'])) and set(e) == {'bekker', 'at'}:
                extra.append(dict(e, bekker=str(e['bekker'])))
    rows = [r for r in rows if r['bekker'] not in f.get('leave_out', [])] + extra
    for n, flag in (f.get('replace') or {}).items():          # an entry that must also open its column
        next(r for r in rows if r['bekker'] == str(n))[flag] = True
    for n, at in (f.get('set') or {}).items():
        next(r for r in rows if r['bekker'] == str(n))['at'] = at
    old, new, notes, bad = prose_of(f, doc['text_before']), prose_of(f), [], []
    # John's ruling of 2026-12-24 on column starts: the places settled without R3 (column-starts/)
    ruled = yaml.safe_load(STARTS.read_text(encoding='utf-8'))['places'].get(f['dir'], {}) if STARTS.exists() else {}
    for r in rows:
        if r['bekker'] in ruled:
            r['at'] = ruled.pop(r['bekker'])
    if ruled and not f.get('leave_out'):
        sys.exit(f"{f['dir']}: column starts settled but not in the file: {sorted(ruled)}")
    result, primary = result_of(f), f['slot'] == 'primary' and not f.get('perseus')
    for r in rows:
        r['at'] = flat(r['at'])
        was = places(old, r['at'])
        now = places(new, r['at'])
        why = 'set again on the mended text'
        if len(was) != 1:
            if not was and len(now) == 1:
                notes.append(f"  {r['bekker']}: the phrase is of the mended text already")
                continue
            if r['bekker'] not in result:
                bad.append(f"{r['bekker']}: {r['at'][:60]!r} found {len(was)} times, and no word number to go by")
                continue
            many = was
            book, chaps = result[r['bekker']]['chapter'].split('.')[-2:]
            mine = [w for w in many if w[0][0] == int(book) and str(w[0][1]) in chaps.split('-')]
            was = mine if len(mine) == 1 else [by_word(f, old, result[r['bekker']])]
            if len(many) > 1 and was[0] in many and primary and r['bekker'][-2:] not in ('a1', 'b1'):
                notes.append(f"  {r['bekker']}: found {len(many)} times in the work, kept: the build looks in its column")
                continue
            why = "ran past its chapter's end" if not many else 'found more than once'
        if len(now) == 1 and now[0][0] != was[0][0]:
            notes.append(f"  {r['bekker']}: kept; its chapter's break has moved")          # en-chapter-breaks
            continue
        to = carry(old, new, *was[0])
        if to is None:
            hand = flat((f.get('by_hand') or {}).get(r['bekker'], ''))
            if hand and len(places(new, hand)) == 1:
                notes.append(f"  {r['bekker']}: by hand: {hand!r}")
                r['at'] = hand
            else:
                bad.append(f"{r['bekker']}: its word was taken out or changed: {r['at'][:60]!r}")
            continue
        if now == [(was[0][0], to)]:
            continue                                          # untouched
        p, early = phrase_at(new, was[0][0], to, primary)
        if p is None:
            bad.append(f"{r['bekker']}: no phrase found once at its place")
            continue
        notes.append(f"  {r['bekker']}: {why}: {r['at'][:50]!r} -> {p[:50]!r}" + (f' (starts {early} words early)' if early else ''))
        r['at'] = p
    for n, e in johns_of(f).items():
        r = next((r for r in rows if r['bekker'] == n), None)
        hits = places(new, e['at'])
        if r is None or len(hits) != 1 or not flat(new[hits[0][0]][:hits[0][1]]).endswith(e['after']):
            bad.append(f"{n}: John's place is not there once: {e['after']!r} | {e['at']!r}")
        else:
            r['at'] = e['at']
    if waiting and not bad:                                   # the numbers John has not ruled on, last: their phrases are of this text
        import rulings
        mine = waiting_of(f)
        notes += rulings.place_waiting(f, rows, new, mine, law or {}, used if used is not None else set())
    return rows, notes, bad


def write_rows(f, rows):
    text = (f"# The Bekker numbers of this translation, each on the first words of its line's English.\n"
            f"# From {f['path']} at {f['commit'][:8]}, by docs/bekker-rehearsal/apply.py.\n")
    for r in rows:
        text += f'- bekker: "{r["bekker"]}"\n  at: {json.dumps(r["at"], ensure_ascii=False)}\n'
        for k in ('cut', 'number', 'inside'):
            if k in r:
                text += f'  {k}: {str(r[k]).lower()}\n'
    assert yaml.safe_load(text) == [{k: r[k] for k in ('bekker', 'at', 'cut', 'number', 'inside') if k in r} for r in rows]
    return text


def edit_manifest(f):
    """Text edit, so the comments stay. The keys go at the end of the slot's block."""
    names = [f['manifest'], *f.get('also_manifests', [])]
    for name in names:
        p = Path('manifests', name)
        text = p.read_text(encoding='utf-8')
        cfg = slot(yaml.safe_load(text), f['slot'])
        if f.get('perseus'):
            if cfg != (want := {'id': f['id'], 'anchors': f"{f['dir']}/anchors.yaml", 'anchor_cuts': True}):
                assert not cfg and text.count('\nenglish:\n') == 1, name
                text = text.replace('\nenglish:\n', f'\nenglish:\n  primary: {{ id: {f["id"]}, anchors: "{f["dir"]}/anchors.yaml", anchor_cuts: true }}\n')
                assert slot(yaml.safe_load(text), 'primary') == want
                p.write_text(text, encoding='utf-8')
            continue
        lines = text.split('\n')
        at = next(i for i, l in enumerate(lines) if re.match(r'\s+dir:\s*"?%s"?\s*(#.*)?$' % re.escape(f['dir']), l))
        pad = re.match(r'\s*', lines[at]).group()
        add = []
        if 'anchors' not in cfg:
            add.append(f'{pad}anchors: "{f["dir"]}/anchors.yaml"')
        if cfg.get('anchor_cuts') is not True:
            add.append(f'{pad}anchor_cuts: true   # the anchors file places the column starts too')
        want = f.get('moved_lines')
        if want is not None and cfg.get('moved_lines') != want:
            missing = [m for m in want if m not in (cfg.get('moved_lines') or [])]
            stale = [m for m in cfg.get('moved_lines') or [] if m not in want]
            if stale:
                sys.exit(f'{name}: declares moves the audit does not: {stale}')
            rows = [f'{pad}  - {{ ' + ', '.join(f'{k}: {json.dumps(v)}' for k, v in m.items()) + ' }' for m in missing]
            key = next((i for i, l in enumerate(lines) if l == f'{pad}moved_lines:'), None)
            if key is None:
                add += [f'{pad}moved_lines:', *rows]
            else:
                end = key + 1
                while lines[end].startswith(pad + '  -'):
                    end += 1
                lines[end:end] = rows
        lines[at + 1:at + 1] = add
        text = '\n'.join(lines)
        new = slot(yaml.safe_load(text), f['slot'])
        assert new['anchor_cuts'] is True and new['anchors'] == f"{f['dir']}/anchors.yaml", name
        assert want is None or sorted(map(str, new['moved_lines'])) == sorted(map(str, want)), name
        p.write_text(text, encoding='utf-8')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--rulings')
    ap.add_argument('--only', type=lambda s: s.split(','))
    ap.add_argument('--waiting-only', action='store_true', help='numbers already in: only set the waiting ones again, by --rulings')
    ap.add_argument('--check', action='store_true', help='write nothing')
    a = ap.parse_args()
    doc, files = load_config(a.only)
    import rulings
    law, used = rulings.law_of(a.rulings), set()
    done, stop = [], []
    for f in files:
        if a.waiting_only:                                    # nothing but sources/ and waiting.yaml is read
            rows = [dict(r, bekker=str(r['bekker'])) for r in yaml.safe_load(Path('sources', f['dir'], 'anchors.yaml').read_text(encoding='utf-8'))]
            mine = waiting_of(f)
            notes, bad = rulings.place_waiting(f, rows, prose_of(f), mine, law, used), []
        else:
            rows, notes, bad = build_file(f, doc, True, law, used)
        dup = sorted({r['bekker'] for r in rows if sum(x['bekker'] == r['bekker'] for x in rows) > 1})
        if dup:
            bad.append(f'doubled: {dup}')
        print(f"{f['dir']}: {len(rows)} entries, {len(notes)} set again or chosen, {len(bad)} faults")
        print('\n'.join(notes + ['  FAULT ' + b for b in bad]), end='\n' if notes or bad else '')
        stop += bad
        done.append((f, rows))
    if not a.only and (odd := set(law.get('numbers') or {}) - used):
        stop.append(f'numbers of no translation: {sorted(odd)}')
    if stop:
        sys.exit(f'{len(stop)} faults; nothing written')
    print(sum(len(r) for _, r in done), 'entries in', len(done), 'files')
    if not a.check:
        for f, rows in done:
            Path('sources', f['dir']).mkdir(exist_ok=True)
            Path('sources', f['dir'], 'anchors.yaml').write_text(write_rows(f, rows), encoding='utf-8')
            if not a.waiting_only:
                edit_manifest(f)
