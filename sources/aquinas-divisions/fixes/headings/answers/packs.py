"""Packs that show a whole section: python3 -I packs.py draft|read|outside [share ...]. draft -> pack-<share>.txt, every short heading (../short/headings.json);
read (after out-<share>.json) -> read-<share>.txt, the parts with a mode or a fix, with nothing said of what the heading was or why;
outside (after merge.py) -> outside/items-<share>.txt, every part with its mode and both wordings, or its one heading, for a model of another family.

A section is a parent with all the parts under it, and its Latin runs to the end of the last of them, since the end decides what a heading may say.
"""
import json
import re
import sys
from pathlib import Path

H = Path(__file__).resolve().parent
ROOT = H.parents[2]
SHARES = {'meta-1': [('Meta', 'M1'), ('Meta', 'M2')], 'meta-2': [('Meta', 'M3'), ('Meta', 'M4')], 'phys-1': [('Phys', 'P1')], 'phys-2': [('Phys', 'P2')], 'cael': [('Cael', '')],
          'int-pol': [('Int', ''), ('Pol', '')], 'apo-gc': [('APo', ''), ('GC', '')], 'mete-parva': [('Mete', ''), ('Sens', ''), ('Mem', '')], 'en-1': [('EN', 'E1')],
          'en-2': [('EN', 'E2')], 'en-3': [('EN', 'E3')]}
HEADS = json.load(open(H.parent / 'short/headings.json', encoding='utf-8'))
share = lambda s: [h for w, p in SHARES[s] for h in HEADS if h['work'] == w and h['id'].startswith(p)]
judged = lambda e: e['mode'] != 'none' or bool(e.get('fix'))   # what the second reader sees
STEP = re.compile(r'(Direct |Indirect |First |Second |Two |An? )?(Proof|Refutation|Repl|Argument|Objection|Solution|Conclusion|Answer|Confirmation|Signs?\b|Example|Doubt)', re.I)


def reading(name):
    """The first reading of a share. A heading that names a step ("Proof that …", "Objection from …") keeps it, whatever the mode, so it has no ask or tell."""
    now = {(h['work'], h['id']): h['new'] for h in HEADS}
    return {(e['work'], e['id']): {'work': e['work'], 'id': e['id'], 'mode': 'none'} if STEP.match(now[e['work'], e['id']]) and not e.get('fix') else e
            for e in json.load(open(H / f'out-{name}.json', encoding='utf-8'))}


cut = lambda t, n: t if len(t) <= n else f'{t[:n // 2]} [… {len(t) - n} characters left out …] {t[-(n // 2):]}'


class Work:
    def __init__(self, w):
        self.ns = json.load(open(ROOT / f'{w}.json', encoding='utf-8'))
        self.ps = json.load(open(ROOT / f'in/{w}.json', encoding='utf-8'))
        self.by = {n['id']: n for n in self.ns}
        self.at = {n['id']: i for i, n in enumerate(self.ns)}
        self.pos = {p['k']: i for i, p in enumerate(self.ps)}

    def start(self, n):
        """Paragraph, and the place in it where the part begins (at its cue, if that is found)."""
        i = self.pos[n['first']]
        j = self.ps[i]['la'].lower().find(n['ibi'].lower()[:18]) if n.get('ibi') else 0
        return i, max(0, j - 40) if j > 0 else 0

    def latin(self, n):
        nxt = next((m for m in self.ns[self.at[n['id']] + 1:] if not m['id'].startswith(n['id'] + '.') and m.get('first')), None)
        (a, x), b = self.start(n), self.pos[nxt['first']] if nxt else len(self.ps)
        b = max(b, a + 1)
        t = f'[{self.ps[a]["k"]}] {self.ps[a]["la"][x:]}' + ''.join(f' [{p["k"]}] {p["la"]}' for p in self.ps[a + 1:b])
        return t, self.ps[b - 1]['k']


def main(kind, names):
    if sum(len(share(s)) for s in SHARES) != len(HEADS):
        sys.exit('the shares do not cover the headings once each')
    for name in names or SHARES:
        items = share(name)
        c = {(h['work'], h['id']): h['new'] for h in HEADS}
        if kind == 'read':
            first = reading(name)
            c |= {k: e.get('ask') or e.get('fix') or c[k] for k, e in first.items()}
            items = [h for h in items if judged(first[h['work'], h['id']])]
        if kind == 'outside':
            first = {(h['work'], h['id']): h for h in json.load(open(H / 'headings.json', encoding='utf-8'))}
            c = {k: h.get('ask') or h.get('fix') or h['last'] for k, h in first.items()}
        want, works, fams = {(h['work'], h['id']) for h in items}, {}, {}
        for h in items:
            w = works.setdefault(h['work'], Work(h['work']))
            fams.setdefault((h['work'], w.by[h['id']]['parent']), None)
        out, seen = [], 0
        for wn, pid in fams:
            w = works[wn]
            say = lambda n: c.get((wn, n['id']), n['en'])
            par, up = w.by[pid], []
            x = w.by.get(par['parent'])
            while x and len(up) < 2:
                up.append(say(x))
                x = w.by.get(x['parent'])
            L = [f'# SECTION {wn} {par.get("first", "")}: {say(par)}' + (f'   (under: {" < ".join(up)})' if up else '')]
            for n in w.ns:
                if n['parent'] == pid:
                    me = (wn, n['id']) in want
                    seen += me
                    L.append(f'{">>" if me else "  "} [{n.get("first", "")}] {say(n) if kind == "draft" or not me else ""}' + (f'      id {n["id"]}' if me else ''))
                    if me and kind != 'draft':
                        e = first[wn, n['id']]
                        if kind == 'outside' and e['mode'] == 'none':
                            L.append(f'      heading: {say(n)}')
                        else:
                            L += [f'      {x}: {e[x]}' for x in ('ask', 'tell', 'fix') if e.get(x)]
                        L.append(f'      mode given: {e["mode"]}')
                    L += [f'        - [{m.get("first", "")}] {say(m)}' for m in w.ns if m['parent'] == n['id']]
            t, last = w.latin(par)
            if len(t) <= 4500:
                L.append(f'Latin to {last}: {t}')
            else:
                L.append(f'Latin to {last}, part by part:')
                for n in w.ns:
                    if n['parent'] == pid and n.get('first'):
                        t, last = w.latin(n)
                        L.append(f'  ({say(n)}) to {last}: ' + cut(t, 3200 if (wn, n['id']) in want else 900))
            out.append('\n'.join(L))
        if seen != len(items):
            sys.exit(f'{name}: {seen} shown of {len(items)}')
        f = H / {'draft': f'pack-{name}.txt', 'read': f'read-{name}.txt', 'outside': f'outside/items-{name}.txt'}[kind]
        f.write_text('\n\n'.join(out) + '\n', encoding='utf-8')
        print(f.name, len(items), 'headings', len(fams), 'sections', f.stat().st_size)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
