import sys,json,re,random,collections
sys.path.insert(0,"/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit/linestart2")
sys.path.insert(0,"/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/docs/level-columns/audit")
import collect, yaml_lite, collect2
BASE="/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space/"
LC=BASE+"docs/level-columns/"
DIST="/Users/johnboyer/Developer/aristotle-reader/build/dist/"
rnd=random.Random(20261208)
cases=collect.all_cases()
def typ(c):
    d=abs(c["new"]-c["cur"])
    if c["first"]: return "colstart" if d>2 else None
    if c["flag"]: return "reorder" if d>2 else None
    s=c["sup"]
    if s and (s[0]<=2 or s[0]/max(1,s[1])<0.5): return "sparse" if d>2 else None
    if c["spill"] and abs(c["new"]-c["old"])>2: return "spill"
    return "plain" if d>2 else None
def usable(c,a,b):
    lo,hi=min(a,b),max(a,b); W=c["win"].W
    if hi-lo>55 or not c["prev"] or not c["greek"]: return False
    return True
for c in cases: c["type"]=typ(c)
SPEC=["Cat/Edghill","Int/Edghill","APr/Jenkinson","APo/Mure","Top/Owen","SE/Owen","NE/Peters","NE/Peters","Poet/Butcher","Poet/Butcher"]
TYPES=["plain","spill","reorder","colstart","sparse"]
chosen=[]; used=set()
for T in TYPES:
    pool=collections.defaultdict(list)
    for c in cases:
        if c["type"]!=T: continue
        a,b=(c["old"],c["new"]) if T=="spill" else (c["new"],c["cur"])
        if usable(c,a,b): pool[c["label"]].append(c)
    for v in pool.values(): rnd.shuffle(v)
    picked=[]; cols=set()
    want=collections.Counter(SPEC)
    for lab,n in want.items():
        got=0
        for c in pool[lab]:
            if got>=n: break
            if (c["label"],c["col"]) in cols: continue
            picked.append(c); cols.add((c["label"],c["col"])); got+=1
    # fill shortfall from other sources
    short=10-len(picked)
    if short>0:
        rest=[c for v in pool.values() for c in v if c not in picked]; rnd.shuffle(rest)
        for c in rest:
            if short<=0: break
            if (c["label"],c["col"]) in cols: continue
            picked.append(c); cols.add((c["label"],c["col"])); short-=1
    for c in picked: c["T"]=T
    chosen+=picked
print("linked cases",len(chosen),collections.Counter((c["T"],c["label"]) for c in chosen))
# ---- check cases (no word links): one current marker
NOLINK=[("Phys","phys-hardie","Phys/Hardie","natural philosophy",2),("DA","da-smith","DA/Smith","natural philosophy",2),
 ("PA","pa-ogle","PA/Ogle","natural philosophy",2),("GA","ga-platt","GA/Platt","natural philosophy",2),
 ("Cael","cael-stocks","Cael/Stocks","natural philosophy",2),("Mete","mete-webster","Mete/Webster","natural philosophy",2),
 ("Meta","meta-ross","Meta/Ross","metaphysics",3),("Pol","pol-jowett","Pol/Jowett","politics",3)]
def norm(t): return " ".join(t.split())
checks=[]
for work,src,label,genre,n in NOLINK:
    ap_=BASE+"sources/"+src+"/anchors.yaml"
    anchors=yaml_lite.load_anchors(ap_)
    if not anchors: anchors=json.load(open(ap_))
    anchors=[a for a in anchors if re.match(r"\d+[ab]\d+$",a["bekker"]) and not re.search(r"[ab]1$",a["bekker"])]
    rnd.shuffle(anchors); got=0; cols=set()
    books={}
    for a in anchors:
        if got>=n: break
        m=re.match(r"(\d+[ab])(\d+)$",a["bekker"]); col,ln=m.group(1),int(m.group(2))
        if col in cols: continue
        import glob
        for p in sorted(glob.glob(DIST+work+"/book-*.json")):
            if p not in books: books[p]=json.load(open(p))
            segs=[s for s in books[p]["segments"] if s["column"]==col]
            if not segs: continue
            s=segs[0]; eng=s["english"]["text"] if isinstance(s.get("english"),dict) else ""
            eng=re.sub(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]","",eng)
            toks=[(mm.start(),mm.group()) for mm in re.finditer(r"\S+",eng)]
            ap=norm(a["at"]).split()
            idx=[i for i in range(len(toks)-len(ap)+1) if [t for _,t in toks[i:i+len(ap)]]==ap]
            gl=s["greek"]; gi=[k for k,l in enumerate(gl) if l["n"]==ln]
            if len(idx)!=1 or not gi: continue
            i=idx[0]; k=gi[0]
            if k==0 or k+1>=len(gl): continue
            st=max(0,i-45); en=min(len(toks),i+55)
            t1=eng[toks[st][0]:toks[i][0]]; t2=eng[toks[i][0]:(toks[en][0] if en<len(toks) else len(eng))]
            checks.append(dict(id=f"{work}-{a['bekker']}",label=label,genre=genre,col=col,greek=gl[k]["text"],prev=gl[k-1]["text"],next=gl[k+1]["text"],
                seg=[{"t":" ".join(t1.split())+" "},{"m":"A"},{"t":" ".join(t2.split())+" "}],one=True)); cols.add(col); got+=1; break
