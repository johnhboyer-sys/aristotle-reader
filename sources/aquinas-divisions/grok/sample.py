"""A sample of each work's drafted parts for a second reader from another model family:
python3 -I grok/sample.py <per-work> <batches> -> grok/items-<b>.txt

Per work, a seeded random sample of parts (listed members excluded, a few always from the broad outline), each with
its heading, its parent's and siblings' headings, Aquinas's announcing words, and the paragraph they come from.
"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
WORKS = ['Int', 'APo', 'Phys', 'Cael', 'GC', 'Mete', 'Sens', 'Mem', 'Meta', 'EN', 'Pol']


def main(per, batches):
    rnd = random.Random(20261206)
    items = []
    for w in WORKS:
        nodes = json.load(open(HERE / f'{w}.json', encoding='utf-8'))
        paras = {p['k']: p['la'] for p in json.load(open(HERE / f'in/{w}.json', encoding='utf-8'))}
        by = {n['id']: n for n in nodes}
        kids = {}
        for n in nodes:
            kids.setdefault(n['parent'], []).append(n)
        pool = [n for n in nodes if n['parent'] and not n.get('arg')]
        broad = [n for n in pool if n['broad']]
        pick = rnd.sample(broad, min(len(broad), per // 3))
        rest = [n for n in pool if n not in pick]
        pick += rnd.sample(rest, min(len(rest), per - len(pick)))
        for n in pick:
            par = by[n['parent']]
            sibs = [s['en'] for s in kids[n['parent']] if s is not n]
            p = paras[n['said']]
            at = p.find(n['la'][:30])
            ctx = p[max(0, at - 400): at + len(n['la']) + 400] if at >= 0 else p[:900]
            items.append(f"### {w}|{n['id']}\nheading: {n['en']}\nparent: {par['en']}\nsiblings: {' / '.join(sibs) or '(none)'}\n"
                         f"broad: {n['broad']}\nannouncing words ({n['said']}): {n['la']}\ncue: {n.get('ibi')}\n"
                         f"paragraph {n['said']} (excerpt): …{ctx}…\n")
    rnd.shuffle(items)
    size = -(-len(items) // batches)
    for b in range(batches):
        (HERE / f'grok/items-{b + 1}.txt').write_text('\n'.join(items[b * size:(b + 1) * size]), encoding='utf-8')
    print(len(items), 'items in', batches, 'batches of', size)


if __name__ == '__main__':
    main(int(sys.argv[1]), int(sys.argv[2]))
