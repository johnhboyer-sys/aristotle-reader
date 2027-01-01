# ordw.py <reader> "form>lemma@work,work" ... : for the whole reader when those are all its works, else for each work
import json,sys,glob; S='/tmp/claude-0/s/179854040096/scratchpad/'; sys.path.insert(0,S+'tools'); from ctx import index
r=sys.argv[1]; ix=index(r); D=json.load(open(S+f'other/out/{r}/data.json')); q=S+f'other/out/{r}/order-fixes.json'; f=json.load(open(q))
for a in sys.argv[2:]:
    k,x=a.split('>'); l,w=x.rsplit('@',1); w=set(w.split(',')); has={c.split()[0] for c,_,_ in ix.get(k,[])}; ok=all(l in [e['lemma'] for e in json.load(open(S+f'other/{r}/{y}.json')).get(k,[])] for y in w)
    print(k,l,'ok' if ok else 'IMPOSSIBLE','all' if has<=w else f'only {w} of {has}', 'def:',(D['gloss'].get(l) or [['?']])[0][0])
    if ok:
        if has<=w: f[k]=l
        else: f.update({f'{y} {k}':l for y in w})
json.dump(f,open(q,'w'),ensure_ascii=False)
