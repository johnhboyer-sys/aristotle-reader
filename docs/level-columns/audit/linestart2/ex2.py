import sys,json
sys.path.insert(0,"."); import ls2,ls
from ls import *
ids=sys.argv[1].split()
ls2.uninstall()
for work in ("Cat","Int"):
    F,tokw,wline,toks,line_cid,linetext=ls.book_data(work,"taylor",1)
    lines=list(toks)
    for ln in ids:
        if ln not in lines: continue
        # only the work this id belongs to: use presence in anchors
        if ln not in load_anch("cat-taylor" if work=="Cat" else "int-taylor"): continue
        i=lines.index(ln); prev=lines[i-1]
        ls2.uninstall(); r0=ls.place_line(F,tokw,wline,toks,ln,prev)
        ls2.install(); r1=ls.place_line(F,tokw,wline,toks,ln,prev); ls2.uninstall()
        print("==",work,ln,linetext[ln][:40])
        lo=r0["pos"]-10; out=[]
        for q in range(lo,lo+30):
            s=wline.get(q,set()); lab="P" if s=={prev} else "L" if s=={ln} else "-" if not s else "x"
            out.append(("|" if F.B[q] else "")+F.W[q]+"/"+lab+("*" if q==r0["pos"] else "")+("@" if q==r1["pos"] else ""))
        print(" ".join(out))
