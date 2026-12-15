import sys,json,re
sys.path.insert(0,"/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart")
import ls; from ls import *
anch={"Cat":load_anch("cat-taylor"),"Int":load_anch("int-taylor")}
ids={"Cat":"12a5 1a25 10a15 13a35 13b30 5a35 6a30 6b30 23a32".split(),"Int":"3a10 16b11 17b16 23a32 18a13".split()}
for work in ("Cat","Int"):
    F,tokw,wline,toks,line_cid,linetext=ls.book_data(work,"taylor",1)
    rows={r["bekker"]:r for r in json.load(open(f"/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart/rows-{work}-taylor.json"))}
    lines=list(toks)
    for ln in ids[work]:
        if ln not in rows or "pos" not in rows[ln]: continue
        i=lines.index(ln); r=rows[ln]; prev=lines[i-1]
        print("==",work,ln,"pos",r["pos"],"cur",r.get("cur_pos"),r["first"])
        lo=min(r["pos"],r.get("cur_pos") or r["pos"])-8
        out=[]
        for q in range(lo,lo+26):
            s=wline.get(q,set()); lab="P" if s=={prev} else "L" if s=={ln} else "-" if not s else "x"
            out.append(("|" if F.B[q] else "")+F.W[q]+"/"+lab+("*" if q==r["pos"] else "")+("#" if q==r.get("cur_pos") else ""))
        print(" ".join(out))
