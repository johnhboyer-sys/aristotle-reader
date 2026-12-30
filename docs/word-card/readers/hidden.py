# Forms always capitalised inside a sentence whose first card is a common word with no "(name)": hidden.py <reader>
import sys,json,re,collections; S='/tmp/claude-0/s/179854040096/scratchpad/'; sys.path.insert(0,S+'tools'); from ctx import index; from bare import load
r=sys.argv[1]; tok,X,T=load(r); ix=index(r); L=collections.defaultdict(list)
for k,h in ix.items():
    if k not in X or not all(t[:1].isupper() for _,_,t in h): continue
    e=X[k][0][0]
    if e['lemma'].startswith('*') or '(name)' in e['gloss']: continue
    mid=[(a,x,t) for a,x,t in h if (i:=x.find(t))>0 and re.search(r"[\wͰ-Ͽἀ-῿,'’ʼ·]\s*$",x[:i])]
    if mid: L[e['lemma']].append((len(h),k,e['gloss'],[q['lemma'] for q in X[k][0][1:]],mid[0]))
rows=sorted(L.items(),key=lambda z:-sum(a[0] for a in z[1]))
print(r,'lemmas',len(rows),'uses',sum(a[0] for _,v in rows for a in v))
with open(S+f'other/out/{r}/hidden.txt','w') as f:
    for l,v in rows:
        f.write(f"{l}\t×{sum(a[0] for a in v)}\n now: {v[0][2]}\n"+''.join(f" {k} ×{n} {('other readings: '+', '.join(sorted(set(o)))) if o else ''} | {m[0]}: {m[1][max(0,m[1].find(m[2])-45):m[1].find(m[2])+45]} [{m[2]}]\n" for n,k,g,o,m in v[:4]))
