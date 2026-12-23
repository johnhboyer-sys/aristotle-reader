"""The numbers near a chapter's edge where our Greek and the English divide the chapters at different points: python3 -I chapters.py OUT READ
Both chapters' text is joined, so the place may fall on either side. Words of the first chapter keep their numbers; the second chapter's count on from its last."""
import json, sys
O, D = sys.argv[1:3]; C = json.load(open(f'{O}/chapters.json')); out, want, ch, words = [], [], {}, {}
for p, k, ns in (('Sens.1.1', 'Sens.1.2', ['437a19']), ('Juv.1.3', 'Juv.1.4', ['469a25', '469a27']), ('PA.2.5', 'PA.2.6', ['651b20']), ('PA.3.2', 'PA.3.3', ['664a12']), ('PA.3.4', 'PA.3.5', ['667b10']), ('PA.3.9', 'PA.3.10', ['672b10']), ('PA.3.10', 'PA.3.11', ['673a32', '673b1'])):
    a, c = C[p], C[k]; key = p + '+' + k; n = len(a['words']); words[key] = a['words'] + c['words']; G = [g[:2] + [g[3]] for g in a['greek'][-7:] if g[0] != c['greek'][0][0]] + [g[:2] + [(dict((x[0], x[3]) for x in a['greek'])).get(g[0], g[3])] for g in c['greek'][:9]]
    out.append(f'# {p} and {k}\n'); 
    for l, t, s in G: out.append(('* ' if l in ns else '  ') + f'{l}  {t}' + (f'  [s {s[0]}/{s[1]}]' if l in ns else '') + ('  COLUMN START' if l[3:] == 'b1' else ''))
    def text(x, lo, hi, base):
        e, q = '', x['wstart'][lo]
        for i in range(lo, hi): e += x['raw'][q:x['wstart'][i]] + (f'‹{i + base}›' if (i + base) % 5 == 0 else ''); q = x['wstart'][i]
        return e + x['raw'][q:(x['wstart'][hi] if hi < len(x['wstart']) else len(x['raw']))]
    out.append('\n' + text(a, n - 110, n, 0) + '\n\n[the English begins its next chapter here]\n\n' + text(c, 0, 110, n) + '\n'); want += ns; ch.update({x: key for x in ns})
open(f'{D}/packets/t-chap-1.md', 'w').write('\n'.join(out)); json.dump(dict(want=want, fields=['settled', 'better'], chapter=ch, words=words), open(f'{D}/packets/t-chap-1.json', 'w')); print(want)
