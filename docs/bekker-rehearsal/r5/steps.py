"""The steps for a line that begins with the end of a sentence (R5), by script, and their test on John's taps.
usage (repo root): PIPELINE_PYTHON docs/bekker-rehearsal/r5/steps.py LINKS DIST          LINKS as for ../r4/measure.py; DIST a build/dist
  2      two words or fewer on the wrong side (../r4/clear-cases/rules.py): the break
  3      seven or more, the sentence's closing words left out of the count: the percentage
  4      by share, the letters of the line before its first . · or ; over all its letters:
         up to 0.25 the next sentence; 0.45 or more the percentage; between, unclear
Step 4 failed the test and is NOT applied (README.md). `share` is None where the line has no stop with more after it."""
import json, re, sys
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = ['pipeline', str(ROOT), str(ROOT / 'r4' / 'clear-cases')]
import rules as C
from rules import A, T, breaks, find
STOP = re.compile('[.;\u00b7\u0387\u037e]')
# The 25 taps the cut-offs were drawn from: twelve of the evening of 24 December, seven cards of the day, six old ones.
SEEN = set("""ga-platt 770b30|ee-solomon 1230b30|ross 1120b20|pol-jowett 1293b30|pol-jowett 1295b25|pol-jowett 1260b20|pol-ellis 1316a1|sr-pickard 168a1|sr-pickard 182a10
|spir-dobson 485a30|mech-forster 853a25|ha-thompson 511b20|da-wallace 406a5|gc-joachim 327a35|mete-webster 340a30|mete-webster 359a5|mete-webster 371a30|mete-webster 377b30
|mete-webster 380a25|ross 1110a15|int-edghill 20b15|int-edghill 20b25|se-owen 174b1|apr-jenkinson 49b25|cat-edghill 14a35""".replace('\n', '').split('|'))
_lines = {}


def greek(dist, work, ref):
    if work not in _lines:
        _lines[work] = {f"{s['column']}{g['n']}": g['text'] for p in sorted(Path(dist, work).glob('book-*.json'))
                        for s in json.loads(p.read_text(encoding='utf-8'))['segments'] for g in s['greek']}
    return _lines[work].get(ref, '')


def share(text):
    m = STOP.search(text)
    letters = lambda t: sum(c.isalpha() for c in t)
    return letters(text[:m.start()]) / letters(text) if m and letters(text[m.end():]) else None


def step(r, text):
    """(step, word in the window or None, lowest count, the same without the closing words, share)"""
    low, places = breaks(r)
    sh, low2 = share(text), low
    pct = None if r['frac'] is None else r['frac'] - r['lo']
    if r['ends'] and r['ends'][0] + 1 < len(r['mine']):
        low2, _ = breaks(r, {w - r['lo'] for _, ws in r['mine'][:r['ends'][0] + 1] for w in ws})
    if low is None:
        return 'no links', None, low, low2, sh
    if low <= 2:
        return '2', min(places, key=lambda p: abs(p - (r['pos'] - r['lo']))), low, low2, sh
    if low2 is not None and low2 >= 7:
        return '3', pct, low, low2, sh
    if sh is None:
        return 'no stop', None, low, low2, sh
    return ('4 next', None, low, low2, sh) if sh <= .25 else ('4 percentage', pct, low, low2, sh) if sh >= .45 else ('4 unclear', None, low, low2, sh)


if __name__ == '__main__':
    links, dist = sys.argv[1:]
    work = {f['dir']: f['work'] for f in yaml.safe_load((ROOT / 'files.yaml').read_text(encoding='utf-8'))['files']}
    rows = []
    for d, n, r, tap in C.taps(links):
        text = greek(dist, work[d], n)
        s = step(r, text)
        if s[0].startswith('4'):
            rows.append((d, n, s, None if s[1] is None else s[1] - tap, r['pos'] - r['lo'] - tap, r['ends'] and r['ends'][0] + 1, text))
    for d, n, s, off, now, closing, text in rows:
        print('seen ' if f'{d} {n}' in SEEN else 'FRESH', f'{d} {n}: step {s[0]}, share {s[4]:.3f}, off {off}, present rules off {now}, closing words {closing} | {text}')
    fresh = [x for x in rows if f'{x[0]} {x[1]}' not in SEEN and x[3] is not None]
    print(len(fresh), 'fresh taps step 4 places;', sum(abs(x[3]) <= 2 for x in fresh), 'within two words,', sum(abs(x[3]) <= 5 for x in fresh), 'within five; the present rules', sum(abs(x[4]) <= 2 for x in fresh), 'and', sum(abs(x[4]) <= 5 for x in fresh))
