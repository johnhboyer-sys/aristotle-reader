"""Where every English number stands in a built corpus, against the proposals and against another build.

usage (repo root, after the build):
  uv run --project pipeline python docs/bekker-rehearsal/landed.py BEFORE AFTER [--out unproposed.tsv] [--compare]
BEFORE and AFTER are copies of build/dist (main's, and the one with the numbers in). AFTER is measured
against sources/<dir>/anchors.yaml as it stands. Exits 1 if a number is missing, doubled, off its word or
out of an order the manifest declares, if a translation's words are not the source's, or if it examined nothing.

A place is the count of letters (spaces aside) before the number in the whole translation, so a break
in a column or paragraph does not move it. Every translation in both builds is compared, audited or not."""
import argparse, bisect, difflib, json, re, sys
from collections import Counter
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
sys.path[:0] = ['pipeline', str(HERE)]
import apply as A

solid = lambda t: re.sub(r'\s+', '', t)
key = lambda ref: (int(re.match(r'\d+', ref)[0]), re.search(r'[ab]', ref)[0], int(re.search(r'\d+$', ref)[0]))


def read(dist, work):
    """{slot: (text without spaces, [(number, place, real)])} for every translation of the built work."""
    out = {}
    for p in sorted(Path(dist, work).glob('book-*.json')):
        for seg in json.loads(p.read_text(encoding='utf-8'))['segments']:
            pieces = {'english': [seg['english']] if seg.get('english') else [], 'ross': seg.get('ross') or [], 'third': seg.get('third') or []}
            pieces.update({'overlay:' + k: v for k, v in (seg.get('overlays') or {}).items()})
            for slot, ps in pieces.items():
                texts, ticks, size = out.setdefault(slot, ([], [], [0]))
                for x in ps:
                    for t in x.get('bekker') or []:
                        n = f"{t.get('column') or seg['column']}{t['n'] % 1000}"
                        ticks.append((n, size[0] + len(solid(x['text'][:t['offset']])), bool(t.get('real'))))
                    s = solid(x['text'])
                    texts.append(s)
                    size[0] += len(s)
    return {k: (''.join(a), b) for k, (a, b, _) in out.items() if a}


def slot_name(f, manifest):
    s = f['slot']
    return {'primary': 'english', 'secondary': 'ross', 'third': 'third'}.get(s) or 'overlay:' + A.slot(manifest, s)['id']


