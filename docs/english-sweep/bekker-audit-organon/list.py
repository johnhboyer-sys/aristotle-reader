"""LIST.md: every number the readings left for John, both words. python3 -I list.py SCRATCH"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); S = sys.argv[1]; N = dict(APr='Prior Analytics, Jenkinson', APo='Posterior Analytics, Mure', Int='De interpretatione, Edghill', Cat='Categories, Edghill'); out = ['# The Organon: numbers for John (no page yet; waiting on his rule answers)', '', 'Place numbers are words of the chapter. **File** is what `anchors-proposed.yaml` holds. The readings listed are those before the last round; REPORT.md has the final tallies.', '']; tot = [0, 0]
for K, name in N.items():
    R = json.load(open(f'{H}/{K}/result.json')); C = json.load(open(f'{S}/out-{K}/chapters.json')); w = lambda r, i: '“' + ' '.join(C[r['chapter']]['words'][i:i + 6]) + f'” ({i})'
    U = [r for r in R if r['how'] == 'unsettled']; B = [r for r in R if r['reader_word'] and r['how'] != 'unsettled' and abs(r['reader_word']['i'] - r['rule_word']['i']) > 2]; tot[0] += len(U); tot[1] += len(B)
    out += [f'## {name}', '', f'### Not settled: {len(U)}', '', '| Number | Rule | File | The other place | Readings |', '|---|---|---|---|---|'] + [f"| {r['n']} | {r['rule']} | {w(r, r['i'])} | {w(r, r['other']['i'])} | {', '.join(map(str, r['readers']))} |" for r in U]
    out += ['', f'### The rule’s word and the readers’: {len(B)}', '', '| Number | Rule | The rule’s word | The readers’ word | File has |', '|---|---|---|---|---|'] + [f"| {r['n']} | {r['rule']} | {w(r, r['rule_word']['i'])} | {w(r, r['reader_word']['i'])} | {'readers’' if abs(r['i'] - r['reader_word']['i']) <= abs(r['i'] - r['rule_word']['i']) else 'rule’s'} |" for r in B] + ['']
open(f'{H}/LIST.md', 'w').write('\n'.join(out) + '\n'); print(tot)
