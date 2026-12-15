"""Proposed anchors file: python3 -I make_anchors.py <work> <trans> -> proposed-anchors-<work>-<trans>.yaml (+ .tsv)
Rule: a tick moves only when the links put it in a different sentence or more than 6 words away ("differs"),
the dominant run holds at least half the line's Greek tokens (or the line's English lies across a column edge),
and the new ticks still rise with the Bekker line. Everything else keeps its current phrase."""
import sys, json; sys.path.insert(0,'.')
from common import *
from place import Frame, ANCH
import yaml_lite
work,trans=sys.argv[1:3]
rows={r["bekker"]:r for r in json.load(open(f"out/{work}-{trans}-loose.json"))}
anchors=yaml_lite.load_anchors(REPO/"sources"/ANCH[(work,trans)]/"anchors.yaml")
frames={}
def fr(book):
    if book not in frames: frames[book]=Frame(work,trans,book)
    return frames[book]
def unique_phrase(f,p):
    book_text=" ".join(" ".join(t.split()) for t in f.text.values())
    cid=f.span[p][0]
    for n in range(9,19):
        ph=f.phrase(p,n); w=words(ph)
        if len(w)<n and n>9: break
        if book_text.count(ph)==1 and "\n" not in f.text[cid][f.span[p][1]:f.span[min(p+n-1,len(f.W)-1)][2]]: return ph
    return None
out=[]; changed=[]; last=-1
for ai,a in enumerate(anchors):
    r=rows.get(a["bekker"]); at=a["at"]; why="kept"
    if ai==0: pass          # the work's first tick stays at the opening words
    elif r and r.get("class")=="differs" and not r.get("low_support") and r.get("order_ok") and r.get("pos") is not None:
        f=fr(r["book"]); ph=unique_phrase(f,r["pos"])
        if ph:
            q=f.find(ph,0,len(f.W))
            if q==r["pos"] and q>last: at=ph; why="moved"
            else: why="kept (new phrase did not re-locate in order)"
        else: why="kept (no unique phrase)"
    elif r and r.get("class")=="differs": why="kept (low support)" if r.get("low_support") else "kept"
    # keep order check against the final phrase positions
    f=fr(r["book"]) if r and "book" in r else None
    if f:
        q=f.find(at,0,len(f.W))
        if why=="moved" and q<=last: at=a["at"]; why="kept (order)"; q=f.find(at,0,len(f.W))
        if q>=0: last=q
    out.append((a["bekker"],at)); 
    if why=="moved": changed.append((a["bekker"],a["at"],at,r["delta"],"moved"+(" (new phrase sits in chunk "+r["prop_in_col"]+", not the line's own column)" if r["prop_in_col"]!=r["col"] else "")))
    elif r and r.get("class")=="differs": changed.append((a["bekker"],a["at"],"",r.get("delta"),why))
def q(s): return '"'+s.replace("\\","\\\\").replace('"','\\"')+'"'
with open(f"proposed-anchors-{work}-{trans}.yaml","w",encoding="utf-8") as fh:
    fh.write("# Proposed by level-columns/audit/make_anchors.py from the word links; NOT applied. 'at' is where the BULK of the Bekker line's English sits.\n")
    for b,at in out: fh.write(f'- bekker: "{b}"\n  at: {q(at)}\n')
with open(f"proposed-anchors-{work}-{trans}.tsv","w",encoding="utf-8") as fh:
    fh.write("bekker\tcurrent_at\tproposed_at\tdelta_words\tnote\n")
    for b,c,n,d,g in changed: fh.write(f"{b}\t{c}\t{n}\t{d}\t{g}\n")
print(work,trans,"anchors",len(out),"moved",sum(1 for c in changed if c[2]),"differs-but-kept",sum(1 for c in changed if not c[2]))
