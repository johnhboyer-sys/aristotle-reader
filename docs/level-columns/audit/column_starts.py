"""Column-start tick test over build/dist (read-only; stdlib only).

For every English piece whose first tick is Bekker line 1 of a column:
  rate r      = median chars-per-Greek-line over consecutive REAL ticks (dn >= 4) in the piece
  late_lines  = (n_a - 1) - (o_a - o_1)/r      n_a/o_a = first real tick after line 1
A positive late_lines means the piece holds fewer English chars between line 1 and line n_a
than the rest of the column does, i.e. English belonging to lines 1..n_a sits in the PREVIOUS piece
(the column's English begins late).
Baseline = the same quantity for interior intervals (dn == 5, both ends real, n > 1) of the same pieces.
Also reports: tick 1 at offset 0 (display = piece start), piece begins at a sentence start.
usage: python3 column_starts.py [dist] > column_starts.json   (writes per-piece rows too)
"""
import json, glob, sys, statistics as st, collections, re
dist = sys.argv[1] if len(sys.argv) > 1 else '/Users/johnboyer/Developer/aristotle-reader/build/dist'
TERM = re.compile(r'[.?!;:’”"\')\]]\s*$')
stats = collections.defaultdict(lambda: collections.Counter())
rows = []
def piece_test(work, slot, seg_id, piece, prev_text):
    text = piece.get('text') or ''
    tk = sorted(piece.get('bekker') or [], key=lambda t: t['offset'])
    if not text or not tk or tk[0]['n'] != 1: return
    key = (work, slot); s = stats[key]
    s['pieces'] += 1
    t1 = tk[0]
    s['t1_offset0'] += (t1['offset'] <= 1)
    s['t1_real'] += bool(t1['real'])
    if prev_text is not None:
        s['with_prev'] += 1
        s['starts_after_terminal'] += bool(TERM.search(prev_text) or piece.get('para'))
    R = [t for t in tk if t['real'] and t['n'] > 1]
    pairs = [(b['offset'] - a['offset']) / (b['n'] - a['n']) for a, b in zip(R, R[1:]) if b['n'] - a['n'] >= 4 and b['offset'] > a['offset']]
    if len(pairs) < 2: s['untestable'] += 1; return
    r = st.median(pairs)
    a = R[0]
    late = (a['n'] - 1) - (a['offset'] - t1['offset']) / r
    s['tested'] += 1
    for th in (2, 3): s[f'late>={th}'] += (late >= th); s[f'early<=-{th}'] += (late <= -th); s[f'abs>={th}'] += (abs(late) >= th)
    # baseline: interior intervals
    for x, y in zip(R, R[1:]):
        if y['n'] - x['n'] == 5:
            d = 5 - (y['offset'] - x['offset']) / r
            s['base_n'] += 1
            for th in (2, 3): s[f'base_short>={th}'] += (d >= th); s[f'base_long>={th}'] += (d <= -th)
    rows.append(dict(work=work, slot=slot, seg=seg_id, first_real_n=a['n'], first_real_off=a['offset'],
                     rate=round(r, 1), late_lines=round(late, 2), t1_real=bool(t1['real'])))
for f in sorted(glob.glob(dist + '/*/book-*.json')):
    work = f.split('/')[-2]; d = json.load(open(f))
    prev = {}
    for s in d['segments']:
        cands = [('english', s.get('english'))] + [('ross', p) for p in (s.get('ross') or [])] \
              + [('third', p) for p in (s.get('third') or [])] \
              + [(f'ov:{k}', p) for k, v in (s.get('overlays') or {}).items() for p in v]
        for slot, p in cands:
            if not p: continue
            piece_test(work, slot, s['id'], p, prev.get(slot))
            if slot == 'english' or True:
                prev[slot] = (p.get('text') or '') if p.get('text') else prev.get(slot)
out = {f'{w}|{sl}': dict(c) for (w, sl), c in stats.items()}
json.dump(dict(summary=out, rows=rows), open('column_starts.json', 'w'), indent=1)
for k, c in sorted(out.items()):
    print(k, {x: c.get(x, 0) for x in ('pieces', 'tested', 'late>=2', 'late>=3', 'base_n', 'base_short>=2', 'base_short>=3', 'base_long>=2', 't1_offset0', 'with_prev', 'starts_after_terminal')})
