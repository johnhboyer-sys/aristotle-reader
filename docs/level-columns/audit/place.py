"""Where does each English Bekker tick belong, by the word links?  python3 -I place.py <work> <trans> [--loose=0|1]
Writes out/<work>-<trans>.json (rows) ."""
import sys, json, collections; sys.path.insert(0,'.')
from common import *
import yaml_lite
ANCH = {("Cat","edghill"):"cat-edghill",("Cat","taylor"):"cat-taylor",("Int","edghill"):"int-edghill",("Int","taylor"):"int-taylor",
        ("APr","jenkinson"):"apr-jenkinson",("APo","mure"):"apo-mure"}
GAP = 7        # linked words further apart than this start a new run
SNAP = 3       # tick may move back at most this many words to reach a clause start
PUNCT = re.compile(r"[.;:,?!—–\n(\"“‘]")
STRONG = re.compile(r"[.;:?!—–\n]")

def lineof(g): return g.rsplit(".",1)[0]
def colkey(line): return re.match(r"(\d+[ab])", line).group(1)

class Frame:
    """All of one translation's English words for one work-book, in cut order."""
    def __init__(s, work, trans, book):
        s.W=[]; s.B=[]; s.S=[]; s.span=[]; s.col={}; s.cols=[]; s.text={}
        idx=index()
        for c in idx["chunks"]:
            if c["work"]!=work or c["book"]!=book: continue
            e=cut(c["id"])["english"][trans]; t=e["text"]
            ms=list(WRE.finditer(t)); assert [m.group() for m in ms]==e["words"], c["id"]
            start=len(s.W); prev=0
            for m in ms:
                s.B.append(bool(PUNCT.search(t[prev:m.start()])) or prev==0)
                s.S.append(bool(STRONG.search(t[prev:m.start()])) or prev==0)
                s.W.append(m.group()); s.span.append((c["id"],m.start(),m.end())); prev=m.end()
            s.col[c["id"]]=(start,len(s.W)); s.cols.append(c["id"]); s.text[c["id"]]=t
    def phrase(s, i, n):
        cid,a,_=s.span[i]; j=min(i+n-1,len(s.W)-1)
        cid2,_,b=s.span[j]
        if cid2!=cid: j=s.col[cid][1]-1; b=s.span[j][2]
        return " ".join(s.text[cid][a:b].split())
    def find(s, phrase, lo, hi):
        pw0=words(phrase)
        for drop in (0,1,2):          # a phrase that opens on a cut-split word loses its first words
            pw=pw0[drop:]
            for k in (None,8,6,5,4):
                part=pw if k is None else pw[:k]
                if k is not None and len(pw)<=k: continue
                for i in range(lo,hi-len(part)+1):
                    if s.W[i:i+len(part)]==part: return i-drop if i-drop>=0 else i
        return -1

