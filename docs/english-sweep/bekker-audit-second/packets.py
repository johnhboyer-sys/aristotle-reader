"""Packets for the blind readers: Greek and English, no places.   python3 -I packets.py KEY AUDIT/KEY READ SIZE
READ/KEY is a folder apart from the repository. A packet is a run of whole chapters of about SIZE numbers; its English is counted from its own first word."""
import json, os, shutil, sys
def english(b, lo, hi, marks={}, start=None, end=None, opens=True):
    """the book's words lo..hi-1 as printed, ‹n› before every fifth, n counted from lo; `marks` {word: letter}"""
    names = list(b['base']); out = ''
    for c in names:
        s0, n = b['base'][c], len(b['wst'][c]); raw = b['raw'][c]
        for i in range(max(lo, s0), min(hi, s0 + n)):
            j = i - s0
            if j == 0 and opens: out += f'\n\n=== chapter {c} ===\n\n'
            if i == start: out += ' >>> '
            if i == end: out += ' <<< '
            if i > lo and j: out += raw[b['wen'][c][j - 1]:b['wst'][c][j]]
            elif j == 0: out += raw[:b['wst'][c][0]]
            if i in marks: out += f'[{marks[i]}] '
            if (i - lo) % 5 == 0: out += f'‹{i - lo}›'
            out += raw[b['wst'][c][j]:b['wen'][c][j]]
            if j == n - 1: out += raw[b['wen'][c][j]:]
    return out
if __name__ == '__main__':
    K, O, R, N = sys.argv[1], sys.argv[2], f'{sys.argv[3]}/{sys.argv[1]}', int(sys.argv[4]); H = os.path.dirname(os.path.abspath(__file__)); BK = json.load(open(f'{O}/book.json')); T = json.load(open(f'{O}/ticks.json')); PAD = 70
    for d in ('packets', 'answers'): os.makedirs(f'{R}/{d}', exist_ok=True)
    for f in ('BRIEF.md', 'THIRD.md', 'R7-COUNT.md', 'check.py'): shutil.copy(f'{H}/{f}', R)
    words, done, where = {}, [], {}
    for bn, b in BK.items():
        names = list(b['base']); t_ = [t for t in T if str(t['book']) == bn]; size = {c: sum(t['chapter'] == f'{bn}.{c}' for t in t_) for c in names}; tot = sum(size.values()); parts = max(1, round(tot / N)); groups, run = [[]], 0
        for c in names:
            if groups[-1] and run + size[c] / 2 > tot * len(groups) / parts and len(groups) < parts: groups.append([])
            groups[-1].append(c); run += size[c]
        star = {t['bekker'] for t in t_}; L = b['greek']; end_ = {c: b['base'][c] + len(b['wst'][c]) for c in names}
        for g, cs in enumerate(groups, 1):
            p = f'{bn}p{g}'; mine = [i for i, l in enumerate(L) if l[3] in cs]; a, z = mine[0], mine[-1]; lo0, hi0 = b['base'][cs[0]], end_[cs[-1]]; lo, hi = max(0, lo0 - PAD), min(len(b['words']), hi0 + PAD)
            op = {}
            for c, (l, i) in b['opens'].items(): op.setdefault(l, []).append((c, i))
            out = ['# Greek\n']; todo = []
            for i in range(max(0, a - 2), min(len(L), z + 3)):
                l, x, (s, n), c = L[i]
                for c_, k in op.get(l, []): out.append(f'=== chapter {c_} ===' + (f' (opens at word {k} of the next line, counted from 0)' if k else ''))
                if l in star and a <= i <= z: todo.append(l); out.append(f'* {l}  {x}  [s {s}/{n}]')
                else: out.append(f'  {l}  {x}')
            open(f'{R}/packets/{p}.md', 'w').write('\n'.join(out) + '\n\n# English\n' + english(b, lo, hi, start=lo0 if lo < lo0 else None, end=hi0 if hi > hi0 else None) + '\n')
            json.dump(todo, open(f'{R}/packets/{p}.json', 'w')); words[p] = b['words'][lo:hi]; where[p] = [bn, lo]; done += [(bn, n) for n in todo]; print(K, p, cs[0], '-', cs[-1], len(todo), os.path.getsize(f'{R}/packets/{p}.md'))
    assert done == [(str(t['book']), t['bekker']) for t in T], 'the packets do not hold every number once, in order'
    json.dump(words, open(f'{R}/words.json', 'w')); json.dump(where, open(f'{O}/where.json', 'w'))
