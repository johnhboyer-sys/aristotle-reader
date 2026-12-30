import json,glob,collections,sys
sys.path.insert(0,'/home/user/aristotle-reader/pipeline')
from aristotle_pipeline.word_card import dress,fault,DEFINITIONS
tok=json.load(open('tok.json'));lem=json.load(open('lemmata.json'))
def key(p): return p.get('page') or (p['lsj'] or [p['lemma']])[0]
A=json.load(open('allan.json')); b,a=collections.Counter(),collections.Counter()
for k,es in A.items():
    if es and tok.get(k): b[key(es[0])]+=tok[k]; a[key(dress(k,es)[0])]+=tok[k]
pages={k for k in lem}
gone=[k for k in pages if b[k] and not a[k]]; new=[k for k in a if not b[k]]
print('lexicon pages now',len({v['slug'] for v in lem.values()}),'would lose every use:',len(gone),'words newly counted:',len(new)); print([(lem[k]['head'],b[k]) for k in sorted(gone,key=lambda k:-b[k])[:14]])
ch=sorted(set(a)|set(b),key=lambda k:-abs(a[k]-b[k]))[:24]; print([(k,b[k],a[k]) for k in ch])
for r in ('../an','plato','homer','plays'):
    d='other/'+r if r!='../an' else 'an'; T=collections.Counter(); U=collections.Counter(); seen=set(); mv=0; ex=[]
    for f in glob.glob(d+'/*.json'):
        for k,es in json.load(open(f)).items():
            for p in es:
                if p['lemma'].startswith('*') or p['lemma'] in seen: continue
                seen.add(p['lemma']); w=fault(p['lemma'],p['gloss'])
                if w: T[w]+=1; U[w if p['lemma'] not in DEFINITIONS else 'covered by this table']+=1
            if es and dress(k,es,{},None)[0]['lemma']!=es[0]['lemma']: mv+=1
    print(r,'words',len(seen),'faults',dict(T),'| after',dict(U),'| forms this order would change',mv)
