"""The numbers near a chapter's edge where our Greek and the English divide the chapters at different points: python3 -I chapters.py OUT READ
Both chapters' text is joined, so the place may fall on either side. Words of the first chapter keep their numbers; the second chapter's count on from its last."""
import json, sys
# found with edges.py and read by eye: the numbers whose English stands, or may stand, in the chapter before
EDGES = [('EE.2.7', 'EE.2.8', ['1223b37']), ('EE.2.8', 'EE.2.9', ['1225a34', '1225a35']), ('EE.2.9', 'EE.2.10', ['1225b17']), ('EE.3.1', 'EE.3.2', ['1230a34', '1230a35']), ('EE.4.4', 'EE.4.5', ['1239b3', '1239b5']), ('EE.4.5', 'EE.4.6', ['1240a5']), ('EE.4.6', 'EE.4.7', ['1240b38']), ('EE.4.7', 'EE.4.8', ['1241a34']), ('EE.4.8', 'EE.4.9', ['1241b10']), ('MM.2.3', 'MM.2.4', ['1200a35'])]
O, D = sys.argv[1:3]; C = json.load(open(f'{O}/chapters.json')); out, want, ch, words = [], [], {}, {}
for p, k, ns in EDGES:
    a, c = C[p], C[k]; key = p + '+' + k; n = len(a['words']); words[key] = a['words'] + c['words']; G = [g[:2] + [g[3]] for g in a['greek'][-7:] if g[0] != c['greek'][0][0]] + [g[:2] + [(dict((x[0], x[3]) for x in a['greek'])).get(g[0], g[3])] for g in c['greek'][:9]]
    out.append(f'# {p} and {k}\n'); 
    for l, t, s in G: out.append(('* ' if l in ns else '  ') + f'{l}  {t}' + (f'  [s {s[0]}/{s[1]}]' if l in ns else '') + ('  COLUMN START' if l[4:] in ('a1', 'b1') else ''))
    def text(x, lo, hi, base):
        e, q = '', x['wstart'][lo]
        for i in range(lo, hi): e += x['raw'][q:x['wstart'][i]] + (f'‹{i + base}›' if (i + base) % 5 == 0 else ''); q = x['wstart'][i]
        return e + x['raw'][q:(x['wstart'][hi] if hi < len(x['wstart']) else len(x['raw']))]
    out.append('\n' + text(a, n - 110, n, 0) + '\n\n[the English begins its next chapter here]\n\n' + text(c, 0, 110, n) + '\n'); want += ns; ch.update({x: key for x in ns})
open(f'{D}/packets/t-chap-1.md', 'w').write('\n'.join(out)); json.dump(dict(want=want, fields=['settled', 'better'], chapter=ch, words=words), open(f'{D}/packets/t-chap-1.json', 'w')); json.dump(want, open(f'{O}/edge.json', 'w')); print(want)
