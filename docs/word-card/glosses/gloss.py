import json,glob,re,collections
lem=json.load(open('lemmata.json')); G={}; forms=collections.defaultdict(set)
for f in glob.glob('an/*.json'):
    for k,es in json.load(open(f)).items():
        for a in es:
            G.setdefault((a['lemma'],tuple(a['lsj'])),collections.Counter())[a['gloss']]+=1
print('lemma+entry pairs',len(G))
stop=set('of for the a an to in on at by with from or and be is as it that this one into out up off not any all so but if than then upon'.split())
def bad(g):
    w=re.findall(r"[A-Za-z]+",g.lower()); return bool(w) and all(x in stop for x in w)
rows=[]
for (l,q),c in G.items():
    g=c.most_common(1)[0][0]; n=max([lem.get(x,{}).get('count',0) for x in q] or [0]); rows.append((n,l,q,g))
b=sorted([r for r in rows if bad(r[3])],reverse=True); e=sorted([r for r in rows if not r[3].strip()],reverse=True)
print('only little words:',len(b)); 
for r in b[:90]: print('  ',r[0],r[1],r[2],repr(r[3]))
print('empty:',len(e),'not names',sum(not r[1].startswith('*') for r in e)); print([ (r[0],r[1]) for r in e if not r[1].startswith('*')][:50])
json.dump(rows,open('rows.json','w'))
