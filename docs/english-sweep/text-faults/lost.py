"""Text the print has and our copy lacks, however long the run (a lost line or page end).

python3 -I lost.py <work folder> <parse.json> <dir> <scan id> <out.json>
   work folder: dl/<scan id>/d.xml (archive.org's _djvu.xml); parse.json: ../apply/snapshot.py's
fulldiff.py skipped any run of over 60 scan words with nothing opposite it, to be rid of footnotes, and
so missed the end of Problems XVI.13, lost over a page turn. Here footnotes are told by their smaller type.
Control: with XVI.13 cut at "it stops alike the moving", the run must be listed."""
import re,sys,json,bisect,difflib,collections
S=sys.argv[1]+'/'; N=json.load(open(sys.argv[2])); d,sid,out=sys.argv[3:6]
norm=lambda w:re.sub(r'[^a-z0-9]','',w.lower().replace('æ','ae').replace('œ','oe').replace('ô','o').replace('é','e'))
sp=lambda t:[w for w in re.split(r'\s+|(?<=\w)[-—–]+(?=\w)|[—–]+',t) if norm(w)]
A=[]
for k,v in N.items():
    if k.split('|')[0]==d:
        for ch,x in v.items(): A+=[(norm(w),w,ch) for w in sp(re.sub(r'\[\^\d+\]|<[^>]+>',' ',x))]

import html
x=open(S+f'dl/{sid}/d.xml',errors='replace').read(); B=[]; ln=0; carry=None
for pg,o in enumerate(re.findall(r'<OBJECT.*?</OBJECT>',x,re.S)):
    H=int(re.search(r'height="(\d+)"',o)[1])
    for l in re.findall(r'<LINE[^>]*>.*?</LINE>',o,re.S):
        W=[(html.unescape(w).strip(),[int(v) for v in c.split(',')[:4]]) for c,w in re.findall(r'coords="([^"]+)"[^>]*>(.*?)</WORD>',l,re.S)]
        W=[w for w in W if w[0]]
        if not W: continue
        ln+=1; txt=' '.join(w[0] for w in W)
        hh=sorted(abs(w[1][1]-w[1][3]) for w in W if re.search('[a-z]{2}',w[0])) or [0]
        cw=[abs(w[1][2]-w[1][0])/len(w[0]) for w in W if len(w[0])>2]; cw=sorted(cw)[len(cw)//2] if cw else 0
        size=hh[min(len(hh)-1,int(.8*len(hh)))]
        up=sum(ch.isupper() for ch in txt); lo=sum(ch.islower() for ch in txt); hd=(up>=lo and len(W)<10) or (W[0][1][1]<.12*H and len(W)<9 and (up>lo*.5))
        for q,(w,c) in enumerate(W):
            for p in sp(w):
                if carry and q==0: B[-1]=(norm(carry+p),carry+p)+B[-1][2:]; carry=None; continue
                B.append((norm(p),p,ln,size,cw,hd,pg,c))
            carry=None
        if re.search(r'[a-z][-¬]$',W[-1][0]): carry=W[-1][0][:-1]
a=[x[0] for x in A]; b=[x[0] for x in B]
P=[]
for n in (7,5,4):
    def u(t):
        c={}
        for i in range(len(t)-n+1):
            k=tuple(t[i:i+n]); c[k]=-1 if k in c else i
        return c
    ua,ub=u(a),u(b); P+=[(i,ub[k]) for k,i in ua.items() if i>=0 and ub.get(k,-1)>=0]
P=sorted(set(P)); tails=[];idx=[];prev=[-1]*len(P)
for k,(i,j) in enumerate(P):
    p=bisect.bisect_left(tails,j); prev[k]=idx[p-1] if p else -1
    if p==len(tails): tails.append(j);idx.append(k)
    else: tails[p]=j;idx[p]=k
C=[];k=idx[-1] if idx else -1
while k>=0: C.append(P[k]);k=prev[k]
C.reverse(); M={}; last=(-1,-1)
def fill(i1,i2,j1,j2):
    if i1<i2 and j1<j2 and (i2-i1)*(j2-j1)<9e6:
        for t in difflib.SequenceMatcher(None,a[i1:i2],b[j1:j2],autojunk=False).get_matching_blocks():
            if t.size>=1:
                for q in range(t.size): M[i1+t.a+q]=j1+t.b+q
for i,j in C:
    if last[0]>=0 and (i<=last[0] or j<=last[1]): continue
    if last[0]>=0: fill(last[0]+1,i,last[1]+1,j)
    M[i]=j; last=(i,j)
ms=sorted(M.items()); R=[]
# drop weak isolated matches so that a stray 'the' cannot split a gap
good=[]
for q,(i,j) in enumerate(ms):
    run=1
    r=q
    while r and ms[r-1]==(ms[r][0]-1,ms[r][1]-1): r-=1; run+=1
    r=q
    while r+1<len(ms) and ms[r+1]==(ms[r][0]+1,ms[r][1]+1): r+=1; run+=1
    if run>=3: good.append((i,j))

def med(v): v=sorted(v); return v[len(v)//2]
gb=[B[j] for _,j in good]
for q,((i,j),(i2,j2)) in enumerate(zip(good,good[1:])):
    g=range(j+1,j2)
    if not len(g): continue
    loc=gb[max(0,q-250):q+250]; rs=med([z[3] for z in loc]); rc=med([z[4] for z in loc])
    un=[z for z in g if not B[z][5] and (B[z][2] in (B[j][2],B[j2][2]) or B[z][3]>=.93*rs and B[z][4]>=.9*rc)]
    site=collections.Counter(z[0] for z in A[i+1:i2]); real=collections.Counter(b[z] for z in un if re.fullmatch(r'[a-z]{2,}|a|i',b[z]))
    net=sum(real.values())-(i2-i-1)
    if net>=2: R.append(dict(ch=A[i][2],i=i,net=net,pg=B[j][6],before=' '.join(z[1] for z in A[max(0,i-7):i+1]),site=' '.join(z[1] for z in A[i+1:i2]),body=' '.join(B[z][1] for z in un),after=' '.join(z[1] for z in A[i2:i2+6]),ends=A[i][2]!=A[i2][2]))
json.dump(dict(dir=d,scan=sid,cover=len(good)/max(1,len(A)),R=R),open(out,'w'),ensure_ascii=False)
print(d,sid,f'{len(good)/max(1,len(A)):.1%}',len(R),sum(r['net']>=5 for r in R))
