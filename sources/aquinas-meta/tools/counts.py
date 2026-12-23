"""Counts for the README files, put between the lines <!-- counts --> and <!-- end --> of ../README.md and ../placement/README.md.
python3 -I counts.py"""
import collections, glob, json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(H + '/..'); load = lambda p: json.load(open(p, encoding='utf-8'))
P = [load(f) for f in sorted(glob.glob(T + '/placement/[0-9]*-[0-9]*.json'))]; Q = glob.glob(T + '/placement/second-reader/*.json')
if len(P) != 150: sys.exit(f'{len(P)} lectures')
c = lambda k, i: collections.Counter(x[i] for p in P for x in p[k]); A = load(T + '/aquinas-metaphysics.json')
row = lambda n, d: f"| {n} | {sum(d.values())} | {d['high']} | {d['medium']} | {d['low']} |"
refs = [r for p in P for r in p['refs']]
place = '\n'.join(['| | all | high | medium | low |', '|---|---|---|---|---|', row('Greek lines, each with its piece of Ross', c('ross', 3)), row('Starts of passages', c('starts', 'conf')), row('Paragraphs of Aquinas', c('paras', 'conf')), '',
 f"{len(P)} lectures. {sum(len(s['ids']) for p in P for s in p['starts'])} parts of the draft division have a start; {sum(not s['ids'] for p in P for s in p['starts'])} starts belong to no part. {sum(len(p['marks']) for p in P)} marked quotations. {len(refs)} references to other places, {sum(bool(r.get('work')) for r in refs)} of them found. {sum(bool(x.get('back')) for p in P for x in p['paras'])} paragraphs go back to earlier lines. {sum(len(p['doubts']) for p in P)} notes."])
agree = [l for l in subprocess.run([sys.executable, '-I', H + '/agree.py', T + '/placement', T + '/placement/second-reader'], capture_output=True, text=True, env=os.environ).stdout.split('\n') if ' compared; ' in l]
tab = ['| | compared | exact | within one line | worse |', '|---|---|---|---|---|']
for l in agree:
    n, m = l.split(': ', 1); g = re.match(r'(\d+) compared; exact (.*?), within one line (.*?), worse (.*)$', m); tab.append(f'| {n[0].upper() + n[1:]} | {g[1]} | {g[2]} | {g[3]} | {g[4]} |')
if len(tab) < 6: sys.exit('the two readers were not compared')
text = [r for r in A if r['n'] != 'pr']
build = f"{len(text)} paragraphs and the prooemium; {sum('en_from' in r for r in A)} of them take their English from Isidore's other page. {sum(len(r['la'].split()) for r in A):,} words of Latin, {sum(len(r['en'].split()) for r in A):,} of English."
for f, d in ((T + '/README.md', {'build': build}), (T + '/placement/README.md', {'place': place, 'agree': f'{len(Q)} lectures of 150.\n\n' + '\n'.join(tab)})):
    s = open(f, encoding='utf-8').read()
    for k, v in d.items():
        s, n = re.subn(f'<!-- {k} -->.*?<!-- end -->', lambda m: f'<!-- {k} -->\n{v}\n<!-- end -->', s, flags=re.S)
        if n != 1: sys.exit(f'{f}: no place for {k}')
    open(f, 'w', encoding='utf-8').write(s)
print(build, place, '\n'.join(tab), sep='\n\n')
