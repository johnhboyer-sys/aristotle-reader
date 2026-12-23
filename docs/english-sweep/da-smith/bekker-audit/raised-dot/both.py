"""R1-R7 scored on John's taps twice: a full stop alone ending a Greek sentence (as the code runs), and every Greek stop.
Run after recut.py, in the folder README.md describes, with HOME set to its home/. Writes dots.json in audit/."""
import sys,re,json,os,collections,glob
D=os.path.dirname(os.getcwd())+'/dist-before/'   # before rules changes the folder
A=os.path.abspath('docs/level-columns/apply'); sys.path.insert(0,A); import rules
r3=rules.rules3; ns={'__file__':A+'/test7.py','__name__':'t7'}; exec(compile(open(A+'/test7.py').read(),'t','exec'),ns)
print('END as it is:',[hex(ord(c)) for c in r3.END.pattern if ord(c)>127 or c in ';:.'])
for w in 'Cat Int APr APo Top SE Poet EN'.split():
    C=collections.Counter(ch for p in glob.glob(D+w+'/book-*.json') for s in json.load(open(p))['segments'] for l in s['greek'] for ch in l['text'] if ch in '.:;\u00b7\u0387\u037e'); print(w,{f'U+{ord(k):04X}':v for k,v in C.most_common()})
rows={'132':ns['with_r7_page'](ns['old132']()),'80':ns['with_r7_page'](ns['spot80']())}
K=json.load(open(A+'/spotcheck/key.json'));T=json.load(open(A+'/spotcheck/taps.json'))
allc=[c for cs in rules.all_cases().values() for c in cs]
P0=r3.END; P1=re.compile("\\s*[.\u00b7\u0387;\u037e:]")
def run(p):
    r3.END=p; rules._FR.clear()
    return {n:[rules.place(c) for _,c,_ in rs] for n,rs in rows.items()},[rules.place(c) for c in allc]
(a,aa),(b,bb)=run(P0),run(P1); out=[]
near=lambda q,js:min(abs(q-j) for j in js)
for n,rs in rows.items():
    for nm,x in (('full stop only',a),('all stops',b)):
        d=[near(q,js) for (q,_),(_,_,js) in zip(x[n],rs)]; print(n,nm,'within 2:',sum(v<=2 for v in d),'of',len(d),'| over 5:',sum(v>5 for v in d),'| exact',sum(v==0 for v in d),'| sum off',sum(d))
    for (qa,ra),(qb,rb),(cid,c,js) in zip(a[n],b[n],rs):
        if qa==qb: continue
        W=c['win'].W; f=lambda q:' '.join(W[q:q+5]); own=None
        if n=='80': own='picked the shown tick' if T[cid].get('choice')=='A' else 'gave another word'
        out.append(dict(set=n,id=cid,work=c['label'],line=c['bekker'],now=[qa,ra,f(qa)],all=[qb,rb,f(qb)],john=[[j,f(j)] for j in js],off=[near(qa,js),near(qb,js)],how=own))
json.dump(out,open('dots.json','w'),ensure_ascii=False,indent=1); print(len(out),'cards differ')
for o in out: print(o['set'],o['work'],o['line'],'| now',*o['now'],'| all',*o['all'],'| John',o['john'],'| off',o['off'],o['how'] or '')
g=collections.Counter();t=collections.Counter()
for c,x,y in zip(allc,aa,bb):
    t[c['label']]+=1; m=abs(x[0]-y[0]); g[c['label'],'moved']+=m>0; g[c['label'],'over2']+=m>2; g[c['label'],'max']=max(g[c['label'],'max'],m)
print('all ticks:',{l:(t[l],g[l,'moved'],g[l,'over2'],g[l,'max']) for l in t},'total',len(allc),sum(v for (l,k),v in g.items() if k=='moved'),sum(v for (l,k),v in g.items() if k=='over2'))
