"""Writes DOUBTS.md in the placement folder: every line, start, and paragraph not marked high, with the words around it, and the readers' notes on the texts.
Usage: AQ_SITE=<folder with the site data> python3 -I aquinas_doubts.py"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aquinas_lecture as A
P = os.environ.get('AQ_PLACE') or os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/../../../../sources/aquinas-da/placement')
low, mid, st, mv, pa, no = [], [], [], [], [], []
bare = lambda s: re.sub(r'^[\W_]+', '', s)
for f in sorted(glob.glob(P + '/?-??.json')):
    d = A.load(f); b, l = d['book'], d['lecture']; h = f"{'I' * b}.{l}"; S = A.SMITH[b]; off = A.smith_offsets(b, l, d)
    for k, at, ev, conf, why in d['smith']:
        o = off[k]; row = f"- **{k}** ({h}): {A.LINES[A.IDX[k]]['gr']} / …{S[max(0, o - 45):o]}**|**{S[o:o + 55]}… {why}."
        if conf == 'low': low.append(row)
        elif conf == 'medium': mid.append(row)
    was = {i: (x['line'], x['gr']) for x in A.starts_default(b, l) for i in x['ids']}
    for s in d['starts']:
        if s['conf'] != 'high': st.append(f"- **{s['line']}** ({h}, {', '.join(s['ids'])}): {s['gr']} / {s['smith_at']}. {s['why']}.")
        for i in s['ids']:
            if i in was and (was[i][0] != s['line'] or not (bare(was[i][1]).startswith(bare(s['gr'])) or bare(s['gr']).startswith(bare(was[i][1])))): mv.append(f"- {h}, {i}: from {was[i][0]} «{was[i][1]}» to {s['line']} «{s['gr']}»")
    for p in d['paras']:
        if p['conf'] != 'high': pa.append(f"- n. {p['n']} ({h}): {p['from'] + '–' + p['to'] if p.get('from') else 'no lines given'}. {p.get('why', '')}")
    if d['doubts']: no.append(f"### Book {'I' * b}, lect. {l}\n\n" + '\n'.join('- ' + x for x in d['doubts']))
j = '\n'.join
open(P + '/DOUBTS.md', 'w', encoding='utf-8').write(f"""# Doubtful places, all 56 lectures

Written by `tools/aquinas_doubts.py` from the placement files; do not edit by hand. The bar shows where the line's English begins.

## Smith's lines marked low ({len(low)})

{j(low)}

## Starts marked medium ({len(st)})

{j(st)}

## Starts moved from the place the division gives ({len(mv)})

{j(mv)}

## Notes on the texts: slips in the Latin and in Foster and Humphries, readings, and gaps in the division

{(chr(10) * 2).join(no)}

## Smith's lines marked medium ({len(mid)})

{j(mid)}

## Paragraphs marked medium ({len(pa)})

{j(pa)}
""")
print(len(low), 'low;', len(st), 'starts;', len(mv), 'moved;', len(mid), 'medium;', len(pa), 'paragraphs;', sum(x.count('\n- ') for x in no), 'notes')
