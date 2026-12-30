import json,glob,sys,collections
S='/tmp/claude-0/s/179854040096/scratchpad/'
def load(r):
    if r=='aristotle':
        tok=json.load(open(S+'tok.json')); D=S+'dist'; T='/home/user/aristotle-reader/pipeline/aristotle_pipeline/word_definitions.json'
    else:
        d=json.load(open(S+f'other/out/{r}/data.json')); tok=d['tok']; D=S+f'other/dist/{r}'
        T=glob.glob(f"/home/user/{dict(plato='plato-reader',homer='homer-reader',plays='greek-plays')[r]}/pipeline/*/word_definitions.json")[0]
    X={}
    for f in glob.glob(D+'/*/analyses.json'):
            [X.setdefault(k,[]).append(v) for k,v in json.load(open(f)).items()]
    return tok,X,json.load(open(T))
if __name__=='__main__':
    for r in sys.argv[1:]:
        tok,X,T=load(r); c=collections.Counter(); g={}; fm=collections.defaultdict(collections.Counter)
        for k,n in tok.items():
            if X.get(k):
                e=X[k][0][0]
                if e['lemma'] not in T: c[e['lemma']]+=n; g.setdefault(e['lemma'],collections.Counter())[e['gloss']]+=n; fm[e['lemma']][k]+=n
        g={l:x.most_common(1)[0][0] for l,x in g.items()}
        cap={l:n for l,n in c.items() if l.startswith('*')}
        print('##',r,'uncovered lemmas',len(c),'uses',sum(c.values()),'| capital',len(cap),sum(cap.values()),'| cap blank',sum(1 for l in cap if not g[l].strip()))
        json.dump([[l,n,g[l],fm[l].most_common(4)] for l,n in c.most_common()],open(S+f'bare-{r}.json','w'),ensure_ascii=False)
        print('; '.join(f'{l} {n} {g[l]}' for l,n in sorted(cap.items(),key=lambda x:-x[1])[:25]))
        low=[(l,n) for l,n in c.most_common() if l not in cap][:25]; print('LOW','; '.join(f'{l} {n} {g[l]}' for l,n in low))