print("check cases",len(checks),collections.Counter(c["label"] for c in checks))
# ---- build page data
D=[];key={}
for c in chosen:
    T=c["T"]; a,b=(c["old"],c["new"]) if T=="spill" else (c["new"],c["cur"])
    ml=rnd.choice("AB"); ol="B" if ml=="A" else "A"
    mk=sorted([(a,ml if T!="spill" else ml),(b,ol)])
    # a = refined method (or unrefined for spill: new is refined) -> resolve letters explicitly
    refined,other=(c["new"],c["old"] if T=="spill" else c["cur"])
    mk=sorted([(refined,ml),(other,ol)]); (p1,l1),(p2,l2)=mk
    W=c["win"]; lo,hi=p1,p2
    st=max(0,lo-45); en=min(len(W.W),hi+55)
    seg=[{"t":W.txt(st,p1)+" "},{"m":l1},{"t":W.txt(p1,p2)+" "},{"m":l2},{"t":W.txt(p2,en)+" "}]
    seg=[s for s in seg if s.get("m") or s["t"].strip()]
    D.append(dict(id=c["id"],tr=c["label"],greek=c["greek"],prev=c["prev"],next=c["next"],seg=seg,_T=T,_g=c["genre"]))
    key[c["id"]]=dict(type=T,genre=c["genre"],translation=c["label"],method=ml,other=("unrefined line-start" if T=="spill" else "current tick"),
                      flags=c["flag"],refined_word=W.W[c["new"]],other_word=W.W[other])
for c in checks:
    D.append(dict(id=c["id"],tr=c["label"],greek=c["greek"],prev=c["prev"],next=c["next"],seg=c["seg"],one=True,_T="check",_g=c["genre"]))
    key[c["id"]]=dict(type="check",genre=c["genre"],translation=c["label"],current="A")
# interleave types
byT=collections.defaultdict(list)
for d in D: byT[d["_T"]].append(d)
for v in byT.values(): rnd.shuffle(v)
out=[]; last=None
while any(byT.values()):
    ts=[t for t in byT if byT[t]]; ts.sort(key=lambda t:(-len(byT[t]),rnd.random()))
    t=next((x for x in ts if x!=last),ts[0]); out.append(byT[t].pop()); last=t
D=out
# ---- appended cases: NE/Ross and NE/Ostwald (own seed; leaves the RNG path above untouched)
rnd2=random.Random(20261209)
ncases=collect2.cases()
for c in ncases: c["type"]=typ(c)
NEWSPEC={"NE/Ross":2,"NE/Ostwald":2}
newchosen=[]
for T in TYPES:
    for lab,n in NEWSPEC.items():
        pool=[]
        for c in ncases:
            if c["type"]!=T or c["label"]!=lab: continue
            a,b=(c["old"],c["new"]) if T=="spill" else (c["new"],c["cur"])
            if usable(c,a,b): pool.append(c)
        rnd2.shuffle(pool); cols=set(); got=0
        for c in pool:
            if got>=n: break
            if c["col"] in cols: continue
            cols.add(c["col"]); c["T"]=T; newchosen.append(c); got+=1
