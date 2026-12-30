import json,re,collections,glob
lem=json.load(open('lemmata.json')); rows=json.load(open('rows.json'))
forms=collections.Counter(); blank=collections.Counter(); ex={}
for f in glob.glob('an/*.json'):
    for k,es in json.load(open(f)).items():
        if not es: continue
        forms[(es[0]['lemma'],es[0]['gloss'])]+=1
        if not any(a['gloss'].strip() for a in es) and es[0]['lemma'][0]!='*':
            q=(es[0]['lemma'],tuple(es[0]['lsj']),es[0].get('page','')); blank[q]+=1; ex.setdefault(q,k)
def cnt(q): return max([lem.get(x,{}).get('count',0) for x in list(q[1])+[q[2]]] or [0])
b=sorted(blank,key=lambda q:(-cnt(q),-blank[q]))
print('BLANK lemmas',len(b),'with lsj',sum(bool(q[1]) for q in b)); print(' | '.join(f"{q[0]}[{','.join(q[1])}]{cnt(q)}/{blank[q]} {ex[q]}" for q in b[:170]))
G=collections.defaultdict(collections.Counter)
for r in rows: G[(r[1],tuple(r[2]))][r[3]]=r[0]
gk=re.compile(r"[\u0370-\u03ff\u1f00-\u1fff]")
top=sorted(rows,reverse=True)[:520]
print('\nTOP'); print(' | '.join(f"{r[1]} {r[3]}" for r in top))
