import json,glob,os,re,collections
tok=collections.defaultdict(collections.Counter)
def walk(x,c):
    if isinstance(x,dict):
        if 't' in x and x.get('k'): c[x['k']]+=1
        for v in x.values(): walk(v,c)
    elif isinstance(x,list):
        for v in x: walk(v,c)
for f in glob.glob('bk/*/*.json'): walk([s['greek'] for s in json.load(open(f))['segments']],tok[f.split('/')[1]])
front=collections.Counter(); anyr=collections.Counter(); g=collections.defaultdict(collections.Counter); lsj={}; page={}; allblank=collections.Counter(); ex={}
n=0
for w,c in tok.items():
    A=json.load(open(f'an/{w}.json'))
    for k,m in c.items():
        es=A.get(k) or []; n+=m
        for i,a in enumerate(es):
            l=a['lemma']; g[l][a['gloss']]+=m; lsj.setdefault(l,a['lsj']); page[l]=a.get('page') or page.get(l)
            if i==0: front[l]+=m; ex.setdefault(l,k)
        for l in {a['lemma'] for a in es}: anyr[l]+=m
        if es and not any(a['gloss'].strip() for a in es): allblank[es[0]['lemma']]+=m
print('running words',n,'lemmas',len(anyr))
r=[l for l,_ in front.most_common() if not l.startswith('*')]; t=sum(front.values())
for k in (500,1000,1500): print(k,round(sum(front[l] for l in r[:k])/t*100,1))
json.dump({'front':front,'any':anyr,'gloss':{l:c.most_common() for l,c in g.items()},'lsj':lsj,'page':page,'blank':allblank,'ex':ex},open('rank.json','w'))
