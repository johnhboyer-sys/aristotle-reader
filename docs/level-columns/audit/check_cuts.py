"""Compare each cut's English words with the current English source, per work/translation/book."""
import sys, json; sys.path.insert(0,'.')
from common import *
SRC = {("Cat","edghill"):"cat-edghill",("Cat","taylor"):"cat-taylor",("Cat","owen"):"cat-owen",
       ("Int","edghill"):"int-edghill",("Int","taylor"):"int-taylor",("Int","owen"):"int-owen",
       ("APr","jenkinson"):"apr-jenkinson",("APr","owen"):"apr-owen",
       ("APo","mure"):"apo-mure",("APo","bouchier"):"apo-bouchier",("APo","owen"):"apo-owen"}
def src_words(d, book):
    t = source_text(d, book)
    t = re.sub(r"\[\^[^\]]+\]", " ", t)
    lines=[l for l in t.split("\n") if not re.match(r"\s*(Part \d+|Translated by.*|</?(HTML|BODY)>)\s*$", l, re.I) and not re.match(r"</?(HTML|BODY)", l)]
    return words("\n".join(lines))
def main():
    idx=index(); out={}
    for (w,t),d in SRC.items():
        cols=[c for c in idx["chunks"] if c["work"]==w]
        books=sorted({c["book"] for c in cols})
        tot_cut=tot_src=same=0; diffs=[]
        for b in books:
            sw=src_words(d,b); cw=[]
            for c in [c for c in cols if c["book"]==b]:
                cw+=cut(c["id"])["english"][t]["words"]
            sm=difflib.SequenceMatcher(None,sw,cw,autojunk=False)
            for tag,i1,i2,j1,j2 in sm.get_opcodes():
                if tag=="equal": same+=i2-i1
                else: diffs.append((b,tag,i1,sw[i1:i2][:8],cw[j1:j2][:8],i2-i1,j2-j1))
            tot_cut+=len(cw); tot_src+=len(sw)
        out[f"{w}/{t}"]={"src_words":tot_src,"cut_words":tot_cut,"equal":same,"n_diffs":len(diffs),"diffs":diffs[:40]}
        print(w,t,"src",tot_src,"cut",tot_cut,"equal",same,"diff-blocks",len(diffs))
        for x in diffs[:12]: print("   ",x)
    json.dump(out,open("cut_vs_source.json","w"),ensure_ascii=False,indent=1)
main()
