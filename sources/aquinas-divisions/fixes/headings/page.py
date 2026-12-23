"""The page of new headings: python3 -I page.py -> ../../page/headings/{index.html, headings.json} (not tracked).

One entry for each new heading (answers/headings.json, the manner John chose): the part above it, the heading now, the new one (or both wordings, while John has not chosen), and the Latin. It saves to its own database:
no/<key> {no: true|false} for each heading John turns down, ok/<work> {keys, at} for the rest of a work, taken together.
"""
import importlib.util
import json
from pathlib import Path

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
CHOSEN = ''   # John's choice between a question (A) and an answer (B); while it is empty, the page shows both, and asks him to wait
spec = importlib.util.spec_from_file_location('pg', ROOT / 'page.py')
pg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pg)


def main():
    new = json.load(open(H / 'answers/headings.json', encoding='utf-8'))
    now = {(h['work'], h['id']): h['new'] for h in new}
    out = []
    for w, title in pg.WORKS:
        nodes = {n['id']: n for n in json.load(open(ROOT / f'{w}.json', encoding='utf-8'))}
        lect = {p['k']: p['lectio'] for p in json.load(open(ROOT / f'in/{w}.json', encoding='utf-8'))}
        rows = []
        for h in new:
            if h['work'] == w:
                up = nodes.get(nodes[h['id']]['parent'])
                rows.append([h['id'].replace(':', '_'), pg.lect_name(w, lect[h['first']]), now.get((w, up['id']), up['en']) if up else '',
                             h['old'], h['new'], h['key_la']] + ([h['ask'], h['tell']] if h.get('tell') and not CHOSEN else []))
        out.append([w, title, rows])
    dest = ROOT / 'page/headings'
    dest.mkdir(parents=True, exist_ok=True)
    (dest / 'headings.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    html = (H / 'page-template.html').read_text(encoding='utf-8')
    if CHOSEN:
        a, b = html.index('<p class="hold">'), html.index('</p>', html.index('<p class="hold">')) + 5
        html = html[:a] + html[b:]
    (dest / 'index.html').write_text(html, encoding='utf-8')
    keys = [w + r[0] for w, _, rs in out for r in rs]
    assert len(keys) == len(set(keys)) == len(new)
    print({w: len(r) for w, _, r in out}, (dest / 'headings.json').stat().st_size)


if __name__ == '__main__':
    main()
