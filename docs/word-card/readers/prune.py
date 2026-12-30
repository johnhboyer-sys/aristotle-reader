# Drop a hidden-defs line when the name is under 3% of the word's uses: prune.py <reader>
import json,sys,re,collections,os,shutil
S='/tmp/claude-0/s/179854040096/scratchpad/'; sys.path.insert(0,S+'tools'); from bare import load
r=sys.argv[1]; tok,X,T=load(r); O=S+f'other/out/{r}/'; use=collections.Counter()
for k,n in tok.items():
    if X.get(k): use[X[k][0][0]['lemma']]+=n
name=collections.Counter()
for f in ('hidden.txt','mixed.txt'):
    for l in open(O+f):
        m=re.match(r'(\S+)\t×(\d+)',l)
        if m and not (f=='mixed.txt' and False): cur=m[1]
        q=re.match(r' (\S+) ×(\d+)',l)
        if q: name[cur]+= int(q[2]) if f=='hidden.txt' else 0
# in mixed.txt count capitalised uses from the text index
from ctx import index; ix=index(r); cap=collections.Counter()
for k,h in ix.items():
    if X.get(k): cap[X[k][0][0]['lemma']]+=sum(t[:1].isupper() and not re.search(r'(^|[.;·\u037e])\s*$',x[:x.find(t)]) for _,x,t in h)
src=O+'hidden-defs.all.txt'
if not os.path.exists(src): shutil.copy(O+'hidden-defs.txt',src)
keep=[];drop=[]
for l in open(src):
    k,g=l.rstrip('\n').split('\t'); n=max(name[k],cap[k])
    (drop if use[k]>=60 and n/use[k]<.03 else keep).append((k,g,use[k],n))
open(O+'hidden-defs.txt','w').write(''.join(f'{k}\t{g}\n' for k,g,_,_ in keep))
print(r,'keep',len(keep),'drop',[(k,u,n,T.get(k,'-')[:40]) for k,g,u,n in drop]); print('  kept big',[(k,u,n) for k,g,u,n in keep if u>=60])
