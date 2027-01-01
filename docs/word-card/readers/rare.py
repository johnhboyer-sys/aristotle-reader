# Words of the table used at most N times, with every line they stand in: rare.py <reader> <N> <parts>
import json,sys,glob,collections; S='/tmp/claude-0/s/179854040096/scratchpad/'; sys.path.insert(0,S+'tools'); from ctx import index
r,N,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ix=index(r)
if r=='aristotle': T='/home/user/aristotle-reader/pipeline/aristotle_pipeline/word_definitions.json'; D=S+'dist2'
else: T=glob.glob('/home/user/'+dict(plato='plato-reader',homer='homer-reader',plays='greek-plays')[r]+'/pipeline/*/word_definitions.json')[0]; D=S+f'other/dist/{r}'
T=json.load(open(T)); use=collections.defaultdict(list)
for f in sorted(glob.glob(D+'/*/analyses.json')):
    w=f.split('/')[-2]
    for k,es in json.load(open(f)).items():
        if es and es[0]['lemma'] in T:
            for c,x,t in ix.get(k,[]):
                if c.split()[0]==w: use[es[0]['lemma']].append((c,x,t,es[0]['parse'],es[0]['gloss']))
rows=[]
for l,u in use.items():
    if len(u)>N: continue
    s=f"{l}\t×{len(u)}\t{T[l]}\n"
    for c,x,t,p,g in u: i=x.find(t); s+=f"  {c}: {x[max(0,i-85):i+len(t)+60]} [{t}: {p}]"+(f" (shown: {g})" if g!=T[l] else '')+"\n"
    rows.append(s)
import os; os.makedirs(S+f'other/out/{r}',exist_ok=True)
for i in range(n):
    p=rows[i::n]; open(S+f'other/out/{r}/rare-{i+1}.txt','w').write(''.join(p)); print(r,i+1,len(p),sum(map(len,p)))
