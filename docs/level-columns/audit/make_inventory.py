"""Builds inventory.md (Part 1 table) from dist_ticks.json + dist level/ src + the hand classification below."""
import json, glob, collections
T = json.load(open('dist_ticks.json'))
DIST = '/Users/johnboyer/Developer/aristotle-reader/build/dist'
LV = collections.defaultdict(dict)
for f in glob.glob(DIST + '/*/level/book-*.json'):
    w = f.split('/')[-3]; t = json.load(open(f)).get('t', {})
    for k, v in t.items(): LV[w][k.replace('overlay:', 'ov:').replace('secondary', 'ross')] = v.get('src')
BULK = 'gloss-aligned, Haiku gloss + Opus verify, line-bulk rule (2026-10-25 batch)'
PRE = 'gloss-aligned, Sonnet gloss + Opus verify, pre-line-bulk (Jun-Jul 2026)'
INT = 'interpolated (every tick an estimate)'
R = {}
def add(w, slot, name, method, ev, gloss): R[(w, slot)] = (name, method, ev, gloss)
for w, n, ev in [('Cael', 'Stocks', '3788576954 2026-10-25; sources/cael-stocks/anchors.yaml'),
 ('Top', 'Pickard-Cambridge', '4b3570f267 2026-10-25'), ('PA', 'Ogle', '4b3570f267'), ('GA', 'Platt', '4b3570f267'),
 ('EE', 'Solomon', '4b3570f267 (EE.yaml + EE-public.yaml)'), ('IA', 'Farquharson', '4b3570f267'), ('MA', 'Farquharson', '4b3570f267'),
 ('Long', 'Ross', '4b3570f267'), ('Mirab', 'Dowdall', '4b3570f267'), ('DM', 'Forster', '4b3570f267'), ('Mech', 'Forster', '4b3570f267'),
 ('Oec', 'Forster', '4b3570f267'), ('Vent', 'Forster', '4b3570f267'), ('Aud', 'Loveday-Forster', '4b3570f267'),
 ('Col', 'Loveday-Forster', 'f39ac51368 2026-10-25'), ('MXG', 'Loveday-Forster', 'f39ac51368'), ('Phgn', 'Loveday-Forster', 'f39ac51368'),
 ('VV', 'Solomon', 'f39ac51368')]:
    add(w, 'english', n, BULK, ev, 'yes')
for w, n, ev in [('EN', 'Ross (secondary)', 'EN_ross_gloss_map.json, shipped 2026-06-17'),
 ('Pol', 'Jowett-Ross', 'd3222471b8 2026-06-17 (+ audit rounds); Pol-public.yaml'), ('Meta', 'Ross (public primary)', '0f54bd5bbd 2026-06-20; wired c36076617a 2026-10-25'),
 ('APr', 'Jenkinson', 'bb23f68d6a 2026-06-21'), ('APo', 'Mure', '225e6021a4 2026-06-21 (not in alignment-status.md)'),
 ('Phys', 'Hardie-Gaye', '75c56b8bba 2026-06-22'), ('HA', 'Thompson', 'b2ab490af4 2026-06-22; 5b Bk 7-9 later'),
 ('Juv', 'Ross', '222531ef3d 2026-06-22'), ('Sens', 'Beare', '222531ef3d'), ('Mem', 'Beare', '222531ef3d'), ('Somn', 'Beare', '222531ef3d'),
 ('Insomn', 'Beare', '222531ef3d; anchor_cuts later'), ('DivSomn', 'Beare', '222531ef3d'), ('GC', 'Joachim', 'e05157386c 2026-06-23'),
 ('SE', 'Pickard-Cambridge', '78eeef7516 2026-06-23'), ('Mete', 'Webster', '6281333cc8 2026-06-24 (two-tier correction)'),
 ('Poet', 'Fyfe', '90aa66b6e6 2026-06-24 + 63d41aa2 (8 human pins)'), ('DA', 'Smith', '53597705e2 2026-07-06 (+5b pass)')]:
    sl = 'ross' if w == 'EN' else 'english'
    add(w, sl, n, PRE, ev, 'yes')
