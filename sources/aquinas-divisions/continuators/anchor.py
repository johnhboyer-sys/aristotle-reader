"""python3 -I anchor.py <Work> <outline.json> : adds `from`, a Bekker reference, to each part, as ../anchor.py does.

Int, Pol, GC, Mete: ../anchor.py itself, on these paragraphs (in/) and Moerbeke's Latin (../../moerbeke/): the reference
is the start of the block of text that holds the lemma, so it is approximate. `from_how` says how it was found.
Cael: no Latin of Aristotle is printed after 302b20, so the references come from cael-bekker.json, where each lemma was
found by reading the Greek (../../../corpus/greek/Cael.tsv); `from_how` is "greek".
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('anchor1', HERE.parent / 'anchor.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


class Here:   # ../anchor.py reads <here>/in and <here>'s parent/moerbeke
    parent = HERE.parent.parent

    def __truediv__(self, x):
        return HERE / x


def main(work, path):
    if work != 'Cael':
        base.HERE = Here()
        base.main([work, path])
        return
    refs = json.load(open(HERE / 'cael-bekker.json', encoding='utf-8'))
    out = json.load(open(path, encoding='utf-8'))
    lost = [n['id'] for n in out if n['id'] not in refs]
    if lost or not out:
        sys.exit(f'no reference for {lost[:10]}')
    for n in out:
        n['from'], n['from_how'] = refs[n['id']], 'greek'
    Path(path).with_suffix('.anchored.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'{path}: {len(out)} parts, all from the Greek')


if __name__ == '__main__':
    main(*sys.argv[1:3])
