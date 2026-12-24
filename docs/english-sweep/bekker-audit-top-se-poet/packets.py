"""Packets for the blind readers, from prep.py's chapters.json and ticks.json: Greek and English, no places. After the DA audit's packets.py.
python3 -I packets.py OUT READ [size]     READ is a folder apart, with nothing in it about the present or the script's places
python3 -I check.py ANSWERS.json          (READ/check.py is a copy of this file) tests an answer's form"""
import json, os, re, shutil, sys
low = lambda s: [w.lower().replace('’', "'") for w in re.findall(r"[A-Za-z’'-]+", s)]
def check(f):
    R = os.path.dirname(os.path.abspath(__file__)); K = json.load(open(f'{R}/check.json')); A = json.load(open(f)); stem = os.path.basename(f)[:-5]; want = json.load(open(f"{R}/packets/{stem.rsplit('-', 1)[0]}.json")); W_, C_ = K['words'], K['lines']; bad = []; work = re.match('Top|SE|Poet', stem).group(); got = [x['n'] for x in A]
    if got != want: bad.append(f'missing {[n for n in want if n not in got]} extra {[n for n in got if n not in want]} (or out of order)')
    last = (None, -1)
    for x in A:
        ch, k, n = C_[work + x['n']]; W = W_[ch]
        for o in [x] + [x[q] for q in ('objection', 'better', 'other') if x.get(q)]:
            w = low(o['w']); i = o['i']
            if not w or low(' '.join(W[i:i + len(w)])) != w: bad.append(f"{x['n']}: word {i} is {' '.join(W[i:i + 5])!r}, not {o['w']!r}; those words stand at {[j for j in range(max(0, i - 25), i + 26) if low(' '.join(W[j:j + len(w)])) == w]}")
        if x.get('rule') not in ('R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7'): bad.append(f"{x['n']}: rule {x.get('rule')}")
        if x.get('rule') in ('R3', 'R4') and 'settled' not in x and not x.get('span'): bad.append(f"{x['n']}: {x['rule']} needs span [A, B]")
        if x.get('span') and x.get('rule') in ('R3', 'R4', 'R5'):
            a, b = x['span']; v = a + round(k / n * (b - a + 1))
            if abs(v - x['i']) > 1: bad.append(f"{x['n']}: [{k}/{n}] of words {a}-{b} is word {v}, not {x['i']}")
        frac = x.get('rule') in ('R3', 'R4') or x.get('rule') == 'R5'
        if frac and not x.get('other'): bad.append(f"{x['n']}: {x['rule']} needs `other`")
        if x.get('other') and x.get('prefer') not in ('rule', 'other', 'same'): bad.append(f"{x['n']}: prefer must be rule, other or same")
        if x.get('other') and (abs(x['other']['i'] - x['i']) <= 2) != (x['prefer'] == 'same'): bad.append(f"{x['n']}: `same` is for two words within two of each other")
        if not x.get('why'): bad.append(f"{x['n']}: no why")
        if last[0] == ch and x['i'] <= last[1]: print('runs backwards, look again:', x['n'], x['i'], 'after', last[1])
        last = (ch, x['i'])
    print('\n'.join(bad) if bad else f'OK {len(A)}'); sys.exit(bool(bad))
def main():
    O, R = sys.argv[1:3]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 75; work = os.path.basename(O); C = json.load(open(f'{O}/chapters.json')); T = [t for t in json.load(open(f'{O}/ticks.json')) if t['greek']]
    for d in ('packets', 'answers'): os.makedirs(f'{R}/{d}', exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__)); shutil.copy(__file__, f'{R}/check.py'); shutil.copy(f'{here}/BRIEF.md', f'{R}/BRIEF.md')
    K = json.load(open(f'{R}/check.json')) if os.path.exists(f'{R}/check.json') else dict(words={}, lines={}); star = {t['line']: t for t in T}
    for t in T: g = next(g for g in C[t['chapter']]['greek'] if g[0] == t['line']); K['words'][work + t['chapter']] = C[t['chapter']]['words']; K['lines'][work + t['bekker']] = [work + t['chapter'], *g[3]]
    json.dump(K, open(f'{R}/check.json', 'w')); groups = []
    for b in dict.fromkeys(k.split('.')[0] for k in C):
        ks = [k for k in C if k.split('.')[0] == b]; size = {k: sum(t['chapter'] == k for t in T) for k in ks}; tot = sum(size.values()); m = max(1, round(tot / N)); gs = [[]]; done = 0
        for k in ks:
            if gs[-1] and len(gs) < m and done + size[k] / 2 > tot * len(gs) / m: gs.append([])
            gs[-1].append(k); done += size[k]
        groups += [(f'{work}{b}{chr(97 + i)}', g) for i, g in enumerate(gs)]
    for name, ks in groups:
        out, mine = [], []
        for k in ks:
            c = C[k]; out.append(f"# Book {k.split('.')[0]}, chapter {k.split('.')[1]}\n\n## Greek\n")
            for l, text, first, (s, n), _ in c['greek']:
                txt = ' '.join(text.split()[first:]) if first else text; shown = l.replace('~2', ''); tw = '   (this line number is printed twice in this Greek; the starred printing is the one to place)' if l in star and star[l]['twice'] and True else ''
                if l in star and star[l]['chapter'] == k: mine.append(star[l]['bekker']); out.append(f'* {shown}  {txt}  [s {s}/{n}]{tw}')
                else: out.append(f'  {shown}  {txt}')
            raw = c['raw']; e = ''; p = 0
            for i, s in enumerate(c['wstart']):
                if i % 5 == 0: e += raw[p:s] + f'‹{i}›'; p = s
            out.append('\n## English\n\n' + e + raw[p:] + '\n')
        open(f'{R}/packets/{name}.md', 'w').write('\n'.join(out)); json.dump(mine, open(f'{R}/packets/{name}.json', 'w')); print(name, ks, len(mine), os.path.getsize(f'{R}/packets/{name}.md'))
if __name__ == '__main__': check(sys.argv[1]) if os.path.basename(sys.argv[0]) == 'check.py' else main()
