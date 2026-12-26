"""Do the level columns' words stand in the built pages where their files say? And if a step moved them, carry them along.

usage (repo root): uv run --project pipeline python docs/bekker-rehearsal/level_check.py NEW [OLD --write]
NEW and OLD are copies of build/dist, OLD the last one the files fitted. The files are the working tree's
(pipeline/data/level). With --write every word that is out of place in NEW and stood right in OLD goes to the
same word in NEW, across a chapter's start too. Words that were out of place in OLD as well are left alone.
Exits 1 if a word that stood right in OLD does not stand right in NEW."""
import difflib, json, re, sys
from pathlib import Path

WORD = re.compile(r"[A-Za-z’'-]+")                                          # the reader's resolveWords
low = lambda w: w.lower().replace('’', "'")


def read(path):
    """({slot: [(chapter, place in it, word)] in reading order}, {(column, line): tokens})"""
    out, size, chapter, count = {}, {}, None, {}

    def add(slot, ch, text):
        for w in WORD.findall(text):
            k = count.get((slot, ch), 0)
            out.setdefault(slot, []).append((ch, k, low(w)))
            count[slot, ch] = k + 1
    for s in json.loads(path.read_text(encoding='utf-8'))['segments']:
        for g in s['greek']:
            size[s['column'], f"{g['n']}{g.get('sub') or ''}"] = len(g['tokens'])
        text, at = (s.get('english') or {}).get('text', ''), 0
        for c in s.get('chapterStarts') or []:
            add('english', chapter, text[at:c['engOffset']])
            at, chapter = c['engOffset'], c['chapter']
        add('english', chapter, text[at:])
        for slot, ps in {'secondary': s.get('ross'), 'third': s.get('third'), **{'overlay:' + k: v for k, v in (s.get('overlays') or {}).items()}}.items():
            for x in ps or []:
                add(slot, x['chapter'], x['text'])
    return out, size


def main():
    args = [a for a in sys.argv[1:] if a != '--write']
    new_dist, old_dist, write = Path(args[0]), Path(args[1]) if len(args) > 1 else None, '--write' in sys.argv
    if write and not old_dist:
        sys.exit('--write needs OLD')
    total = out_of_place = left = 0
    for p in sorted(Path('pipeline/data/level').glob('*/book-*.json')):
        path = Path(p.parent.name, p.name)
        if not (new_dist / path).exists():
            continue
        raw = p.read_text(encoding='utf-8')
        doc, (new, size) = json.loads(raw), read(new_dist / path)
        old = None
        for slot, t in doc['t'].items():
            seq = new.get(slot, [])
            at = {(c, k): w for c, k, w in seq}
            miss = [j for j, r in enumerate(t['a']) if at.get((r[3], r[4])) != low(r[5]) or r[2] >= size.get((r[0], r[1]), 0)]
            total += len(t['a'])
            if not miss:
                continue
            fixed = 0
            if old_dist:
                old = old or read(old_dist / path)
                was = old[0].get(slot, [])
                place = {(c, k): i for i, (c, k, _) in enumerate(was)}
                ops = difflib.SequenceMatcher(None, [w for *_, w in was], [w for *_, w in seq], autojunk=False).get_opcodes()
                right = [j for j in miss if (i := place.get((t['a'][j][3], t['a'][j][4]))) is not None and was[i][2] == low(t['a'][j][5])
                         and at.get((t['a'][j][3], t['a'][j][4])) != low(t['a'][j][5])]
                for j in right:
                    r = t['a'][j]
                    i = place[r[3], r[4]]
                    tag, i1, i2, j1, j2 = next(o for o in ops if o[1] <= i < o[2])
                    k = j1 + i - i1 if tag == 'equal' else min(j1 + i - i1, max(j1, j2 - 1))
                    if tag != 'equal' and not (seq[k][2] in r[5].lower() or r[5].lower() in seq[k][2]):
                        k = next((x for x in range(max(j1 - 2, 0), min(j2 + 2, len(seq))) if seq[x][2] and low(r[5]).startswith(seq[x][2])), None)
                    if k is None:
                        continue
                    r[3], r[4] = seq[k][0], seq[k][1]
                    if seq[k][2] != low(r[5]):
                        r[5] = seq[k][2]                                   # a break now parts the word
                    fixed += 1
                left += len(right) - fixed if write else len(right)
            else:
                out_of_place += len(miss)
            print(p.parent.name, p.name, slot, f'{len(miss)} of {len(t["a"])} out of place' + (f', {fixed} of them {"moved" if write else "can be moved"}' if old_dist else ''))
        if write:
            style = next(s for s in (dict(ensure_ascii=False, separators=(',', ':')), dict(separators=(',', ':')), dict(ensure_ascii=False), {})
                         if json.dumps(json.loads(raw), **s) == raw.rstrip('\n'))
            now = json.dumps(doc, **style) + raw[len(raw.rstrip('\n')):]
            if now != raw:
                p.write_text(now, encoding='utf-8')
    print(total, 'words;', f'{left} that stood right before do not now' if old_dist else f'{out_of_place} out of place')
    sys.exit(not total or left > 0)


if __name__ == '__main__':
    main()
