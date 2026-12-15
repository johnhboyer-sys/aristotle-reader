"""Embed `const LX` (tap-to-look-up data for every Greek token) into index.html.
Data: build/dist/<work>/analyses.json (per-work Morpheus parses, the reader's
word-popup source), build/dist/lsj-heads.json (Unicode headwords), build/dist/lsj/*.json
(fallback gloss from LSJ's first italic sense). Idempotent. Leaves `const D` untouched."""
import json,re,sys,unicodedata,collections,os
HERE=os.path.dirname(os.path.abspath(__file__))+"/"
DIST="/Users/johnboyer/Developer/aristotle-reader/build/dist/"
WORK={"ENross":"EN","ENostwald":"EN"}
TOK=re.compile(r"[\u0300-\u0386\u0388-\u03ff\u1f00-\u1fbc\u1fbe-\u1fff]+['\u2019\u02bc\u1fbd]?")  # keep in step with GW in the page script
L=dict(zip("αβγδεζηθικλμνξοπρστυφχψω","abgdezhqiklmncoprstufxyw"))
def beta(w):
    out=[]
    for ch in unicodedata.normalize("NFD",w.lower()):
        if ch in L: out.append(L[ch])
        elif ch=="ς": out.append("s")
        elif ch=="\u0313": out.append(")")
        elif ch=="\u0314": out.append("(")
        elif ch=="\u0301": out.append("/")
        elif ch=="\u0300": out.append("\\")
        elif ch=="\u0342": out.append("=")
        elif ch=="\u0345": out.append("|")
        elif ch=="\u0308": out.append("+")
        elif ch in "'": out.append("'")
        else: return None
    # order after each letter: breathing, accent, iota subscript (Morpheus order)
    s="".join(out); res=[]
    for m in re.finditer(r"[a-z][^a-z]*|'",s):
        t=m.group()
        if t=="'": res.append(t); continue
        d=t[1:]; o="".join(c for c in d if c in "()+")+"".join(c for c in d if c in "/\\=")+"".join(c for c in d if c=="|")+"".join(c for c in d if c not in "()+/\\=|")
        res.append(t[0]+o)
    return "".join(res)
def variants(b):
    yield b
    yield b.replace("\\","/")
    yield b.replace("\\","/").rstrip("'")+"'" if "'" in b else b
    yield re.sub(r"[/=\\]$","",b) if False else b
heads=json.load(open(DIST+"lsj-heads.json"))
an={}
def A(w):
    if w not in an: an[w]=json.load(open(DIST+w+"/analyses.json"))
    return an[w]
lsjs={}
def lsj(k):
    m=re.search(r"[a-z]",k.replace("*","")); l=m.group() if m else "_"
    if l not in lsjs:
        p=DIST+"lsj/%s.json"%l; lsjs[l]=json.load(open(p)) if os.path.exists(p) else {}
    return lsjs[l].get(k)
def trim(g,n=15):
    w=g.split(); return g if len(w)<=n else " ".join(w[:n])+"…"
def lsjgloss(k):
    e=lsj(k)
    if not e: return ""
    m=re.search(r"<i>([^<]+?)</i>",e["html"])
    return re.sub(r"[,;:\s]+$","",m.group(1)) if m else ""
R={v:k for k,v in L.items()}; R["v"]="ϝ"
MK={")":"\u0313","(":"\u0314","/":"\u0301","\\":"\u0300","=":"\u0342","|":"\u0345","+":"\u0308"}
def unbeta(b):
    b=re.sub(r"[0-9\-]","",b); out=[]; i=0
    while i<len(b):
        cap=b[i]=="*"
        if cap: i+=1
        d=""
        while cap and i<len(b) and b[i] in MK: d+=MK[b[i]]; i+=1
        if i>=len(b): break
        ch=R.get(b[i],b[i]); i+=1
        while i<len(b) and b[i] in MK: d+=MK[b[i]]; i+=1
        if cap: ch=ch.upper()
        elif ch=="σ" and not (i<len(b) and b[i] in R): ch="ς"
        out.append(ch+d)
    return unicodedata.normalize("NFC","".join(out))
