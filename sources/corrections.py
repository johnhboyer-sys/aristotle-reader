"""Corrections to vendored texts: each {old, new} must occur exactly once where it is applied.

The lists are made by comparing two copies of a text and judging each disagreement (see
docs/aquinas-commentary/aquinas-cc-diff-2026-12-05.md); every entry says why, and who checked it.

    apply(text, fixes, where) -> text      exits if an `old` is not found exactly once
    python3 -I corrections.py              checks aquinas-meta-rowan/corrections.json against the saved
                                           Isidore pages (no build step applies those yet)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def apply(text, fixes, where):
    for f in fixes:
        n = text.count(f['old'])
        if n != 1:
            sys.exit(f'{where}: correction {f["id"]} finds its text {n} times, not once: {f["old"]!r}')
        text = text.replace(f['old'], f['new'])
    return text


def check_unused(fixes, used, where):
    left = [f['id'] for f in fixes if f['id'] not in used]
    if left:
        sys.exit(f'{where}: corrections never applied: {left}')


def main():
    fixes = json.load(open(HERE / 'aquinas-meta-rowan/corrections.json', encoding='utf-8'))
    if not fixes:
        sys.exit('aquinas-meta-rowan/corrections.json is empty: nothing checked')
    by_file = {}
    for f in fixes:
        by_file.setdefault(f['file'], []).append(f)
    for name, fs in sorted(by_file.items()):
        apply((HERE / 'aquinas-meta-rowan/en' / name).read_text(encoding='utf-8'), fs, name)
    print(f'{len(fixes)} Rowan corrections, each found once, in {len(by_file)} files')


if __name__ == '__main__':
    main()
