"""Collect per-line old/refined placements + windows for linked translations (read-only)."""
import sys,json,re,collections,bisect
sys.path.insert(0,"/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart2")
import ls2, ls
from ls import *
import ls_other, common_o as co
from ls_other import PUNCT,STRONG,Sh
MAIN=[("Cat","edghill","cat-edghill","Cat/Edghill","logic"),("Int","edghill","int-edghill","Int/Edghill","logic"),
      ("APr","jenkinson","apr-jenkinson","APr/Jenkinson","logic"),("APo","mure","apo-mure","APo/Mure","logic")]
OTH=[("Top-owen","Top/Owen","logic"),("SE-owen","SE/Owen","logic"),("EN-peters","NE/Peters","ethics"),("Poet-butcher","Poet/Butcher","poetics")]
class Win:
    def __init__(s,W,txt): s.W=W; s.txt=txt
def piece(F,i,j):
    out=[];k=i
    while k<j:
        cid=F.span[k][0]; e=k
        while e+1<j and F.span[e+1][0]==cid: e+=1
        end=F.span[e+1][1] if e+1<len(F.W) and F.span[e+1][0]==cid else len(F.text[cid])
        out.append(" ".join(F.text[cid][F.span[k][1]:end].split())); k=e+1
    return " ".join(out)
def both(fn_old_new):
    pass
def run_main(work,trans,src,label,genre):
    anch=load_anch(src); idx=index(); books=sorted({c["book"] for c in idx["chunks"] if c["work"]==work}); cases=[]
    for book in books:
        F,tokw,wline,toks,line_cid,linetext=ls.book_data(work,trans,book)
        lines=list(toks.keys()); win=Win(F.W,lambda i,j,F=F:piece(F,i,j))
        for i,ln in enumerate(lines):
            if ln not in anch: continue
            prev=lines[i-1] if i else None
            ls2.uninstall(); r0=ls.place_line(F,tokw,wline,toks,ln,prev)
            r=ls2.place_line2(F,tokw,wline,toks,ln,prev)
            if r is None: continue
            lo,hi=F.col[line_cid[ln]]; cur=F.find(anch[ln],lo,hi)
            if cur<0: cur=F.find(anch[ln],0,len(F.W))
            if cur<0: continue
            cases.append(dict(id=f"{work}-{ln}",bekker=ln,label=label,genre=genre,col=line_cid[ln],book=book,greek=linetext.get(ln,""),
              prev=linetext[lines[i-1]] if i else "",next=linetext[lines[i+1]] if i+1<len(lines) else "",win=win,
              old=r0["pos"],new=r["pos"],cur=cur,flag=r.get("flag") or [],spill=bool(r.get("spill")),sup=r.get("sup"),first=bool(re.search(r"[ab]1$",ln))))
    return cases
def run_other(key,label,genre):
    t=co.TARGETS[key]; books={}; cases=[]
    for stem,p in co.cut_files(t):
        c=json.load(open(p)); bn=co.book_no(stem)
        book=books.setdefault((t["work"],bn),json.load(open(co.DIST/t["work"]/f"book-{bn:02d}.json")))
        r=co.rebuild(book,c["chapters"],t["slot"]); W=r["words"]; raw=r["english_raw"]
        F=Sh(); F.W=W; F.B=[];F.S=[];prev=0
        for s_,e_ in zip(r["wstart"],r["wend"]):
            g=raw[prev:s_]; F.B.append(bool(PUNCT.search(g)) or prev==0); F.S.append(bool(STRONG.search(g)) or prev==0); prev=e_
        F.span=[(0,)]*len(W)
        ws=r["wstart"]
        txt=lambda i,j,raw=raw,ws=ws:" ".join(raw[ws[i] if i<len(ws) else len(raw):ws[j] if j<len(ws) else len(raw)].split())
        win=Win(W,txt)
        units,missing=co.load_units(t,stem,len(c["parts"]))
        tokw={}; wline=collections.defaultdict(set)
        for u in units:
            wss=sorted(set(u["lit"])|set(u["loose"])); n=len(u["g"]); every=set(wss)|set(u["sup"])
            for w in every:
                for g in u["g"]: wline[w].add(lineof(g))
            for k,g in enumerate(u["g"]):
                if not wss: tokw[g]=[]; continue
                a=k*len(wss)//n; b=max((k+1)*len(wss)//n,a+1); tokw[g]=wss[a:b]
        toks=collections.OrderedDict()
        for g,w in c["greek"]: toks.setdefault(lineof(g),[]).append((g,w))
        lines=list(toks.keys()); lkeys=list(r["lines"].keys())
        for (lab,off,real,pg,n) in r["ticks"]:
            lid=f"{pg}{n}"
            if lid not in r["lines"]:
                alt=[l for l in r["lines"] if l.startswith(lid) and not l[len(lid):len(lid)+1].isdigit()]; lid=alt[0] if alt else lid
            if lid not in toks: continue
            cur=min(bisect.bisect_left(ws,off),len(W)-1); i=lines.index(lid); prv=lines[i-1] if i else None
            r0=ls_orig(F,tokw,wline,toks,lid,prv); rr=ls2.place_line2(F,tokw,wline,toks,lid,prv)
            if rr is None: continue
            li=lkeys.index(lid) if lid in lkeys else None
            cases.append(dict(id=f"{t['work']}-{lid}",bekker=lid,label=label,genre=genre,col=pg,book=f"{bn}",greek=r["lines"].get(lid,""),
              prev=r["lines"][lkeys[li-1]] if li else "",next=r["lines"][lkeys[li+1]] if li is not None and li+1<len(lkeys) else "",win=win,
              old=r0["pos"],new=rr["pos"],cur=cur,flag=rr.get("flag") or [],spill=bool(rr.get("spill")),sup=rr.get("sup"),first=(n==1)))
    return cases
ls_orig=ls2._orig
def all_cases():
    out=[]
    for w,t,s,l,g in MAIN: out+=run_main(w,t,s,l,g)
    for k,l,g in OTH: out+=run_other(k,l,g)
    return out
if __name__=="__main__":
    cs=all_cases(); C=collections.Counter()
    for c in cs:
        C[(c["label"],"all")]+=1
        if abs(c["new"]-c["cur"])>2: C[(c["label"],"differs")]+=1
        if c["spill"] and abs(c["new"]-c["old"])>2: C[(c["label"],"spill")]+=1
        if c["flag"] and abs(c["new"]-c["cur"])>2: C[(c["label"],"flag")]+=1
        if c["first"] and abs(c["new"]-c["cur"])>2: C[(c["label"],"first")]+=1
        if c["sup"] and (c["sup"][0]<=2 or c["sup"][0]/max(1,c["sup"][1])<0.4) and not c["flag"] and abs(c["new"]-c["cur"])>2: C[(c["label"],"lowsup")]+=1
    for k in sorted(C): print(k,C[k])