def analyse(work, trans, use_loose):
    anchors={}
    if (work,trans) in ANCH:
        for a in yaml_lite.load_anchors(REPO/"sources"/ANCH[(work,trans)]/"anchors.yaml"): anchors[a["bekker"]]=a["at"]
    idx=index(); books=sorted({c["book"] for c in idx["chunks"] if c["work"]==work})
    rows=[]
    for book in books:
        F=Frame(work,trans,book)
        links={}   # line -> {word: count}; word -> {line}
        wline=collections.defaultdict(set); lcount=collections.defaultdict(set); lunits=collections.defaultdict(list)
        glines={}; gtext={}; ntok=collections.Counter(); nlinked=collections.Counter()
        lead_tok={}; trail_tok={}
        for ci,cid in enumerate(F.cols):
            c=cut(cid); m=merged(cid,trans); lo=F.col[cid][0]
            gtext.update(c["lines"])
            for u in m["units"]:
                lc=collections.Counter(lineof(g) for g in u["g"]); ln=max(lc, key=lambda k:(lc[k],-min(i for i,g in enumerate(u["g"]) if lineof(g)==k)))
                for g in u["g"]: ntok[lineof(g)]+=1
                ws=set(u["lit"])|(set(u["loose"]) if use_loose else set())
                allw=ws|set(u["loose"])|set(u["sup"])
                for w in allw: wline[lo+w].add(ln)
                for w in ws: lcount[ln].add(lo+w)
                if ws:
                    for L_,n_ in lc.items(): lunits[L_].append(([lo+w for w in ws],n_))
                if allw:
                    for g in u["g"]: nlinked[lineof(g)]+=1
            # token-level link flags in cut order (any label counts as linked)
            flag={}
            for u in m["units"]:
                for g in u["g"]: flag[g]=bool(u["lit"] or u["loose"] or u["sup"])
            tl=[(g,flag[g]) for g,_ in c["greek"]]
            lead=[]; 
            for g,f in tl:
                if f: break
                lead.append(g)
            trail=[]
            for g,f in reversed(tl):
                if f: break
                trail.append(g)
            lead_tok[cid]=lead; trail_tok[cid]=list(reversed(trail))
        # propose a position for every Greek line of the book that has a current tick, plus the column's first line
        tick_lines=[ln for ln in anchors if ln in {l for cid in F.cols for l in cut(cid)["lines"]}] if anchors else \
                   [ln for cid in F.cols for ln in cut(cid)["lines"]]
        colfirst={cid:list(cut(cid)["lines"])[0] for cid in F.cols}
        for ln in tick_lines:
            col=colkey(ln); cid=f"{work}-{col}" if work in("Cat","Int") else None
            if cid is None or cid not in F.col:
                cid=next((x for x in F.cols if x.endswith("-"+col) or x.split("-",1)[1]==col),None)
            if cid is None: continue
            lo,hi=F.col[cid]
            pos=sorted(lcount.get(ln,()))
            row={"work":work,"trans":trans,"book":book,"bekker":ln,"col":cid,"greek":gtext.get(ln,""),
                 "first_line":colfirst[cid]==ln,"ntok":ntok[ln],"nlinked_tok":nlinked[ln],"nlinked_words":len(pos)}
            # runs: linked words closer than GAP and in one sentence (no . ; : ? ! dash between)
            runs=[]; 
            for p in pos:
                if runs and p-runs[-1][-1]<=GAP and not any(F.S[i] for i in range(runs[-1][-1]+1,p+1)): runs[-1].append(p)
                else: runs.append([p])
            best=None
            if runs:
                # weight of a run = Greek tokens of this line whose English falls in it (a unit's tokens
                # are shared out by where its words lie), so a long English phrase cannot outvote a short one
                def wt(r):
                    rs=set(r); t=0.0
                    for ps,n_ in lunits[ln]: t+=n_*len(rs.intersection(ps))/len(ps)
                    return t
                best=max(runs,key=lambda r:(round(wt(r),6),-r[0]))
                row["run_words"]=len(best); row["run_span"]=[best[0],best[-1]]; row["run_weight"]=round(wt(best),2)
            method="cluster"
            start=best[0] if best else None
            if ntok[ln]==0: row["status"]="no Greek line"; rows.append(row); continue
            if nlinked[ln]*2<ntok[ln]:
                # Most of the line has no English in this cut: its English lies across a column edge.
                ci=F.cols.index(cid); my=[g for g,_ in cut(cid)["greek"] if lineof(g)==ln]
                for side in ("trail","lead"):
                    if side=="trail" and ci+1<len(F.cols): a_,b_=cid,F.cols[ci+1]
                    elif side=="lead" and ci>0: a_,b_=F.cols[ci-1],cid
                    else: continue
                    edge=trail_tok[a_]+lead_tok[b_]
                    mine=[edge.index(g) for g in my if g in edge]
                    if len(mine)*2<len(my): continue
                    alo,ahi=F.col[a_]; blo,bhi=F.col[b_]
                    lastl=max([i for i in range(alo,ahi) if i in wline],default=alo-1)
                    firstl=min([i for i in range(blo,bhi) if i in wline],default=bhi)
                    Us,Ue=lastl+1,firstl
                    if Ue<=Us: continue
                    start=Us+int((Ue-Us)*min(mine)/len(edge)); method="edge"
                    row["edge"]={"U":[Us,Ue],"edge_tokens":len(edge),"first_token_rank":min(mine)}
                    row["run_words"]=0; break
            if method=="cluster" and best:
                med=best[len(best)//2]; c0=med
                while c0>0 and not F.B[c0]: c0-=1
                if c0>best[0]: start=c0; row["bulk_clause_start"]=True
            if start is None:
                row["status"]="no links"; rows.append(row); continue
            # snap back to a clause start
            p=start; st=0
            while st<SNAP and not F.B[p] and p-1>=0 and (not wline.get(p-1) or wline[p-1]=={ln}) and F.span[p-1][0]==F.span[p][0]:
                p-=1; st+=1
            if not F.B[p]: p=start      # no clause start close by: stay on the first linked word
            row["method"]=method; row["pos"]=p
            row["low_support"]=(method=="cluster" and row.get("run_weight",0)/ntok[ln]<0.5)
            row["proposed_at"]=F.phrase(p,9)
            row["prop_in_col"]=F.span[p][0]
            # current tick
            if ln in anchors:
                cur=F.find(anchors[ln],lo,hi)
                if cur<0:
                    cur=F.find(anchors[ln],0,len(F.W)); row["cur_outside_col"]=True
                row["current_at"]=anchors[ln]; row["cur_pos"]=cur
                if cur>=0:
                    d=p-cur; row["delta"]=d
                    a,b=sorted((p,cur))
                    if abs(d)<=2: k="same"
                    elif abs(d)<=6 and not any(F.S[i] for i in range(a+1,b+1)): k="near"
                    else: k="differs"
                    row["class"]=k
                    row["w_between"]=" ".join(F.W[a:b][:20]) if k!="same" else ""
                else: row["class"]="current-unresolved"
            rows.append(row)
        # order check within the book: ticks must rise with the line number
        last=-1
        for r in [r for r in rows if r["book"]==book and "pos" in r]:
            r["order_ok"]=r["pos"]>last
            if r["order_ok"]: last=r["pos"]
    return rows

if __name__=="__main__":
    work,trans=sys.argv[1:3]; loose="--loose=1" in sys.argv
    rows=analyse(work,trans,loose)
    Path("out").mkdir(exist_ok=True)
    json.dump(rows,open(f"out/{work}-{trans}{'-loose' if loose else ''}.json","w"),ensure_ascii=False,indent=1)
    c=collections.Counter(r.get("class",r.get("status","?"))+("*" if r.get("low_support") and r.get("class")=="differs" else "") for r in rows); print(work,trans,"loose" if loose else "lit",len(rows),dict(c))
