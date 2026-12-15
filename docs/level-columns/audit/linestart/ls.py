"""Line-start tick placement from word links.  Library; see linestart.md.
ROUND = 1 or 2 (module global) selects the parameter set."""
import sys, re, json, collections, statistics, unicodedata
AUD="/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit"
sys.path.insert(0,AUD)
import os; os.chdir(AUD)
from common import *
import place, yaml_lite
from place import Frame, lineof, colkey
ROUND=1
def P():
    return dict(K=3, WIN=(6,10)) if ROUND==1 else dict(K=3, WIN=(6,10))
def norm(t):
    t=unicodedata.normalize("NFD",t.lower()); t="".join(ch for ch in t if not unicodedata.combining(ch))
    return re.sub(r"[^α-ω]","",t)
POST={"δε","γαρ","μεν","ουν","τε","γε","δη","αρα","τοινυν","μεντοι","αν","που","δητα","τοι","γουν","δηπου"}
FUNC={"a","an","the","in","of","to","by","for","from","with","on","at","and","but","or","so","thus","therefore","also","as","that","than","nor","not","neither","both","for","if","when","since","because","hence","then","now","yet","again","moreover","further","farther","still","however","indeed","whether","into","upon","among","between","without","through"}
def book_data(work,trans,book):
    F=Frame(work,trans,book)
    tokw={}; wline=collections.defaultdict(set); order=[]   # order: lines in order
    toks=collections.OrderedDict(); line_cid={}; linetext={}
    for cid in F.cols:
        c=cut(cid); m=merged(cid,trans); lo=F.col[cid][0]
        for ln,t in c["lines"].items(): line_cid[ln]=cid; linetext[ln]=t
        for g,w in c["greek"]: toks.setdefault(lineof(g),[]).append((g,w))
        for u in m["units"]:
            ws=sorted(set(u["lit"])|set(u["loose"])); n=len(u["g"]); every=set(u["lit"])|set(u["loose"])|set(u["sup"])
            for w in every:
                for g in u["g"]: wline[lo+w].add(lineof(g))
            for k,g in enumerate(u["g"]):
                if not ws: tokw[g]=[]; continue
                a=k*len(ws)//n; b=max((k+1)*len(ws)//n,a+1)
                tokw[g]=[lo+w for w in ws[a:b]]
    return F,tokw,wline,toks,line_cid,linetext
def content(ltoks,tokw):
    out=[]
    for g,w in ltoks:
        if norm(w) in POST: continue
        if tokw.get(g): out.append((g,w,tokw[g]))
    return out
def place_line(F,tokw,wline,toks,ln,prev_ln):
    p=P(); lt=toks.get(ln,[])
    cs=content(lt,tokw)
    if not cs: return None
    cs3=cs[:p["K"]]
    A1=min(cs3[0][2]); cand=[A1]
    for g,w,ws in cs3[1:]:
        cand+= [x for x in ws if A1-p["WIN"][0]<=x<=A1+p["WIN"][1]]
    a=min(cand)
    interp=False
    if ROUND>=2 and prev_ln:
        um=0
        for g,w in lt:
            if norm(w) in POST: continue
            if g==cs3[0][0]: break
            um+=1
        if um:
            ptoks=toks.get(prev_ln,[]); pl=[(g,w) for g,w in ptoks if tokw.get(g)]
            if pl:
                lastg=pl[-1][0]; pend=max(tokw[lastg])
                up=0
                for g,w in reversed(ptoks):
                    if g==lastg: break
                    if norm(w) not in POST: up+=1
                G=a-pend-1
                if 0<G<=25:
                    q=pend+1+int(round(G*up/(up+um))); interp=True
                    return dict(pos=q,raw=a,flag=[],first=[w for _,w,_ in cs3],interp=True)
    # snap back over English function words not linked to another line
    q=a; st=0
    while st<3 and not F.B[q] and q>0 and F.span[q-1][0]==F.span[q][0] and F.W[q-1].lower() in FUNC and (not wline.get(q-1) or wline[q-1]=={ln}):
        q-=1; st+=1
    # flags
    used={g for g,_,_ in cs3}
    rest=sorted(x for g,w,ws in cs if g not in used for x in ws)
    flag=[]
    if rest:
        med=rest[len(rest)//2]
        if a>med: flag.append("first-after-bulk")
        elif med-a>20: flag.append("first-far-before-bulk")
    if prev_ln:
        pc=content(toks.get(prev_ln,[]),tokw)[-1:]
        if pc:
            end=max(min(ws) for _,_,ws in pc)
            if a<end-5: flag.append("first-before-prev-end")
    return dict(pos=q,raw=a,flag=flag,first=[w for _,w,_ in cs3])
def anchors_of(work,trans):
    d=place.ANCH.get((work,trans))
    if not d:
        d={("Cat","owen"):None}.get((work,trans))
    return d
def run(work,trans,anch=None,only=None):
    """anch: dict bekker->at (current ticks); else all first lines. Returns rows."""
    idx=index(); books=sorted({c["book"] for c in idx["chunks"] if c["work"]==work}); rows=[]
    for book in books:
        F,tokw,wline,toks,line_cid,linetext=book_data(work,trans,book)
        lines=list(toks.keys())
        for i,ln in enumerate(lines):
            if anch is not None and ln not in anch: continue
            r=place_line(F,tokw,wline,toks,ln,lines[i-1] if i else None)
            row=dict(work=work,trans=trans,bekker=ln,col=line_cid.get(ln),greek=linetext.get(ln,""))
            if r is None: row["status"]="no links"; rows.append(row); continue
            row.update(r); row["at"]=F.phrase(r["pos"],9)
            if anch and ln in anch:
                lo,hi=F.col[line_cid[ln]]
                cur=F.find(anch[ln],lo,hi)
                if cur<0: cur=F.find(anch[ln],0,len(F.W))
                row["cur_pos"]=cur; row["current_at"]=anch[ln]
                if cur>=0:
                    d=r["pos"]-cur; row["delta"]=d
                    row["class"]="same" if abs(d)<=2 else ("near" if abs(d)<=6 and not any(F.S[j] for j in range(min(r["pos"],cur)+1,max(r["pos"],cur)+1)) else "differs")
            rows.append(row)
    return rows
def load_anch(srcdir):
    return {a["bekker"]:a["at"] for a in yaml_lite.load_anchors(REPO/"sources"/srcdir/"anchors.yaml")}
