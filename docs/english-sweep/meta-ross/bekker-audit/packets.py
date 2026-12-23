"""The blind readers' folder, from prep.py's OUT: Greek and English, no places. python3 -I packets.py OUT AUDIT
AUDIT gets BRIEF.md, check.py, words.json (words only), packets/<book>-<k>.md and .json, answers/. Places stay in OUT."""
import json, os, shutil, sys
O, A = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(f'{O}/chapters.json')); T = json.load(open(f'{O}/ticks.json'))
for d in ('packets', 'answers'): os.makedirs(f'{A}/{d}', exist_ok=True)
for f in ('BRIEF.md', 'THIRD.md', 'check.py'):
    if os.path.exists(f'{H}/{f}'): shutil.copy(f'{H}/{f}', A)
json.dump(dict(ch={t['bekker']: t['chapter'] for t in T}, words={k: c['words'] for k, c in C.items()}), open(f'{A}/words.json', 'w'))
star = {t['bekker'] for t in T}
def english(c, lo=0, hi=None, opt={}):
    hi = len(c['words']) if hi is None else hi; e, p = '', c['wstart'][lo]
    for i in range(lo, hi):
        s = c['wstart'][i]; e += c['raw'][p:s] + (f'[{opt[i]}] ' if i in opt else '') + (f'‹{i}›' if i % 5 == 0 else ''); p = s
    return e + c['raw'][p:c['wend'][hi - 1]] + (c['raw'][c['wend'][hi - 1]:] if hi == len(c['words']) else '')
def greek(c, j, up=3, down=3): L = c['greek']; return [('* ' if q == j else '  ') + f'{L[q][0]}  {L[q][1]}' for q in range(max(0, j - up), min(len(L), j + down + 1))]
if __name__ == '__main__':
    tot = 0
    for b in range(1, 15):
        ks = [k for k in C if k.split('.')[0] == str(b)]; size = {k: sum(t['chapter'] == k for t in T) for k in ks}; all_ = sum(size.values()); N = max(1, round(all_ / 55)); groups, run, done = [[]], 0, 0
        for k in ks:
            if run and done + run + size[k] / 2 > all_ * len(groups) / N and len(groups) < N: done += run; run = 0; groups.append([])
            groups[-1].append(k); run += size[k]
        for g, gs in enumerate(groups, 1):
            out, mine = [], []
            for k in gs:
                c = C[k]; out.append(f"# Book {b}, chapter {k.split('.')[1]}\n\n## Greek\n")
                for l, text, first, (s, n), _ in c['greek']:
                    here = '… ' + ' '.join(text.split()[first:]) if first else text
                    if l in star and any(t['bekker'] == l and t['chapter'] == k for t in T): mine.append(l); out.append(f'* {l}  {here}  [s {s}/{n}]')
                    else: out.append(f'  {l}  {here}')
                out.append('\n## English\n\n' + english(c).strip() + '\n')
            open(f'{A}/packets/{b}-{g}.md', 'w').write('\n'.join(out)); json.dump(mine, open(f'{A}/packets/{b}-{g}.json', 'w')); tot += len(mine)
            print(f'{b}-{g}', f'{gs[0]}..{gs[-1]}', len(mine), os.path.getsize(f'{A}/packets/{b}-{g}.md'))
    assert tot == len(T), (tot, len(T))
