"""Corrections to vendored texts: each {old, new} must occur exactly once where it is applied.

The lists are made by comparing two copies of a text and judging each disagreement (see
docs/aquinas-commentary/aquinas-cc-diff-2026-12-05.md); every entry says why, and who checked it.

    load(path, keys) -> fixes               exits unless the list is non-empty, its ids are unique, and
                                           each entry names exactly one of `keys` (where it applies)
    apply(text, fixes, where, used) -> text exits if an `old` does not occur exactly once (overlapping
                                           occurrences counted); counts each use in `used`
    check_used_once(fixes, used, where)    exits unless every entry was applied exactly once
    python3 -I corrections.py              checks aquinas-meta-rowan/corrections.json against the saved
                                           Isidore pages (no build step applies those yet)
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path, keys):
    fixes = json.load(open(path, encoding='utf-8'))
    if not fixes:
        sys.exit(f'{path}: empty, nothing to apply')
    ids = Counter(f.get('id') for f in fixes)
    if None in ids or any(n > 1 for n in ids.values()):
        sys.exit(f'{path}: ids missing or repeated: {[i for i, n in ids.items() if i is None or n > 1]}')
    for f in fixes:
        if sum(k in f for k in keys) != 1:
            sys.exit(f'{path}: {f["id"]} must name exactly one of {keys}')
    return fixes


def apply(text, fixes, where, used):
    for f in fixes:
        n = len(re.findall('(?=' + re.escape(f['old']) + ')', text))
        if n != 1:
            sys.exit(f'{where}: correction {f["id"]} finds its text {n} times, not once: {f["old"]!r}')
        text = text.replace(f['old'], f['new'])
        used[f['id']] += 1
    return text


def check_used_once(fixes, used, where):
    bad = [(f['id'], used[f['id']]) for f in fixes if used[f['id']] != 1]
    if bad:
        sys.exit(f'{where}: corrections not applied exactly once (id, times): {bad}')


def main():
    fixes = load(HERE / 'aquinas-meta-rowan/corrections.json', ('file',))
    en = HERE / 'aquinas-meta-rowan/en'
    by_file, used = {}, Counter()
    for f in fixes:
        if not re.fullmatch(r'Metaphysics\d+\.htm', f['file']) or not (en / f['file']).is_file():
            sys.exit(f'{f["id"]}: file must be one of the saved pages in en/, not {f["file"]!r}')
        by_file.setdefault(f['file'], []).append(f)
    for name, fs in sorted(by_file.items()):
        apply((en / name).read_text(encoding='utf-8'), fs, name, used)
    check_used_once(fixes, used, 'aquinas-meta-rowan/corrections.json')
    print(f'{len(fixes)} Rowan corrections, each found once, in {len(by_file)} files')


if __name__ == '__main__':
    main()
