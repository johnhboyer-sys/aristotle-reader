import json,re,collections,glob,sys
sys.path.insert(0,'/tmp/claude-0/s/179854040096/scratchpad')
from order_fix import KEEP,MOVE,PAIRS,ONLY
A=json.load(open('allan.json'));tok=json.load(open('tok.json'))
D={'attic','epic','doric','ionic','aeolic','homeric'}
def far(a):
    m=re.search(r'\(([^)]*)\)\s*$',a['parse']); d=set(m[1].split())&D if m else set()
    return bool(d) and 'attic' not in d
cur={e['surface'] for e in json.load(open('/home/user/aristotle-reader/pipeline/aristotle_pipeline/morphology_overrides.json'))}
sole=collections.Counter()
for k,n in tok.items():
    ls={a['lemma'] for a in A.get(k,[]) if a['lemma'] and not far(a)}
    if len(ls)==1: sole[ls.pop()]+=n
out={};why={}
for k,es in A.items():
    ls=list(dict.fromkeys(a['lemma'] for a in es))
    if len(ls)<2 or k in cur: continue
    f=ls[0]; near=[l for l in ls if any(a['lemma']==l and not far(a) for a in es)] or ls
    best=near[0]
    top=max(near,key=lambda l:sole[l])
    w='dialect' if best!=f else ''
    if top!=best and sole[top]>=5 and sole[best]*20<=sole[top]: best=top; w='rare'
    if (f,best) in KEEP: best=f
    best=MOVE.get((f,best),best) if MOVE.get((f,best),best) in ls else best
    for x,y in PAIRS:
        if y in ls and f==x and re.search(ONLY.get((x,y),''),k): best=y; w='hand'; break
    if best!=f: out[k]=best; why[k]=(w,f)
json.dump(out,open('order.json','w'),ensure_ascii=False); json.dump(sole,open('sole.json','w'))
n=sum(tok.get(k,0) for k in out); print('forms',len(out),'running words',n)
P=collections.Counter();ex={}
for k,l in out.items():
    q=(why[k][1],l,why[k][0]);P[q]+=tok.get(k,0)
    if tok.get(k,0)>tok.get(ex.get(q,''),0): ex[q]=k
print(' | '.join(f"{n} {ex.get(q,'')}: {q[0]}→{q[1]} {q[2][0]} {sole[q[0]]}/{sole[q[1]]}" for q,n in P.most_common(700)[230:700]))