def head(k,lemma):
    from_h=heads.get(k,{}).get("head")
    if from_h: return from_h
    if "-" in lemma:
        a,b=lemma.split("-",1); a=re.sub(r"[()/\\=|+]","",a); b=re.sub(r"[()]","",b)
        ua,ub=unbeta(a),unbeta(b)
        if ub and ua and ub[0] in "αεηιουωἀἐἠἰὀὐὠἁἑἡἱὁὑὡ" and ua[-1] in "αεηιοω": ua=ua[:-1]
        return ua+ub
    return unbeta(lemma)
def main():
    path=HERE+"index.html"; s=open(path,encoding="utf-8").read()
    s=re.sub(r"const LX = .*?;\n(?=/\*GW-JS\*/)", "", s, flags=re.S)
    D=json.loads(re.search(r"const D = (\[.*?\]);\n",s,re.S).group(1))
    LX={}; tot=hit=0; miss=collections.Counter()
    for d in D:
        w0=d["id"].split("-")[0]; w=WORK.get(w0,w0)
        for f in ("greek","prev","next","before","after"):
            for t in TOK.findall(d[f] if isinstance(d[f],str) else " ".join(x["t"] for x in d[f])):
                t=t.replace("\u2019","'").replace("\u02bc","'").replace("\u1fbd","'")
                if t in LX: continue
                tot+=1; ents=None
                if len(t)==1 and t.isupper(): LX[t]=[]; miss[t]+=1; continue   # letter numerals
                b=beta(t)
                def cands(b):
                    if not b: return
                    b2=b.replace("\\","/"); yield b; yield b2
                    ac=[m.start() for m in re.finditer(r"[/=]",b2)]
                    if len(ac)>1: yield b2[:ac[-1]]+b2[ac[-1]+1:]   # enclitic accent: drop the last
                    if b2.endswith("/"): yield b2[:-1]               # final acute for grave/sentence-end
                for v in cands(b):
                    if v and v in A(w): ents=A(w)[v]; break
                if not ents:
                    for ow in ("Meta","Phys","EN","Top","Pol"):  # other works' parses of the same form
                        if v and v in A(ow): ents=A(ow)[v]; break
                if not ents: LX[t]=[]; miss[t]+=1; continue
                if t[0].isupper() and not any(e["lemma"].startswith("*") for e in ents):
                    ents=[e for e in ents if "doric aeolic" not in e["parse"]]   # Morpheus junk for proper names
                    if not ents: LX[t]=[]; miss[t]+=1; continue
                by={}   # headword -> [parses, gloss]; at most 3 headwords, 2 parses each
                for e in ents:
                    g=e.get("gloss") or (lsjgloss(e["lsj"][0]) if e.get("lsj") else "")
                    h=head(e["lsj"][0] if e.get("lsj") else "",e["lemma"])
                    r=by.setdefault(h,[[],""])
                    if e["parse"] not in r[0]: r[0].append(e["parse"])
                    if g and not r[1]: r[1]=trim(g)
                rows=[[h,"; ".join(r[0][:2]),r[1]] for h,r in list(by.items())[:3]]
                LX[t]=rows; hit+=1
    return s,LX,tot,hit,miss
