"""SUPERSEDED: the live page now uses the other Bekker review pages' template (clickable Greek). Do not republish from here.
John's page, first version: python3 -I page.py OUT HERE OUTFILE. Only the numbers where the rule's word and the readers' word differ, and the one question about the rules."""
import json, sys
O, H, F = sys.argv[1:4]; R = {r['n']: r for r in json.load(open(f'{H}/result.json'))}; C = json.load(open(f'{O}/chapters.json'))
ASK = '427b1 435a1 432b1 421a1 422a1 407b1 408a20 417b10 433b20 418b30'.split(); assert set(ASK) == {n for n, r in R.items() if r['better'] and r['better']['i'] != r['i']}
def card(n, a, b, back=34, on=30, name=5):
    c = C[R[n]['chapter']]; W = c['words']; L = [x[0] for x in c['greek']]; j = L.index(n); lo, hi = max(0, min(a, b) - back), min(len(W), max(a, b) + on); t = []
    for i in range(lo, hi): t.append([c['raw'][c['wend'][i - 1] if i > lo else c['wstart'][i]:c['wstart'][i]], c['raw'][c['wstart'][i]:c['wend'][i]]])
    tail = c['raw'][c['wend'][hi - 1]:c['wend'][hi - 1] + 1].strip(); w = lambda i: ' '.join(W[i:i + name])
    return dict(n=n, ch=R[n]['chapter'], lo=lo, more=lo > 0, tail=tail, greek=[[L[q], c['greek'][q][1], q == j] for q in range(max(0, j - 2), min(len(L), j + 3))], text=t, a=[a, w(a)], b=[b, w(b)])
cards = [card(n, R[n]['i'], R[n]['better']['i']) for n in ASK]
D = json.dumps(cards, ensure_ascii=False).replace('<', '\\u003c')
open(F, 'w', encoding='utf-8').write(open(f'{H}/page.html', encoding='utf-8').read().replace('/*DATA*/[]', D)); print(len(cards), [(c['n'], c['a'][1], c['b'][1]) for c in cards])
