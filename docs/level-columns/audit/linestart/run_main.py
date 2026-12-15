import sys, json, collections
sys.path.insert(0,"/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart")
import ls; from ls import *
ls.ROUND=1
OUT="/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart/"
summ={}
for work,trans,src in (("Cat","edghill","cat-edghill"),("Int","edghill","int-edghill"),("APr","jenkinson","apr-jenkinson"),("APo","mure","apo-mure"),("Cat","taylor","cat-taylor"),("Int","taylor","int-taylor")):
    anch=load_anch(src); rows=ls.run(work,trans,anch)
    json.dump(rows,open(OUT+f"rows-{work}-{trans}.json","w"),ensure_ascii=False,indent=1)
    c=collections.Counter(r.get("class","no result") for r in rows)
    fl=[r for r in rows if r.get("flag")]
    summ[f"{work}-{trans}"]=dict(ticks=len(anch),rows=len(rows),**c,flagged=len(fl))
    print(work,trans,len(anch),dict(c),"flagged",len(fl))
    for r in fl[:10]: print("   FLAG",r["bekker"],r["flag"],"|",r["greek"][:50],"|",r["at"][:40])
    with open(OUT+f"proposed-anchors-{src}.yaml","w") as f:
        f.write("# Line-start placement (audit/linestart/ls.py, round 1). Proposed only; NOT in sources/. Keys without a result are omitted.\n")
        for r in rows:
            if "at" in r:
                a=r["at"].replace("\\","\\\\").replace('"','\\"')
                f.write(f'- bekker: "{r["bekker"]}"\n  at: "{a}"\n')
json.dump(summ,open(OUT+"summary.json","w"),indent=1)
