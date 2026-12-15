import sys,json,re
sys.path.insert(0,"/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart2")
import ls2, ls
from ls import *
B="/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/"
def Dof(p): return json.loads(re.search(r"const D = (\[.*?\]);\n",open(B+p+"/index.html").read(),re.S).group(1))
D1,D2=Dof("taylor-page"),Dof("taylor-page-2")
RUL1=dict(x.split() for x in "10b15 B,12a15 B,13b25 B,16a26 B,19a7 B,19b30 B,23a21 A,2a15 A,2b30 B,3a15 A,4a15 A,7a10 A,7b20 B,8a15 A,9a10 A,9b30 B".split(","))
NEI1={"12a30":18,"16b33":11,"17a9":12,"5b20":15}
RUL2=dict(x.split() for x in "10a15 A,11b15 B,12a5 B,12b25 A,13a35 A,13b30 A,16b11 A,17a20 B,17b16 B,18a13 A,18b9 B,1a25 B,23a32 A,3a10 A,5a35 A,6a30 B,6b30 A,7a5 B".split(","))
NEI2={"16a29":15,"23b27":23}
K1=json.load(open(B+"taylor-page/answer-key.json")); K2=json.load(open(B+"taylor-page-2/answer-key.json"))
def run(install):
    (ls2.install if install else ls2.uninstall)()
    allrows={}
    for work,srcd in (("Cat","cat-taylor"),("Int","int-taylor")):
        allrows[work]=ls.run(work,"taylor",load_anch(srcd))
    return allrows
def targets(allrows):
    out=[]
    for rnd,D,RUL,NEI,K in ((1,D1,RUL1,NEI1,K1),(2,D2,RUL2,NEI2,K2)):
        for d in D:
            work=d["work"]; F=Frame(work,"taylor",1); rows=allrows[work]
            sw=[];mk={}
            for s in d["seg"]:
                if "m" in s: mk[s["m"]]=len(sw)
                else: sw+=s["t"].split()
            flat=[];widx={}
            for i,t in enumerate(sw):
                widx[i]=len(flat); flat+=WRE.findall(t)
            hit=[i for i in range(len(F.W)-8) if F.W[i:i+8]==flat[:8]]
            rw=next(r for r in rows if r["bekker"]==d["id"])
            base=min(hit,key=lambda h:abs(h-rw.get("cur_pos",0)))
            tg=lambda i: base+widx[i]
            if d["id"] in NEI: t=tg(NEI[d["id"]]); lab="neither"
            else: L=RUL[d["id"]]; t=tg(mk[L]); lab="hand" if L==K[d["id"]] else "method"
            out.append((rnd,work,d["id"],t,lab,tg(mk[K[d["id"]]])))
    return out
def score(allrows,T):
    res=[]
    for rnd,work,i,t,lab,hand in T:
        r=next(x for x in allrows[work] if x["bekker"]==i); F=Frame(work,"taylor",1)
        d=r["pos"]-t
        res.append(dict(rnd=rnd,id=i,work=work,lab=lab,tw=F.W[t],mw=F.W[r["pos"]],d=d,flag=r.get("flag"),spill=r.get("spill"),hand_ok=hand==r.get("cur_pos")))
    return res
def summ(res,name):
    for sub,f in (("flagged",lambda x:bool(x["flag"])),("unflagged",lambda x:not x["flag"]),("all",lambda x:True)):
        s=[x for x in res if f(x)]
        print(name,sub,len(s),"exact",sum(x["d"]==0 for x in s),"<=2",sum(abs(x["d"])<=2 for x in s),"off",sum(abs(x["d"])>2 for x in s))
def taylor_all(allrows):
    tot=ag=fl=0
    for work,rows in allrows.items():
        for r in rows:
            if "delta" not in r: continue
            if work=="Cat":
                n=int(re.match(r"(\d+)",r["bekker"]).group(1))
                if 14<=n<=15: continue
            tot+=1; ag+=abs(r["delta"])<=2; fl+=bool(r.get("flag"))
    return tot,ag,fl
if __name__=="__main__":
    out={}
    for name,inst in (("old",False),("new",True)):
        ar=run(inst); T=targets(ar); res=score(ar,T); out[name]=res
        summ(res,name); tot,ag,fl=taylor_all(ar); print(name,"taylor-wide",tot,ag,round(ag/tot,3),"flagged rows",fl)
        print(name,"spill-moved rows",sum(bool(r.get("spill")) for w in ar.values() for r in w))
    for o,n in zip(out["old"],out["new"]):
        print(o["rnd"],o["id"],o["lab"],"|",o["tw"],"| old",o["mw"],o["d"],"| new",n["mw"],n["d"],n["flag"],"S" if n["spill"] else "")
    json.dump(out,open("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart2/gate40.json","w"),ensure_ascii=False,indent=1)
