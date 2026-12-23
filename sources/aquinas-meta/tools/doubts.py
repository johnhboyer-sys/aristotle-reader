"""Writes DOUBTS.md in the placement folder: every line, start, paragraph, and reference not marked high, with the words around it,
and the readers' notes. python3 -I doubts.py (AQM_SITE and AQM_DIV set)"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import place as P
R = 'I II III IV V VI VII VIII IX X XI XII'.split(); low, mid, st, pa, rf, no, bk, op = ([] for _ in range(8)); N = dict(lect=0, ross=0, starts=0, paras=0, marks=0, refs=0, found=0); C = {}
end = lambda s: (s or '').rstrip('. ') + '.'
for b, l in P.LECT:
    d = P.placement(b, l)
    if not d: continue
    h = f'{R[b - 1]}.{l}'; S = P.ROSS[b]; off = P.ross_offsets(b, l, d); N['lect'] += 1
    for k in ('ross', 'starts', 'paras', 'marks', 'refs'): N[k] += len(d.get(k, []))
    N['found'] += sum(bool(q.get('work')) for q in d['refs'])
    for k, at, ev, conf, why in d['ross']:
        C['ross', conf] = C.get(('ross', conf), 0) + 1; o = off[k]
        if conf != 'high': (low if conf == 'low' else mid).append(f"- **{k}** ({h}): {P.LINES[P.IDX[k]]['gr']} / …{S[max(0, o - 45):o]}**|**{S[o:o + 55]}… {end(why)}")
    for s in d['starts']:
        C['starts', s['conf']] = C.get(('starts', s['conf']), 0) + 1
        if s['conf'] != 'high': st.append(f"- **{s['line']}** ({h}, {', '.join(s['ids']) or 'no part in the draft'}; {s['conf']}): {s['gr']} / {s['ross_at']}. {end(s['why'])}")
        if not s['ids']: op.append(f"- **{s['line']}** ({h}, n. {s['pointer'][0]}, «{s['pointer'][1]}»): {s['gr']}. {end(s['why'])}")
    for p in d['paras']:
        C['paras', p['conf']] = C.get(('paras', p['conf']), 0) + 1; w = f"{p['from']}–{p['to']}" if p.get('from') else 'no lines'
        if p['conf'] != 'high': pa.append(f"- n. {p['n']} ({h}; {p['conf']}): {w}. {end(p['why'])}")
        if p.get('back'): bk.append(f"- n. {p['n']} ({h}): {w}. {end(p['why'])}")
    for u in d.get('uncovered', []): bk.append(f'- {u[0]}–{u[1]} ({h}): no paragraph. {end(u[2])}')
    for q in d['refs']:
        if q.get('work') and q.get('conf') != 'high': rf.append(f"- n. {q['n']} ({h}): «{q['la']}», {q['work']} {q.get('cited') or q['aristotle'][0][0]}, {q.get('conf')}. {end(q.get('why'))}")
        if not q.get('work'): rf.append(f"- n. {q['n']} ({h}): «{q['la']}», not found. {end(q['why'])}")
    if d['doubts']: no.append(f'### Book {R[b - 1]}, lect. {l}\n\n' + '\n'.join('- ' + x for x in d['doubts']))
if not N['lect']: sys.exit('no placements')
sec = lambda t, x: f'## {t} ({len(x)})\n\n' + '\n'.join(x) + '\n'
open(P.PLACE + '/DOUBTS.md', 'w', encoding='utf-8').write(f"# Doubtful places, {N['lect']} lectures\n\nWritten by `tools/doubts.py` from the placement files; do not edit by hand. The bar shows where the line's English begins.\n\nEvery line, start, paragraph, and reference listed here was read a second time by one reader on 23 December 2026. The Ross lines, the starts, and the references stand as they were; one digression, nn. 1203–1222, was given a single range of lines. Two rules settled the starts that could go two ways: where Aquinas gives one pointer when he announces a part and another when he comes to it, the second is followed (997a25, 1005a31, 1011b15, 1060b28, 1061a10), and a distinct prefatory remark goes under the heading for the whole part, as the owner has ruled. He confirmed on 23 December 2026 that this holds even where Aquinas himself takes the remark into the first member (“Dicit ergo primo …”), with 1071b3–5 as the case put to him. So 47 starts whose only doubt was that question are no longer listed. Four that a reader had kept with their parent for that reason were moved to the words after the remark (1029a10, 1030b28, 1036b23, and 1049b19); they are listed, since whether the remark is distinct enough is a judgement.\n\n" + '\n'.join([
 sec('Ross’s lines marked low', low), sec('Starts not marked high', st), sec('Passages Aquinas opens that have no part in the draft division', op), sec('Paragraphs not marked high', pa),
 sec('Paragraphs out of order, and lines with no paragraph', bk), '## Notes: slips, readings, and the draft division\n\n' + '\n\n'.join(no) + '\n', sec('References not marked high, or not found', rf), sec('Ross’s lines marked medium', mid)]))
print(N); print({f'{a} {b}': n for (a, b), n in sorted(C.items())}); print({'open': len(op), 'notes': sum(x.count('\n- ') for x in no), 'back or uncovered': len(bk)})
