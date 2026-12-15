import sys, json, collections, bisect, re
sys.path.insert(0,"/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart")
import ls
sys.path.insert(0,ls.AUD+"/links-other")
from ls import place_line, norm, content, lineof
import common_o as co
PUNCT=re.compile(r"[.;:,?!—–\n(\"“‘]"); STRONG=re.compile(r"[.;:?!—–\n]")
class Sh: pass
def run_cut(key,t,stem,path,books):
    c=json.load(open(path)); bn=co.book_no(stem)
    book=books.setdefault((t["work"],bn),json.load(open(co.DIST/t["work"]/f"book-{bn:02d}.json")))
    r=co.rebuild(book,c["chapters"],t["slot"]); W=r["words"]; raw=r["english_raw"]
    F=Sh(); F.W=W; F.B=[];F.S=[];prev=0
    for s_,e_ in zip(r["wstart"],r["wend"]):
        g=raw[prev:s_]; F.B.append(bool(PUNCT.search(g)) or prev==0); F.S.append(bool(STRONG.search(g)) or prev==0); prev=e_
    F.span=[(0,)]*len(W)
    F.phrase=lambda i,n:" ".join(raw[r["wstart"][i]:r["wend"][min(i+n-1,len(W)-1)]].split()) if False else " ".join(raw[r["wstart"][i]:r["wend"][min(i+n-1,len(W)-1)]].split())
    units,missing=co.load_units(t,stem,len(c["parts"]))
    tokw={}; wline=collections.defaultdict(set)
    for u in units:
        ws=sorted(set(u["lit"])|set(u["loose"])); n=len(u["g"]); every=set(ws)|set(u["sup"])
        for w in every:
            for g in u["g"]: wline[w].add(lineof(g))
        for k,g in enumerate(u["g"]):
            if not ws: tokw[g]=[]; continue
            a=k*len(ws)//n; b=max((k+1)*len(ws)//n,a+1); tokw[g]=ws[a:b]
    toks=collections.OrderedDict()
    for g,w in c["greek"]: toks.setdefault(lineof(g),[]).append((g,w))
    lines=list(toks.keys()); rows=[]
    for (label,off,real,pg,n) in r["ticks"]:
        lid=f"{pg}{n}"
        if lid not in r["lines"]:
            alt=[l for l in r["lines"] if l.startswith(lid) and not l[len(lid):len(lid)+1].isdigit()]; lid=alt[0] if alt else lid
        row=dict(key=key,bekker=lid,page=pg,n=n,first_line=(n==1))
        cur=min(bisect.bisect_left(r["wstart"],off),len(W)-1); row["cur_pos"]=cur; row["current_at"]=F.phrase(cur,9)
        if lid not in toks: row["status"]="no Greek line"; rows.append(row); continue
        i=lines.index(lid); res=place_line(F,tokw,wline,toks,lid,lines[i-1] if i else None)
        if res is None: row["status"]="no links"; rows.append(row); continue
        row.update(res); row["at"]=F.phrase(res["pos"],9); row["greek"]=r["lines"].get(lid,"")
        d=res["pos"]-cur; row["delta"]=d; a,b=sorted((res["pos"],cur))
        row["class"]="same" if abs(d)<=2 else ("near" if abs(d)<=6 and not any(F.S[j] for j in range(a+1,b+1)) else "differs")
        rows.append(row)
    return rows
if __name__=="__main__":
    OUT=ls.AUD+"/linestart/"; summ={}
    for key in sys.argv[1:]:
        t=co.TARGETS[key]; rows=[]; books={}
        for stem,p in co.cut_files(t): rows+=run_cut(key,t,stem,p,books)
        json.dump(rows,open(OUT+f"rows-{key}.json","w"),ensure_ascii=False,indent=1)
        nf=[r for r in rows if not r.get("first_line")]
        for name,sel in (("all",rows),("non-line-1",nf)):
            cc=collections.Counter(r.get("class","none") for r in sel); print(key,name,len(sel),dict(cc),"flagged",sum(1 for r in sel if r.get("flag")))
        for r in [r for r in rows if r.get("flag")][:10]: print("   FLAG",r["bekker"],r["flag"],"|",r["greek"][:45],"|",r["at"][:40])
        with open(OUT+f"proposed-anchors-{key}.yaml","w") as f:
            f.write("# Line-start placement (audit/linestart/ls_other.py, round 1). Proposed only. 9-word phrases, uniqueness in the work not checked.\n")
            for r in rows:
                if "at" in r:
                    a=r["at"].replace("\\","\\\\").replace('"','\\"'); f.write(f'- bekker: "{r["bekker"]}"\n  at: "{a}"\n')