nD=[]
for c in newchosen:
    T=c["T"]; ml=rnd2.choice("AB"); ol="B" if ml=="A" else "A"
    refined,other=c["new"],(c["old"] if T=="spill" else c["cur"])
    (p1,l1),(p2,l2)=sorted([(refined,ml),(other,ol)]); W=c["win"]
    st=max(0,p1-45); en=min(len(W.W),p2+55)
    seg=[{"t":W.txt(st,p1)+" "},{"m":l1},{"t":W.txt(p1,p2)+" "},{"m":l2},{"t":W.txt(p2,en)+" "}]
    seg=[s_ for s_ in seg if s_.get("m") or s_["t"].strip()]
    nD.append(dict(id=c["id"],tr=c["label"],greek=c["greek"],prev=c["prev"],next=c["next"],seg=seg,_T=T,_g=c["genre"]))
    key[c["id"]]=dict(type=T,genre="ethics",translation=c["label"],method=ml,other=("unrefined line-start" if T=="spill" else "current tick"),
                      flags=c["flag"],refined_word=W.W[refined],other_word=W.W[other])
byT=collections.defaultdict(list)
for d in nD: byT[d["_T"]].append(d)
for v in byT.values(): rnd2.shuffle(v)
last=None
while any(byT.values()):
    ts=[t_ for t_ in byT if byT[t_]]; ts.sort(key=lambda t_:(-len(byT[t_]),rnd2.random()))
    t_=next((x for x in ts if x!=last),ts[0]); D.append(byT[t_].pop()); last=t_
for d in D: d.pop("_T",None); d.pop("_g",None)
# ---- the first 68 must match v1 exactly: ids, order, letters
V1=json.loads(re.search(r"const D = (\[.*?\]);\n",open(LC+"taylor-page-3/index.v1.html").read(),re.S).group(1))
K1=json.load(open(LC+"taylor-page-3/answer-key.v1.json"))
assert [d["id"] for d in D[:len(V1)]]==[d["id"] for d in V1], "existing ids/order changed"
mls=lambda d:[s_["m"] for s_ in d["seg"] if "m" in s_]
for a_,b_ in zip(D,V1):
    assert mls(a_)==mls(b_) and a_["greek"]==b_["greek"] and a_.get("one")==b_.get("one"), "letters changed "+a_["id"]
for k_,v_ in K1.items(): assert key[k_]==v_, "key changed "+k_
wc=lambda d:sum(len(s_["t"].split()) for s_ in d["seg"] if "t" in s_)
print("avg words v1 %.1f -> now %.1f"%(sum(map(wc,V1))/len(V1),sum(wc(d) for d in D[:len(V1)])/len(V1)))
print("new ids",[d["id"] for d in D[len(V1):]])
t=open(LC+"taylor-page-2/index.html").read()
t=re.sub(r"const D = \[.*?\];\n","const D = "+json.dumps(D,ensure_ascii=False).replace("\\","\\\\")+";\n",t,count=1,flags=re.S)
t=t.replace("taylor2/","round3/").replace("<title>Taylor ticks — round 2</title>","<title>Bekker ticks — round 3</title>").replace("<h1>Taylor ticks — round 2</h1>","<h1>Bekker ticks — round 3</h1>")
t=t.replace('<div class="key">${esc(c.id)}</div>','<div class="key">${esc(c.id)}</div><div class="tr">${esc(c.tr)}</div>')
t=t.replace('<div class="opts"><button class="opt" type="button" data-k="A" aria-pressed="false">A</button><button class="opt" type="button" data-k="B" aria-pressed="false">B</button><button class="opt" type="button" data-k="both" aria-pressed="false">Both fine</button>',
 '<div class="opts"><button class="opt" type="button" data-k="A" aria-pressed="false">A</button>${c.one ? \'\' : \'<button class="opt" type="button" data-k="B" aria-pressed="false">B</button><button class="opt" type="button" data-k="both" aria-pressed="false">Both fine</button>\'}')
t=t.replace(".key{",".tr{font:12px/1.2 sans-serif;color:#777;margin:-4px 0 8px}\n.key{",1)
assert "c.one" in t and "round3/" in t and 'class="tr"' in t
open(LC+"taylor-page-3/index.html","w").write(t)
json.dump(dict(sorted(key.items())),open(LC+"taylor-page-3/answer-key.json","w"),ensure_ascii=False,indent=1)
C=collections.Counter((v["type"],v["genre"],v["translation"]) for v in key.values())
for k in sorted(C): print(k,C[k])
print("total",len(D))

import ctx; print("context cases:",ctx.apply())  # 3 Greek lines each side
import lookup; print("lookup:",lookup.apply())  # adds tap-to-look-up (LX); leaves D untouched