def carry(a, b):
    """A function from a place in the text a to the same place in b."""
    if a == b:
        return lambda i: i
    # whole-text matching is slow: match by lines cut at the same marks
    cut = lambda t: re.findall(r'[^.;:?]*[.;:?]|[^.;:?]+$', t)
    A_, B_ = cut(a), cut(b)
    sa, sb = [0], [0]
    for x in A_: sa.append(sa[-1] + len(x))
    for x in B_: sb.append(sb[-1] + len(x))
    runs = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A_, B_, autojunk=False).get_opcodes():
        if tag == 'equal':
            runs.append((sa[i1], sa[i2], sb[j1]))
        else:
            x, y = a[sa[i1]:sa[i2]], b[sb[j1]:sb[j2]]
            for m in difflib.SequenceMatcher(None, x, y, autojunk=False).get_matching_blocks():
                if m.size:
                    runs.append((sa[i1] + m.a, sa[i1] + m.a + m.size, sb[j1] + m.b))
    starts = [r[0] for r in runs]

    def to(i):
        k = bisect.bisect_right(starts, i) - 1
        if k < 0:
            return 0
        lo, hi, at = runs[k]
        return at + min(i, hi) - lo
    return to


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('before'); ap.add_argument('after'); ap.add_argument('--out')
    ap.add_argument('--compare', action='store_true', help='only compare the two builds: after a repair, before the numbers')
    a = ap.parse_args()
    doc, files = A.load_config()
    files = [] if a.compare else files
    faults, rows, seen, audited = [], [], 0, {}
    if files:
        print(f"{'translation':16}{'proposed':>9}{'landed':>8}{'missing':>8}{'doubled':>8}{'off':>5}{'order':>6}{'others':>7}")
    built = {}
    for f in files:
        man = yaml.safe_load(Path('manifests', f['manifest']).read_text(encoding='utf-8'))
        slot = slot_name(f, man)
        audited[f['work'], slot] = f
        text, ticks = built.setdefault(f['work'], read(a.after, f['work']))[slot]
        prose, base, at = A.prose_of(f), {}, 0
        for k in sorted(prose):
            base[k] = at
            at += len(solid(prose[k]))
        if text != ''.join(solid(prose[k]) for k in sorted(prose)):
            # the page may leave note marks and furniture out; then places are carried over
            whole = ''.join(solid(prose[k]) for k in sorted(prose))
            shift = carry(whole, text)
            if sorted(Counter(re.sub(r'\[\^[^\]]*\]', '', whole)).items()) != sorted(Counter(re.sub(r'\[\^[^\]]*\]', '', text)).items()):
                faults.append(f"{f['dir']}: the page's words are not the source's ({len(text)} letters against {len(whole)})")
        else:
            shift = lambda i: i
        entries = [e for e in yaml.safe_load(Path('sources', f['dir'], 'anchors.yaml').read_text(encoding='utf-8')) if e.get('number') is not False]
        want, vague, late = {}, [], set(f.get('as_on_main', []))      # left as on main: not held to a word here
        for e in entries:
            hits = A.places(prose, e['at'])
            col = str(e['bekker'])
            if col in late:
                continue
            if len(hits) != 1:
                result = A.result_of(f)
                b, c = result[col]['chapter'].split('.')[-2:]
                hits = [h for h in hits if h[0][0] == int(b) and str(h[0][1]) in c.split('-')]
            if len(hits) != 1:
                vague.append(col)
                continue
            (k, off), = hits
            want[col] = shift(base[k] + len(solid(prose[k][:off])))
        have = {}
        for n, p, real in ticks:
            have.setdefault(n, []).append((p, real))
        missing = [n for n in want if n not in have]
        doubled = [n for n, v in have.items() if len(v) > 1]
        off = [(n, have[n][0][0] - want[n]) for n in want if n in have and all(p != want[n] for p, _ in have[n])]
        others = [n for n in have if n not in want]
        # order: runs back in the text must be ones the proposal itself makes (moved lines it declares)
        line = [n for n, p, _ in sorted(ticks, key=lambda t: t[1])]
        back = [(x, y) for x, y in zip(line, line[1:]) if key(y) < key(x)]
        moved = A.slot(man, f['slot']).get('moved_lines') or []
        known = {r['column'] for r in moved} | {r['into'] for r in moved if r.get('into')}
        wrong = [b for b in back if not {re.sub(r'\d+$', '', x) for x in b} & known and not set(b) & ({*f.get('runs_back', [])} | late)]
        print(f"{f['dir']:16}{len(entries):9}{len(want) - len(missing) - len(off):8}{len(missing):8}{len(doubled):8}{len(off):5}{len(wrong):6}{len(others):7}")
        if back and not wrong:
            print('   declared moves run back at', back)
        if others:
            print('   on the page, not proposed:', others)
        for what, v in (('missing', missing), ('doubled', doubled), ('off its word', off), ('out of order', wrong), ('place unclear', vague)):
            if v:
                faults.append(f"{f['dir']}: {what}: {v}")
        seen += len(want)
    works = sorted(p.name for p in Path(a.before).iterdir() if list(p.glob('book-*.json')))
    gone = Counter()
    for w in works:
        b, c = read(a.before, w), built.get(w) or read(a.after, w)
        for slot in sorted(set(b) | set(c)):
            if slot not in b or slot not in c:
                faults.append(f'{w} {slot}: in one build only')
                continue
            shift = carry(b[slot][0], c[slot][0])
            x, y = {n: p for n, p, _ in b[slot][1]}, {n: p for n, p, _ in c[slot][1]}
            f = audited.get((w, slot))
            named = {str(e['bekker']) for e in yaml.safe_load(Path('sources', f['dir'], 'anchors.yaml').read_text(encoding='utf-8'))} - set(f.get('as_on_main', [])) if f else set()
            words = lambda t, i, j: len(re.findall(r"[A-Za-z’'-]+", t[min(i, j):max(i, j)]))
            for n in sorted(set(x) | set(y), key=key):
                kind = 'gone' if n not in y else 'new' if n not in x else 'moved' if shift(x[n]) != y[n] else None
                if not kind:
                    continue
                gone[('proposed ' if n in named else 'NOT PROPOSED ') + kind] += 1
                rows.append((w, slot, n, kind, 'proposed' if n in named else 'not proposed',
                             str(shift(x[n])) if n in x else '', str(y[n]) if n in y else '', c[slot][0][y[n]:y[n] + 30] if n in y else ''))
    print(dict(gone), 'against', a.before)
    for r in rows:
        if r[4] == 'not proposed':
            print('   ', *r)
    if a.out:
        Path(a.out).write_text('\n'.join(['work\tslot\tnumber\twhat\tproposed\tletters before, then\tnow\tstands at'] + ['\t'.join(r) for r in rows if r[4] == 'not proposed']) + '\n', encoding='utf-8')
    if not works or not (seen or a.compare):
        faults.append('examined nothing')
    print(f'{seen} numbers examined; {len(faults)} faults', *faults, sep='\n  ')
    sys.exit(bool(faults))


if __name__ == '__main__':
    main()
