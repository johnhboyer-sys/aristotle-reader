import sys, json, re, random
sys.path.insert(0,"/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart")
import ls
from ls import *
BASE="/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/"
ruled=set("19a7 16b33 12a15 19b30 8a15 7b20 23a21 4a15 16a26 2a15 9b30 7a10 17a9 9a10 13b25 3a15 2b30 12a30 5b20 10b15".split())
miss=json.load(open(BASE+"audit/linestart/taylor-misses-r1.json"))
print("misses",len(miss))
c=[r for r in miss if r["bekker"] not in ruled and not re.search(r"[ab]1$",r["bekker"])]
print("after exclusions",len(c))
random.seed(20261207)
frames={}
def get(work):
    if work not in frames:
        idx=index(); book=sorted({x["book"] for x in idx["chunks"] if x["work"]==work})[0]
        frames[work]=(ls.book_data(work,"taylor",book))
    return frames[work]
def piece(F,i,j):
    out=[];k=i
    while k<j:
        cid=F.span[k][0]; e=k
        while e+1<j and F.span[e+1][0]==cid: e+=1
        end=F.span[e+1][1] if e+1<len(F.W) and F.span[e+1][0]==cid else len(F.text[cid])
        out.append(" ".join(F.text[cid][F.span[k][1]:end].split())); k=e+1
    return " ".join(out)
cands=[]
for r in c:
    F,tokw,wline,toks,line_cid,linetext=get(r["work"])
    a,b=r["pos"],r["cur_pos"]
    if b is None or b<0: continue
    lo,hi=min(a,b),max(a,b)
    if hi-lo>55: continue
    lines=list(toks.keys()); i=lines.index(r["bekker"])
    if i==0 or i+1>=len(lines): continue
    st=max(0,lo-12); en=min(len(F.W),max(hi+22, st+70)); en=min(en,st+90)
    if en<=hi+5: continue
    r=dict(r,st=st,en=en,prev=linetext[lines[i-1]],next=linetext[lines[i+1]])
    cands.append(r)
print("usable",len(cands))
nc=sum(r["work"]=="Cat" for r in c); ni=len(c)-nc
ncat=round(20*nc/len(c)); nint=20-ncat
print("split",ncat,nint,"of",nc,ni)
def spread(rs,n):
    rs=rs[:]; random.shuffle(rs); out=[];cols=set()
    for r in rs:
        if len(out)<n and r["col"] not in cols: out.append(r); cols.add(r["col"])
    for r in rs:
        if len(out)<n and r not in out: out.append(r)
    return out
pick=spread([r for r in cands if r["work"]=="Cat"],ncat)+spread([r for r in cands if r["work"]=="Int"],nint)
random.shuffle(pick)
D=[];key={}
for r in pick:
    F=get(r["work"])[0]
    hand,new=r["cur_pos"],r["pos"]
    hl=random.choice("AB"); nl="B" if hl=="A" else "A"
    key[r["bekker"]]=hl
    mk=sorted([(hand,hl),(new,nl)])
    (p1,l1),(p2,l2)=mk
    seg=[{"t":piece(F,r["st"],p1)+" "},{"m":l1},{"t":piece(F,p1,p2)+" "},{"m":l2},{"t":piece(F,p2,r["en"])+" "}]
    seg=[s for s in seg if s.get("m") or s["t"].strip()]
    D.append(dict(id=r["bekker"],work=r["work"],greek=r["greek"],prev=r["prev"],next=r["next"],seg=seg))
print([d["id"] for d in D], sum(k=="A" for k in key.values()))
t=open(BASE+"taylor-page/index.html").read()
t=re.sub(r"const D = \[.*?\];\n","const D = "+json.dumps(D,ensure_ascii=False).replace("\\","\\\\")+";\n",t,count=1,flags=re.S)
t=t.replace("taylor/","taylor2/").replace("<title>Taylor ticks: rulings</title>","<title>Taylor ticks — round 2</title>").replace("<h1>Taylor ticks</h1>","<h1>Taylor ticks — round 2</h1>")
open(BASE+"taylor-page-2/index.html","w").write(t)
json.dump(dict(sorted(key.items())),open(BASE+"taylor-page-2/answer-key.json","w"),indent=1)
