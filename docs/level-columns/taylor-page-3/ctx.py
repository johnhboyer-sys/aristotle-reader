"""Add 3 Greek lines before and after each case (`before`/`after`: [{n,t}]) to `const D` in index.html,
read from build/dist/<work>/book-*.json (the same lines build.py's prev/next came from; 84 of 86 match
them exactly, the other 2 had an empty `next` at a chapter end). Changes the page markup to show them.
Idempotent. Leaves every other field of D untouched; fails loudly if id/seg/one/greek change. Then run lookup.apply()."""
import json,re,glob,os
HERE=os.path.dirname(os.path.abspath(__file__))+"/"
DIST="/Users/johnboyer/Developer/aristotle-reader/build/dist/"
N=3
_c={}
def lines(w):
    if w not in _c:
        out=[]
        for p in sorted(glob.glob(DIST+w+"/book-*.json")):
            for s in json.load(open(p))["segments"]:
                for l in s["greek"]: out.append((s["column"],l["n"],l["text"]))
        _c[w]=out
    return _c[w]
def lab(col0,r):
    return str(r[1]) if r[0]==col0 else r[0]+str(r[1])
def context(d):
    w=d["id"].split("-")[0]; w={"ENross":"EN","ENostwald":"EN"}.get(w,w); ln=d["id"].split("-",1)[1]
    L=lines(w); ix=[i for i,x in enumerate(L) if x[0]+str(x[1])==ln and x[2]==d["greek"]]
    assert len(ix)==1,("case line not found once in dist",d["id"],len(ix))
    i=ix[0]; col=L[i][0]
    f=lambda r:{"n":lab(col,r),"t":r[2]}
    return [f(r) for r in L[max(0,i-N):i]],[f(r) for r in L[i+1:i+1+N]],str(L[i][1])
CSS="""/*CTX-CSS*/
.ctxl{display:flex;gap:8px;align-items:baseline;margin:0}
.ctxl .ln{flex:none;width:3.6em;text-align:right;font:11px/1 sans-serif;color:var(--mut);opacity:.8;font-variant-numeric:tabular-nums}
.ctxl .lt{flex:1;min-width:0}
.ctxl.gr{margin:3px 0}.ctxl.gr .ln{color:var(--ink);opacity:1;font-weight:600}
/*CTX-CSS-END*/
"""
JS="""/*CTX-JS*/
const gl = (n, t, cls) => `<p class="ctxl ${cls}"><span class="ln">${esc(n)}</span><span class="lt">${gk(t)}</span></p>`;
/*CTX-JS-END*/
"""
def apply():
    path=HERE+"index.html"; s=open(path,encoding="utf-8").read()
    m=re.search(r"const D = (\[.*?\]);\n",s,re.S); D=json.loads(m.group(1)); old=json.loads(json.dumps(D))
    for d in D:
        d["before"],d["after"],own=context(d); d["ln"]=own
    for a,b in zip(D,old):
        for k in b: assert a[k]==b[k],("changed",a["id"],k)
        assert [x.get("m") for x in a["seg"]]==[x.get("m") for x in b["seg"]]
    s=s[:m.start()]+"const D = "+json.dumps(D,ensure_ascii=False)+";\n"+s[m.end():]
    for a,b in (("/*CTX-CSS*/","/*CTX-CSS-END*/"),("/*CTX-JS*/","/*CTX-JS-END*/")): s=re.sub(re.escape(a)+".*?"+re.escape(b)+r"\n?","",s,flags=re.S)
    s=s.replace("</style>",CSS+"</style>",1)
    s=s.replace("const cs = document.getElementById('cs');",JS+"const cs = document.getElementById('cs');",1)
    new="${c.before.map(x => gl(x.n, x.t, 'ctx')).join('')}${gl(c.ln, c.greek, 'gr')}${c.after.map(x => gl(x.n, x.t, 'ctx')).join('')}"
    s,k=re.subn(r'<p class="ctx">\$\{(?:esc|gk)\(c\.prev\)\}</p><p class="gr">\$\{(?:esc|gk)\(c\.greek\)\}</p><p class="ctx">\$\{(?:esc|gk)\(c\.next\)\}</p>',lambda _:new,s) 
    if not k:
        assert new in s,"render line not found"
    open(path,"w",encoding="utf-8").write(s)
    return len(D)
if __name__=="__main__":
    print("cases",apply())
