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
# the starts that rest on the ruling about prefatory remarks: `review` marks those that were in doubt only for it
import division as V
rv, more = [], []
for b, l in P.LECT:
    for s in (P.placement(b, l) or {'starts': []})['starts']:
        if not s['ids']: continue
        i = s['ids'][0]; p = V.D[i]['parent']; q = V.at.get(p)
        if not q or V.place(p) >= V.place(i):
            if s.get('review'): sys.exit(f'{i}: marked for review, but it begins with its parent')
            continue
        row = f"- **{s['line']}** ({R[b - 1]}.{l}, {V.D[i]['en']}): {s['gr']} / “{s['ross_at']}”. Under (b): **{q['line']}**, {q['gr']} / “{q['ross_at']}”."
        if s.get('review'): rv.append(row + (' _Moved here on 23 December 2026; the reader had it at the place under (b)._' if 'What is left to judge' in s['why'] else ''))
        elif V.kids[p][0] == i and not s.get('pointer'): more.append(row + (' _Has another doubt too._' if s['conf'] != 'high' else ''))
if not rv: sys.exit('no start is marked for review')
NOTE = f"""## John to double-check when he has time: prefatory remarks that Aquinas takes into his first member ({len(rv)})

He ruled that a distinct prefatory remark of Aristotle's goes under the heading for the whole part, and that the first member begins after it. On 23 December 2026 he said “Yes” to applying this even where Aquinas takes the remark into his first member, and asked for a note to look at it again.

The example is 1071b3–5: “Since there were three kinds of substance … we must assert that it is necessary that there should be an eternal unmovable substance. For substances are the first of existing things …” Aquinas takes the opening sentence under «Dicit ergo primo». **(a)**, as the files stand: it goes under the heading for the whole part, and the first member begins at “For substances are the first”. **(b)**: the first member begins with it, at “Since there were three kinds”.

Each line gives the place now, and then the place under (b), which is where the whole part begins. For (b), give the start that place and join it to its parent's row; `review` marks these {len(rv)} in the placement files.

""" + '\n'.join(rv) + f"""

### Others that rest on the same ruling ({len(more)})

These were not in doubt for this reason alone, and in some of them Aquinas may himself begin after the remark. They would need a look if the answer were (b).

""" + '\n'.join(more) + '\n\n'
if not N['lect']: sys.exit('no placements')
sec = lambda t, x: f'## {t} ({len(x)})\n\n' + '\n'.join(x) + '\n'
open(P.PLACE + '/DOUBTS.md', 'w', encoding='utf-8').write(f"# Doubtful places, {N['lect']} lectures\n\nWritten by `tools/doubts.py` from the placement files; do not edit by hand. The bar shows where the line's English begins.\n\nEvery line, start, paragraph, and reference listed here was read a second time by one reader on 23 December 2026. The Ross lines, the starts, and the references stand as they were; one digression, nn. 1203–1222, was given a single range of lines. Two rules settled the starts that could go two ways: where Aquinas gives one pointer when he announces a part and another when he comes to it, the second is followed (997a25, 1005a31, 1011b15, 1060b28, 1061a10), and a distinct prefatory remark goes under the heading for the whole part, as the owner has ruled. He confirmed on 23 December 2026 that this holds even where Aquinas himself takes the remark into the first member (“Dicit ergo primo …”), with 1071b3–5 as the case put to him. Those starts are in the list just below.\n\n" + NOTE + '\n'.join([
 sec('Ross’s lines marked low', low), sec('Starts not marked high', st), sec('Passages Aquinas opens that have no part in the draft division', op), sec('Paragraphs not marked high', pa),
 sec('Paragraphs out of order, and lines with no paragraph', bk), '## Notes: slips, readings, and the draft division\n\n' + '\n\n'.join(no) + '\n', sec('References not marked high, or not found', rf), sec('Ross’s lines marked medium', mid)]))
print(N); print({f'{a} {b}': n for (a, b), n in sorted(C.items())}); print({'open': len(op), 'notes': sum(x.count('\n- ') for x in no), 'back or uncovered': len(bk)})
