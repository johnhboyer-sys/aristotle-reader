"""The packets of `draw.py … rest` mixed for the readers: python3 -I pack.py OUT READ SIZE
Every number the audits placed by R7 goes in the first packets, with as many others so that no packet is all R7 (a reader is not told); seed 'rest-20261224'. In each packet the works and lines run in order."""
import json, random, sys
O, D, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); K = json.load(open(f'{O}/key-r.json')); ks = list(K); g = random.Random('rest-20261224')
a = [k for k in ks if K[k]['rule'] == 'R7']; b = [k for k in ks if K[k]['rule'] != 'R7']; g.shuffle(a); g.shuffle(b); first = a + b[:len(a)]; g.shuffle(first); mix = first + b[len(a):]; P = -(-len(mix) // N)
for p in range(P):
    q = sorted(mix[p * len(mix) // P:(p + 1) * len(mix) // P], key=ks.index); ch = {}; W = {}
    for k in q: w = k.split()[0]; ch[k] = f'{w} {K[k]["chapter"]}'; W[ch[k]] = json.load(open(f'{D}/packets/{w}-r.json'))['words'][K[k]['chapter']]
    open(f'{D}/packets/r-{p + 1}.md', 'w').write('\n'.join(K[k]['block'].replace(f'## {K[k]["n"]} ', f'## {k} ', 1) for k in q)); json.dump(dict(want=q, chapter=ch, words=W), open(f'{D}/packets/r-{p + 1}.json', 'w')); print(f'r-{p + 1}', len(q), 'R7', sum(K[k]['rule'] == 'R7' for k in q))
