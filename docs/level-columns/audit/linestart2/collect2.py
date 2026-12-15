"""Cases for NE/Ross and NE/Ostwald (round 3 extension). Reuses collect.run_other; patches the cut and unit loaders at run time only."""
import sys,json,re
sys.path.insert(0,"/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart2")
import collect, common_o as co
T=co.TARGETS
T["EN-ross"]=dict(work="EN",trans="ross",slot="ross",cuts=co.HC/"ethics-ross-peters",outs=co.WH/"ethics/out",role="target",anchors="")
T["EN-ostwald"]=dict(work="EN",trans="ostwald",slot="third",cuts=co.WH/"cuts",outs=co.WH/"out",role="target",anchors="")
_cf,_lu=co.cut_files,co.load_units
def cut_files(t):
    if t["trans"]!="ostwald": return _cf(t)
    out=[]
    for p in t["cuts"].glob("en-1-*.json"):
        m=re.fullmatch(r"en-1-(\d+)",p.stem)
        if m: out.append((int(m.group(1)),p.stem,p))
    return [(s,p) for _,s,p in sorted(out)]
def load_units(t,stem,n):
    if t["trans"]!="ostwald": return _lu(t,stem,n)
    units,missing=[],[]
    for k in range(1,n+1):
        f=t["outs"]/f"{stem}-p{k}-claude-opus-5-5.json"
        if not f.exists(): missing.append(f.name); continue
        units+=json.load(open(f))["units"]
    return units,missing
co.cut_files,co.load_units=cut_files,load_units
def cases():
    out=[]
    for key,lab in (("EN-ross","NE/Ross"),("EN-ostwald","NE/Ostwald")):
        for c in collect.run_other(key,lab,"ethics"):
            c["id"]=("ENross-" if key=="EN-ross" else "ENostwald-")+c["bekker"]; out.append(c)
    return out
if __name__=="__main__":
    import collections
    cs=cases(); print(collections.Counter(c["label"] for c in cs))
