import sys, json, random; sys.path.insert(0,'.')
from common import *
from place import Frame, lineof
def show(work,trans,keys,fn):
    rows={r["bekker"]:r for r in json.load(open(fn))}
    F={}
    for k in keys:
        r=rows[k]; F.setdefault(r["book"],Frame(work,trans,r["book"])); f=F[r["book"]]
        cid=r["col"]; lo=f.col[cid][0]; c=cut(cid); m=merged(cid,trans); w=c["english"][trans]["words"]
        print("=====",k,r.get("class"),"cur",r.get("cur_pos"),"new",r.get("pos"),"method",r.get("method"),"run",r.get("run_words"),"of",r.get("nlinked_words"),"tok",r["ntok"])
        print("GREEK:",r["greek"])
        gf=dict(c["greek"]); parts=[]
        for u in m["units"]:
            if any(lineof(g)==k for g in u["g"]):
                ws=[(lo+i) for i in sorted(set(u["lit"])|set(u["loose"]))]
                parts.append(" ".join(gf[g] for g in u["g"])+" => "+(" ".join(f.W[i] for i in ws) or "-")+(" @%d"%ws[0] if ws else ""))
        print("UNITS:", " | ".join(parts))
        a=min(r.get("cur_pos",r["pos"]) if r.get("cur_pos",-1)>=0 else r["pos"],r["pos"]); b=max(r.get("cur_pos",-1),r["pos"])
        print("ENGLISH %d..%d (cur=%s new=%s):"%(a-3,b+12,r.get("cur_pos"),r.get("pos")), " ".join(("[CUR]" if i==r.get("cur_pos") else "")+("[NEW]" if i==r["pos"] else "")+f.W[i] for i in range(max(0,a-3),min(len(f.W),b+12))))
if __name__=="__main__":
    work,trans,fn=sys.argv[1:4]; keys=sys.argv[4:]
    show(work,trans,keys,fn)
