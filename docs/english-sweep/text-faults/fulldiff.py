"""python3 -I fulldiff.py <work folder> <dir> <scan id> <out.json>: every difference, words and stops, between the site's text and a scan's.
Anchors on n-grams found once in each, in order, then compares the gaps."""
import re,sys,json,collections,difflib,bisect
S=sys.argv.pop(1)   # a work folder holding texts/<dir>.txt (sweep/export_texts.py) and dl/<id>/scan.txt
d,sid,out=sys.argv[1:4]
norm=lambda w:re.sub(r'[^a-z0-9]','',w.lower().replace('æ','ae').replace('œ','oe').replace('ô','o').replace('é','e'))
def split(t):
    r=[]
    for m in re.finditer(r'\S+',t):
        for p in re.split(r'(?<=[A-Za-z)\]’\'”.,;:!?])[-—–]+(?=[A-Za-z(\[‘\'“])',m.group(0)): r.append((p,m.start()))
    return r
st=open(f'{S}/texts/{d}.txt').read(); sc=open(f'{S}/dl/{sid}/scan.txt',errors='replace').read()
sc=re.sub(r"(\w)[-¬]\s*\n\s*(\w)",r"\1\2",sc)
sc=re.sub(r'(?<=[A-Za-z\)’”])\s+(?=[;:?!.,](\s|[’”\d]))','',sc)
def body(l):
    a=sum(c.isalpha() for c in l); return sum(c.islower() for c in l)>=2 and a>=.4*len(l.strip())
sc='\n'.join(l for l in sc.split('\n') if body(l) or len(l.strip())>25)
A=[];ch=''
for l in st.split('\n'):
    if l.startswith('=== '): ch=l.strip('= ').replace('book ','').replace(', chapter ','.');continue
    if l.startswith('# '): continue
    for w,_ in split(l):
        A.append((norm(w),w,ch))
A=[a for a in A if a[0]]
B=[(norm(w),w) for w,_ in split(sc)]; B=[b for b in B if b[0]]
a=[x[0] for x in A]; b=[x[0] for x in B]
def uniq(t,n):
    c={}
    for i in range(len(t)-n+1):
        k=tuple(t[i:i+n]); c[k]=-1 if k in c else i
    return {k:v for k,v in c.items() if v>=0}
P=[]
for n in (6,4):
    ua,ub=uniq(a,n),uniq(b,n); P+= [(i,ub[k]) for k,i in ua.items() if k in ub]
P=sorted(set(P))
# longest increasing subsequence on b
tails=[];idx=[];prev=[-1]*len(P)
for k,(i,j) in enumerate(P):
    p=bisect.bisect_left(tails,j)
    if p==len(tails): tails.append(j);idx.append(k)
    else: tails[p]=j;idx[p]=k
    prev[k]=idx[p-1] if p else -1
L=[];k=idx[-1] if idx else -1
while k>=0: L.append(P[k]);k=prev[k]
L.reverse()
match={}
pi=pj=0
def gap(i1,i2,j1,j2):
    if i1>=i2 or j1>=j2: return
    if (i2-i1)*(j2-j1)>4e6: return
    for t,x1,x2,y1,y2 in difflib.SequenceMatcher(None,a[i1:i2],b[j1:j2],autojunk=False).get_opcodes():
        if t=='equal':
            for q in range(x2-x1): match[i1+x1+q]=j1+y1+q
last=None
for i,j in L:
    if last and i<=last[0] or last and j<=last[1]: continue
    if last: gap(last[0]+1,i,last[1]+1,j)
    match[i]=j; last=(i,j)
M=sorted(match.items()); ops=[]
for (i,j),(i2,j2) in zip(M,M[1:]):
    if i2-i>1 or j2-j>1: ops.append((i+1,i2,j+1,j2))
ctx=lambda T,p,q,n=9:' '.join(T[x][1] for x in range(max(0,p-n),p))+' ⟦'+' '.join(T[x][1] for x in range(p,q))+'⟧ '+' '.join(T[x][1] for x in range(q,min(len(T),q+n)))
W=[]
for i1,i2,j1,j2 in ops:
    if j2-j1>60 and i2==i1: continue
    W.append(dict(ch=A[min(i1,len(A)-1)][2],i=i1,site=' '.join(x[1] for x in A[i1:i2]),scan=' '.join(x[1] for x in B[j1:j2]),sctx=ctx(A,i1,i2),pctx=ctx(B,j1,j2)))
# stops: between two matched adjacent words
U=[]
tail=lambda w:re.sub(r'[\s\d*†‡?°^"“”‘’\'«»®]+$','',re.sub(r'^.*[A-Za-z]','',w)) # after last letter
E=lambda w:bool(re.search(r'[.!?;:,]',re.sub(r'^.*[A-Za-z0-9]','',w)))
for (i,j),(i2,j2) in zip(M,M[1:]):
    if i2!=i+1: continue
    w,x=A[i][1],A[i2][1]; pw,px=B[j][1],B[j2][1]
    W1=re.sub(r'^\W+','',x)[:1].isupper(); 
    sp=re.sub(r'^.*[A-Za-z0-9]','',w); pp=re.sub(r'^.*?[A-Za-z]+','',pw)
    why=None
    if j2==j+1 and E(pw) and not re.search(r'[.!?;:,]',sp): why='stop lost' if re.search(r'[.!?;:]',pp) else 'comma lost'
    elif j2==j+1 and re.search(r'[.!?;:,]',sp) and not E(pw) and not re.search(r'[\d*?]',pp): why='stop stray'
    elif x[:1].isupper() and px[:1].islower(): why='capital'
    elif x[:1].islower() and px[:1].isupper(): why='small letter'
    if why: U.append(dict(why=why,ch=A[i][2],i=i,sctx=ctx(A,i,i2+1,7),pctx=ctx(B,j,j2+1,7)))
json.dump(dict(dir=d,scan=sid,words=len(A),matched=len(match),W=W,U=U),open(out,'w'),ensure_ascii=False,indent=1)
print(d,sid,len(A),f'{len(match)/len(A):.1%}',len(W),collections.Counter(u['why'] for u in U))