add('Cat', 'english', 'Edghill', 'Opus phrase pinning 2026-06-18 onto line-1/5/10 grid (NOT the gloss aligner)', '7bf1ba82fe; anchors from Ackrill-stamp keying 5487314dcc 2026-06-16; no Cat gloss map in alignment-results/', 'NEVER')
add('Cat', 'ross', 'Taylor', 'Opus phrase pinning 2026-06-18, "Greek-grounded verified pass" (NOT the gloss aligner)', '6636c2b543; text re-edited 05a377fb58 2026-11-07', 'NEVER')
add('Int', 'english', 'Edghill', '68 Ackrill-stamp anchors + 42 Sonnet-4.6 gloss ticks (one pass, no verify named), trimmed to 51 anchors', '2521e1d2de, 37666dbf0f 2026-06-21; Int_edghill_gloss_map.json', 'partly (single pass)')
add('Int', 'ross', 'Taylor', 'hand: John anchored every tick, 2026-11-07 (earlier gloss pass 62de82a49c 2026-06-21)', 'aa31688a69; Int_taylor_gloss_map.json', 'superseded by hand')
add('DA', 'ross', 'Wallace', 'UGARIT machine word aligner (Tier 1), not human-reviewed', 'f6b2342395 2026-08-11; manifests/DA.yaml', 'NEVER')
add('EN', 'english', 'Rackham (Loeb)', 'TEI milestones: column start + ~line 20 real, rest interpolated', 'manifests/EN.yaml; stage1_english', 'NEVER')
add('Rhet', 'english', 'Freese (Loeb)', 'TEI milestones, rest interpolated', 'manifests/Rhet.yaml', 'NEVER')
add('EN', 'third', 'Ostwald', "printed inline Bekker markers (stage1_ostwald)", 'ostwald-ethics.md; stage1_ostwald.py', 'NEVER')
for w, n, ev, m in [('Lin', 'Joachim', '94620676fe 2026-09-29', "Joachim's printed margin numbers read from the scan"),
 ('Plant', 'Forster', 'b7b2617013 2026-11-06', "Forster's printed margin numbers"), ('Prob', 'Forster', '5d2568f58e 2026-11-06', "Forster's printed margin numbers"),
 ('RhetAl', 'Forster', '7899555541 2026-11-06', "Forster's printed margin numbers"), ('Spir', 'Dobson', '2d20a37c61 2026-11-06', "Dobson's printed margin numbers"),
 ('MM', 'Stock', '9997831365 2026-11-06', "Stock's printed margins (manifest)"), ('AthPol', 'Kenyon', 'a8b8f27b3b 2026-11-07', 'one tick per TLG section (298), not per Bekker line')]:
    add(w, 'english', n, m, ev, 'NEVER')
for w, sl, n in [('Cat', 'ov:owen', 'Owen'), ('Int', 'ov:owen', 'Owen'), ('APo', 'ross', 'Bouchier'), ('APo', 'third', 'Owen'), ('APr', 'ross', 'Owen'),
 ('EN', 'ov:peters', 'Peters'), ('Poet', 'ross', 'Butcher'), ('Pol', 'ross', 'Ellis'), ('SE', 'ross', 'Owen'), ('Top', 'ross', 'Owen'), ('Rhet', 'ross', 'Roberts')]:
    add(w, sl, n, INT, 'manifest has no anchors: for this slot', 'NEVER')
add('Isa', 'english', 'Owen', 'no Bekker ticks (Busse page gutter, suppressed in reader)', 'manifests/Isa.yaml', 'n/a')
missing = [(w, s) for w in T for s in T[w] if (w, s) not in R]
assert not missing, missing
extra = [k for k in R if k[1] not in T.get(k[0], {})]
assert not extra, extra
rows = sorted(R, key=lambda k: (k[0], k[1]))
print('| Work | Translation | Real / interp ticks | How placed | Evidence | Gloss-aligned? | Word-level data in dist (src) |')
print('|---|---|---|---|---|---|---|')
for k in rows:
    n, m, ev, g = R[k]; c = T[k[0]][k[1]]
    print(f"| {k[0]} | {n} | {c['real']} / {c['interp']} | {m} | {ev} | {g} | {LV.get(k[0], {}).get(k[1], '-')} |")
print(f"\nrows: {len(rows)}")
