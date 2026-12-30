import json,sys
a=json.load(open(sys.argv[1]));b=json.load(open(sys.argv[2]))
print(type(b),list(b)[:10]); toks=[]
def walk(x):
    if isinstance(x,dict):
        if 't' in x and 'k' in x: toks.append((x['t'],x['k']))
        for v in x.values(): walk(v)
    elif isinstance(x,list):
        for v in x: walk(v)
walk(b); print(len(toks),toks[:12])
seen=set(); R=[]
for i,(t,k) in enumerate(toks):
    if k in seen: continue
    seen.add(k); e=a.get(k,[])
    ids={(y or z['lemma']) for z in e for y in (z['lsj'] or [''])}
    R.append((i,t,k,len(e),len(ids),sum(bool(z.get('unlikely')) for z in e),any(z['lemma'].startswith('*') for z in e)))
print('none',[r[:2] for r in R if r[3]==0][:20], sum(r[3]==0 for r in R),'of',len(R))
print('rows',sorted(R,key=lambda r:-r[3])[:10]); print('lemmas',sorted(R,key=lambda r:-r[4])[:14])
print('names',[r[:2] for r in R if r[6]][:20]); print('unl',[r for r in R if r[5] and r[5]<r[3]][:25])
from collections import Counter
print('lemma count dist (running words)',Counter(len({(y or z['lemma']) for z in a.get(k,[]) for y in (z['lsj'] or [''])}) for t,k in toks))
print('rows dist',Counter(len(a.get(k,[])) for t,k in toks).most_common(12))
print(json.dumps(a.get(toks[2][1]),ensure_ascii=False)[:900])