CSS = """/*GW-CSS*/
.gw{cursor:pointer;border-radius:3px;padding:4px 3px;margin:0 -3px;-webkit-tap-highlight-color:transparent}
.case .gr{line-height:1.55}.case .ctx{line-height:1.65}
.gw:hover,.gw.on{background:var(--line)}
.gw:focus-visible{outline:2px solid var(--red);outline-offset:0}
.pop{position:absolute;z-index:5;width:min(300px,calc(100vw - 16px));background:var(--card);color:var(--ink);border:1px solid var(--mut);border-radius:10px;padding:10px 12px;box-shadow:0 6px 22px #0004;font:15px/1.35 sans-serif}
.pop .g{font:20px/1.2 "Gentium Book Plus",Georgia,serif}
.pop .e+.e{margin-top:8px;padding-top:8px;border-top:1px solid var(--line)}
.pop .p{color:var(--mut);font-size:13px}.pop .n{color:var(--mut)}
/*GW-CSS-END*/
"""
JS = r"""/*GW-JS*/
const GW = /[̀-ΆΈ-Ͽἀ-ᾼι-῿]+['’ʼ᾽]?/g;
const gk = t => { let o = '', at = 0; for (const m of t.matchAll(GW)) { o += esc(t.slice(at, m.index)) + `<span class="gw" role="button" tabindex="0" data-f="${esc(m[0].replace(/[’ʼ᾽]/, "'"))}">${esc(m[0])}</span>`; at = m.index + m[0].length; } return o + esc(t.slice(at)); };
/*GW-JS-END*/
"""
JS2 = r"""/*GW-POP*/
{
  let pop = null, cur = null;
  const close = (back) => { if (pop) pop.remove(); pop = null; if (cur) { cur.classList.remove('on'); if (back) cur.focus(); } cur = null; };
  const open = el => {
    if (cur === el) return close();
    close();
    const rows = LX[el.dataset.f] || [];
    pop = document.createElement('div'); pop.className = 'pop'; pop.setAttribute('role', 'dialog');
    pop.innerHTML = rows.length
      ? rows.map(r => `<div class="e"><div class="g">${esc(r[0])}</div>${r[1] ? `<div class="p">${esc(r[1])}</div>` : ''}${r[2] ? `<div>${esc(r[2])}</div>` : ''}</div>`).join('')
      : `<div class="g">${esc(el.dataset.f)}</div><div class="n">no entry</div>`;
    document.body.appendChild(pop); cur = el; el.classList.add('on');
    const r = el.getBoundingClientRect(), sx = scrollX, sy = scrollY, w = pop.offsetWidth, h = pop.offsetHeight;
    const left = Math.max(8, Math.min(r.left + r.width / 2 - w / 2, innerWidth - w - 8));
    const below = r.bottom + 6 + h <= innerHeight || r.top - 6 - h < 0;
    pop.style.left = (left + sx) + 'px'; pop.style.top = ((below ? r.bottom + 6 : r.top - 6 - h) + sy) + 'px';
  };
  cs.addEventListener('click', e => { const g = e.target.closest('.gw'); if (g) open(g); });
  cs.addEventListener('keydown', e => { const g = e.target.closest?.('.gw'); if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); open(g); } });
  document.addEventListener('click', e => { if (pop && !e.target.closest('.gw') && !e.target.closest('.pop')) close(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && pop) close(true); });
}
/*GW-POP-END*/
"""
def cut(s,a,b):
    return re.sub(re.escape(a)+".*?"+re.escape(b)+r"\n?","",s,flags=re.S)
def apply():
    s,LX,tot,hit,miss=main()
    s=cut(s,"/*GW-CSS*/","/*GW-CSS-END*/"); s=cut(s,"/*GW-JS*/","/*GW-JS-END*/"); s=cut(s,"/*GW-POP*/","/*GW-POP-END*/")
    s=s.replace("</style>",CSS+"</style>",1)
    lx="const LX = "+json.dumps(LX,ensure_ascii=False,separators=(",",":"))+";\n"
    s=s.replace("const cs = document.getElementById('cs');",lx+JS+"const cs = document.getElementById('cs');",1)
    for f in ("prev","greek","next"):
        s=s.replace("${esc(c.%s)}"%f,"${gk(c.%s)}"%f)
    s=s.replace("cnt();\n}\n</script>","cnt();\n"+JS2+"}\n</script>",1)
    assert s.count("/*GW-POP*/")==1 and s.count("const LX =")==1
    open(HERE+"index.html","w",encoding="utf-8").write(s)
    return tot,hit
if __name__=="__main__":
    tot,hit=apply(); print("tokens",tot,"with entry",hit,"%.1f%%"%(100*hit/tot))
