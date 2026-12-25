import json,sys,glob,os,unicodedata,collections,random
S,M=sys.argv[1:3]
def n(t): return ''.join(c for c in unicodedata.normalize('NFD',t.lower()) if c.isalpha())
C={}
for f in sorted(glob.glob(M+'/*.json')):
    k=os.path.basename(f)[:-5];d=json.load(open(f'{S}/cuts/{k}.json'));m=json.load(open(f));g=dict(d['greek'])
    C[k]=([(n(g[u['g'][0]]),u['lit']) for u in m['units'] if len(u['g'])==1 and u['lit']],[w.lower() for w in d['words']])
tot=collections.defaultdict(collections.Counter);per={}
for k,(U,W) in C.items():
    p=collections.Counter((g,W[w]) for g,l in U for w in l);per[k]=p
    for (g,w),c in p.items(): tot[g][w]+=c
def score(k,sh):
    U,W=C[k];h=t=0
    for g,l in U:
        oth={w:c-per[k][(g,w)] for w,c in tot[g].items()}
        s=sum(oth.values())
        if s<8: continue
        top={w for w,c in oth.items() if c>=max(2,.05*s)}
        for w in l:
            if 0<=w+sh<len(W): t+=1;h+=W[w+sh] in top
    return h/max(t,1),t
sh=[0,-3,-2,-1,1,2,3];lose=[];agg=collections.defaultdict(list);low=[]
for k in C:
    r={s:score(k,s)[0] for s in sh};low.append((round(r[0],2),k))
    for s in sh: agg[s].append(r[s])
    if max(r[s] for s in sh[1:])>=r[0]: lose.append(k)
print({s:round(sum(v)/len(v),3) for s,v in agg.items()},'chapters where a shift ties or beats zero:',lose,'lowest',sorted(low)[:4])
# golds: same cut as production's?
for i,b in((3,'test-i3/i3.json'),(4,'test-i4/i4.json'),(5,'test-i5/i5.json')):
    a=json.load(open(b));c=json.load(open(f'{S}/cuts/en-1-{i}.json'))
    print(b,a['words']==c['words'],[x[1] for x in a['greek']]==[x[1] for x in c['greek']],[x[0] for x in a['greek']]==[x[0][4:] for x in c['greek']],len(a['words']),len(a['greek']))
