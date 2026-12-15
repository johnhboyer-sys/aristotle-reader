import sys, json, re, collections
sys.path.insert(0,"/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart")
import ls
from ls import *
ls.ROUND=int(sys.argv[1]) if len(sys.argv)>1 else 1
D=json.loads(re.search(r"const D = (\[.*?\]);\n",open(REPO/"docs/level-columns/taylor-page/index.html").read(),re.S).group(1))
key=json.load(open(REPO/"docs/level-columns/taylor-page/answer-key.json"))
RUL=dict(x.split() for x in "10b15 B,12a15 B,13b25 B,16a26 B,19a7 B,19b30 B,23a21 A,2a15 A,2b30 B,3a15 A,4a15 A,7a10 A,7b20 B,8a15 A,9a10 A,9b30 B".split(","))
NEI={"12a30":(18,"is"),"16b33":(11,"but"),"17a9":(12,"afterwards"),"5b20":(15,"things")}
res={}; allrows={}
for work,srcd in (("Cat","cat-taylor"),("Int","int-taylor")):
    anch=load_anch(srcd); rows=ls.run(work,"taylor",anch)
    allrows[work]=rows
    # book frame for target mapping
    F=Frame(work,"taylor",1)
    for d in [d for d in D if d["work"]==work]:
        # seg words
        sw=[];mk={}
        for s in d["seg"]:
            if "m" in s: mk[s["m"]]=len(sw)
            else: sw+=s["t"].split()
        # regex-word map: whitespace idx -> list of regex words
        flat=[];widx={}
        for i,t in enumerate(sw):
            ms=WRE.findall(t); widx[i]=len(flat); flat+=ms
        # locate flat[:8] in F.W
        k=8; hit=[i for i in range(len(F.W)-k) if F.W[i:i+k]==flat[:k]]
        rw=next(r for r in rows if r['bekker']==d['id'])
        base=min(hit,key=lambda h:abs(h-rw.get('cur_pos',0)))
        def tgt(i):
            return base+widx[i] if i<len(sw) else None
        row=next(r for r in rows if r["bekker"]==d["id"])
        letter=key[d["id"]]
        if d["id"] in NEI:
            i,txt=NEI[d["id"]]; t=tgt(i); assert sw[i].strip(".,;:")==txt,(sw[i],txt); label="neither:"+txt
        else:
            L=RUL[d["id"]]; t=tgt(mk[L]); label=L+(" (hand)" if L==letter else " (old bulk)")
        hand=tgt(mk[letter])
        res[d["id"]]=dict(target=t,label=label,new=row.get("pos"),cur=row.get("cur_pos"),hand=hand,flag=row.get("flag"),
                          tw=F.W[t],nw=F.W[row["pos"]] if "pos" in row else None,handcheck=(hand==row.get("cur_pos")),at=row.get("at"))
ex=w2=0
print("id target-word new-word dist class  handpos==anchor flag")
for k,v in sorted(res.items()):
    d=v["new"]-v["target"] if v["new"] is not None else None
    c="exact" if d==0 else "<=2" if abs(d)<=2 else "off"
    ex+=d==0; w2+=abs(d)<=2
    print(k,v["label"],"|",v["tw"],"|",v["nw"],"|",d,c,v["handcheck"],v["flag"],"|",v["at"])
print("exact",ex,"within2",w2,"of",len(res))
# all taylor ticks
tot=agree=0; miss=[]
for work,rows in allrows.items():
    for r in rows:
        if "delta" not in r: continue
        if work=="Cat":
            m=re.match(r"(\d+)([ab])",r["bekker"]); n=int(m.group(1))
            if 14<=n<=15: continue
        tot+=1
        if abs(r["delta"])<=2: agree+=1
        else: miss.append(r)
print("all taylor",tot,"agree<=2",agree,round(agree/tot,3))
json.dump(miss,open("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart/taylor-misses-r"+str(ls.ROUND)+".json","w"),ensure_ascii=False,indent=1)
json.dump(res,open("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart/gate20-r"+str(ls.ROUND)+".json","w"),ensure_ascii=False,indent=1)
