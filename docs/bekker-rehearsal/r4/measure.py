"""The R4 measure: how much of the English stands on the wrong side if the number goes to the line's own first words.
usage (repo root): PIPELINE_PYTHON docs/bekker-rehearsal/r4/measure.py LINKS
LINKS is a folder of <audit key>/dump.jsonl, one row a number, written by each audit's prep.py run on a copy of the rule code of
claude/level-space whose place() also writes out, for the words around the number, the Greek lines each word renders (`rel`: 0 this
line, -1 the one before, 1 the next), sentence starts (`stop`), and where the window begins (`lo`). links.patch is that change.

  score = (words of earlier lines after the number + this line's own words before it) / this line's own words
counted in the English sentence the number stands in. 0.64 or more: the percentage. Under 0.30: the line's own first words. Between: read.
Prints John's ten answers beside the scores."""
import json, re, sys
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
sys.path[:0] = ['pipeline', str(HERE.parent), str(HERE.parent / 'column-starts')]
import table as T
bare = lambda s: [x for x in (re.sub(r"[^a-zα-ωά-ώἀ-ῼ]", '', w.lower()) for w in re.findall(r"[^\s\-—–⁠]+", s)) if x]


def find(r, phrase):
    """The window's word on which the phrase begins, the nearest to the rules' place."""
    words = [(j, p) for j, x in enumerate(r['words']) for p in bare(x)]
    for n in (5, 4, 3, 2, 1):
        want = bare(phrase)[:n]
        hits = [words[i][0] for i in range(len(words) - n + 1) if [y for _, y in words[i:i + n]] == want] if len(want) == n else []
        if hits:
            return min(hits, key=lambda j: abs(j + r['lo'] - r['pos']))


def measure(r, p):
    rel, stop = r['rel'], r['stop']
    a, b = p, p + 1
    while a > 0 and not stop[a]:
        a -= 1
    while b < len(rel) and not stop[b]:
        b += 1
    after = sum(bool(rel[j]) and max(rel[j]) < 0 for j in range(p, b))
    before = sum(0 in rel[j] and min(rel[j]) >= 0 for j in range(a, p))
    later = sum(bool(rel[j]) and min(rel[j]) > 0 for j in range(a, p))
    line = max(1, sum(0 in x and min(x) >= 0 for x in rel[max(0, a - 60):b + 60]))
    return dict(earlier_after=after, own_before=before, later_before=later, line=line, score=(after + before) / line, literal=(after + before + later) / line)


if __name__ == '__main__':
    files = {f['dir']: f for f in yaml.safe_load((HERE.parent / 'files.yaml').read_text(encoding='utf-8'))['files']}
    waiting = {f"{e['dir']} {e['bekker']}": e for e in yaml.safe_load((HERE.parent / 'waiting.yaml').read_text(encoding='utf-8'))}
    for name, c in json.loads((HERE / 'choices.json').read_text(encoding='utf-8')).items():
        if c['by'] not in ('John', 'blind test'):
            continue
        d, n = name.split()
        r = next(x for x in map(json.loads, open(Path(sys.argv[1]) / f'{T.key_of(files[d])}-C' / 'dump.jsonl', encoding='utf-8')) if x['n'] == n)
        m = measure(r, find(r, waiting[name]['readers']))
        said = {'rule': 'percentage', 'readers': 'own words', 'today': 'not asked yet'}[c['take']]
        print(f"{name:22} John: {said:14} score {m['score']:.2f} -> {'percentage' if m['score'] >= .64 else 'own words' if m['score'] < .3 else 'read'}   (counting later lines' words too: {m['literal']:.2f})")
