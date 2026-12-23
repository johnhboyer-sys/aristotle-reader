"""Input for OCR-overlay-proof: for each page of the print a scan with everything but the text painted
white, and a lines file: where the archive's OCR put each letter, and the site's text for that line.
python3 -I prep.py WORK CHOCR.gz OUT
OUT/site   the site's text, to be checked       OUT/learn  the readings confirmed against the print, to learn the type from"""
import sys,json,re,gzip,html,difflib,os,statistics as st,unicodedata
from PIL import Image,ImageDraw
S,CH,OUT=sys.argv[1:4]; L=lambda f:json.load(open(f'{S}/{f}.json'))
P,FO=L('pairs'),L('found'); T={b['book']:b['text'] for b in L('site')}; body={}
NOTES={(235,37),(255,36)}      # two lines of footnote that had been taken for text
for p in P:
  if (p['page'],p['line']) not in NOTES: body.setdefault(p['page'],{}).setdefault(p['line'],p)
# last lines that hold only the end of a broken word (faces. able. ment. parent. sation.)
for pg,l in((198,35),(211,35),(226,26),(242,8),(283,5)): body[pg][l]=None
OL=dict(L('lines'))
# 1. the archive's letters: page -> [[x0,y0,x1,y1,char] ...] a word
W={}; pg=None
for ln in gzip.open(CH,'rt',encoding='utf-8'):
    m=re.search(r'class="ocr_page" id="page_(\d+)" title="[^"]*?bbox (\d+) (\d+) (\d+) (\d+)',ln.replace('&quot;',''))
    if m: pg=int(m[1]); keep=198<=pg<=285; W[pg]=[] if keep else None; size=(int(m[4]),int(m[5])); continue
    if pg is None or W.get(pg) is None: continue
    if 'ocrx_word' in ln: W[pg].append([])
    m=re.search(r'x_bboxes (\d+) (\d+) (\d+) (\d+)[^>]*>(.*?)</span>',ln)
    if m and W[pg]: W[pg][-1].append([*map(int,m.groups()[:4]),html.unescape(m[5])])
for d in('site','learn'): os.makedirs(f'{OUT}/{d}',exist_ok=True)
# 2. the site's text with the confirmed corrections in place: (offset, length, new) in each book
key=lambda s:s.replace('—','-').replace('’',"'").replace('‘',"'")
fix={1:[],2:[],3:[]}; doubt=set(); pi={}
for i,p in enumerate(P): pi.setdefault((p['page'],p['line']),i)
for f in FO:
    if f['kind']=='italic': continue
    if f['kind']!='dash': doubt|={(f['page'],f['L']),(f['page'],f['L']+1)}; continue
    i=pi.get((f['page'],f['L'])); b=P[i]['book']; a0=max(0,P[i]['s']-60); m=re.compile(r'\s*'.join(map(re.escape,f['site'].split()))).search(T[b],a0); c=m.start() if m else -1
    if c<0: doubt|={(f['page'],f['L'])}; print('dash not placed',f); continue
    sm=difflib.SequenceMatcher(None,m[0],f['print'],autojunk=False)
    for op,i1,i2,j1,j2 in sm.get_opcodes():
        if op!='equal': fix[b].append((c+i1,i2-i1,f['print'][j1:j2]))
def curly(t):
    t=re.sub(r"(^|[\s(\-—])'(?!tis)",r'\1‘',t); return t.replace("'",'’')
norm=lambda c:unicodedata.normalize('NFD',c)[0].lower()
stat=dict(lines=0,split=0,masked=0); rep=[]
order=sorted(body); pos={}
for pg in order:
    im=Image.open(f'{S}/img/n{pg}.jpg').convert('L'); assert abs(im.width-size[0])<400,(im.size,size)
    # the text column's edges on this page, from its full lines
    ls=[(l,OL[pg][l][1]) for l in sorted(body[pg])]; full=[l for l,b in ls if b[2]-b[0]>1500]
    xs=[]; xe=[]
    for l in full:
        w=[x for x in OL[pg][l][3]]; big=[x[1] for x in w if len(re.sub(r'\W','',x[0]))>2 and not re.search(r'\d',x[0])]
        if big: xs.append(big[0][0]); xe.append(big[-1][2])
    # the page may lie askew: each edge is a sloping line
    ys=[(OL[pg][l][1][1]+OL[pg][l][1][3])/2 for l in full if [1 for x in OL[pg][l][3] if len(re.sub(r'\W','',x[0]))>2 and not re.search(r'\d',x[0])]]
    def edge(v,q):
        sl=st.median((v[j]-v[i])/(ys[j]-ys[i]) for i in range(len(v)) for j in range(i+1,len(v)) if ys[j]-ys[i]>600)
        res=sorted(v[i]-sl*ys[i] for i in range(len(v))); c=res[int(q*(len(res)-1))]; return lambda y:c+sl*y
    LE,RE=edge(xs,.25),edge(xe,.7)
    recs=[]
    for l,b in ls:
        ch=[]
        for w in W[pg]:
            if not w: continue
            y=(min(c[1] for c in w)+max(c[3] for c in w))/2; x=(w[0][0]+w[-1][2])/2
            if not(b[1]-4<=y<=b[3]+4) or not(b[0]-40<=x<=b[2]+40): continue
            left,right=LE(y),RE(y)
            if w[-1][2]<left+6 and w[0][0]<left-30 or w[0][0]>right+4 or len(w)<=2 and w[-1][2]>right+22 and w[0][0]>right-20: continue          # a number in the margin
            ch.append(w)
        ch.sort(key=lambda w:w[0][0]); recs.append((l,b,ch))
    pos[pg]=(im,LE,RE,recs)
# 3. where each print line ends in the site's text: letters against letters, a page at a time
for b in (1,2,3):
    pgs=[p for p in order if P[pi[(p,min(body[p]))]]['book']==b]; t=T[b]; spans=[]
    seq=[]; own=[]
    for pg in pgs:
        for r,(l,bb,ch) in enumerate(pos[pg][3]):
            for w in ch:
                for c in w:
                    for q in c[4]:
                        if q.isalnum(): seq.append(norm(q)); own.append((pg,r))
    ts=[(i,norm(c)) for i,c in enumerate(t) if c.isalnum()]
    # in windows: each page's letters against the stretch of text its lines were matched to
    line_at={}; seen={}
    for pg in pgs:
        ix=[i for i,o in enumerate(own) if o[0]==pg]; A=[seq[i] for i in ix]
        s0=max(0,P[pi[(pg,min(body[pg]))]]['s']-150); e0=max(p['e'] for p in P if p['page']==pg and p['book']==b)+150
        B=[(i,c) for i,c in ts if s0<=i<e0]
        sm=difflib.SequenceMatcher(None,A,[c for _,c in B],autojunk=False)
        for a,c,n in sm.get_matching_blocks():
            for k in range(n): line_at.setdefault(own[ix[a+k]],[]).append(B[c+k][0]); seen[(own[ix[a+k]],B[c+k][0])]=ix[a+k]
    keys=[(pg,r) for pg in pgs for r in range(len(pos[pg][3]))]; keys=[k for k in keys if line_at.get(k)]
    where={}
    for (kk,v) in seen: where[(kk,v)]=seen[(kk,v)]
    def rest(k,at,before=False):
        idx=[i for i,o in enumerate(own) if o==k]; j=where.get((k,at)); return [] if j is None else [i for i in idx if (i<j if before else i>j)]
    cut=[0]
    for k,n in zip(keys,keys[1:]):
        # the letter that parts the two lines best
        A,B=sorted(line_at[k]),sorted(line_at[n]); e=min(A,key=lambda c:(sum(x>c for x in A)+sum(x<=c for x in B),-c)); s=min([y for y in B if y>e] or [e+1])
        gap=t[e+1:s]; sp=[m.end() for m in re.finditer(r'\s',gap)]
        # letters the OCR read but could not match, after the one line's last match and before the other's first
        if len(sp)>1:
            nk=[x for x in rest(k,e)]; nn=[x for x in rest(n,s,True)]
            sp=[min(sp,key=lambda q:abs(sum(c.isalnum() for c in gap[:q])-len(nk))+abs(sum(c.isalnum() for c in gap[q:])-len(nn)))]
        # between the two letters: after the last space if there is one, else inside a word
        cut.append(e+1+sp[-1] if sp else s)
    cut.append(len(t))
    for k,s,e in zip(keys,cut,cut[1:]): pos[k[0]][3][k[1]]+=((b,s,e),)
def build(b,s,e,learned):
    t=T[b]; out=''; o=s
    for a,n,new in sorted(fix[b]) if learned else []:
        if s<=a<e or (n==0 and a==e): out+=t[o:a]+new; o=min(e,a+n) if a+n>e else a+n
    out+=t[o:e]; brk=e<len(t) and e>s and not t[e-1].isspace() and not t[e-1] in '-—' and not t[e].isspace()
    return re.sub(r'\s+',' ',out).strip()+('-' if brk else '')
for pg in order:
    im,LE,RE,recs=pos[pg]; clean=Image.new('L',im.size,255); L1=[];L2=[]
    for n,r in enumerate(recs):
        l,b,ch=r[:3]
        if len(r)<4 or not ch: rep.append((pg,l,'no letters or no text')); continue
        x0=min(w[0][0] for w in ch); x1=max(w[-1][2] for w in ch)
        read='';x=[]
        for k,w in enumerate(ch):
            if k: read+=' '; x.append([x[-1][1],w[0][0]])
            for c in w:
                q=unicodedata.normalize('NFC',c[4]); read+=q; x+=[[c[0],c[2]]]*len(q)
        book,s,e=r[3]; box=[x0,b[1],x1,b[3]]
        # keep only the ink between the column's edges
        left,right=LE((b[1]+b[3])/2),RE((b[1]+b[3])/2); ya,yb=max(0,b[1]-26),min(im.height,b[3]+26); xa,xb=int(min(x0,left)-10),int(max(x1,right)+10); xb=min(xb,int(right)+16)
        clean.paste(im.crop((xa,ya,xb,yb)),(xa,ya)); stat['lines']+=1
        site=build(book,s,e,False); good=build(book,s,e,True); stat['split']+=site.endswith('-')
        # f(page,line) of the working list is the line's name
        common=dict(id=f'L{l}',block='text',box=box,read=read,x=x)
        L1.append({**common,'text':curly(site),'use':False}); L2.append({**common,'text':curly(good),'use':(pg,l) not in doubt})
    for d,LL in(('site',L1),('learn',L2)):
        clean.save(f'{OUT}/{d}/n{pg}.png'); open(f'{OUT}/{d}/n{pg}.jsonl','w').write(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in LL))
import collections
print(stat,'left out',rep[:20])
bad=[(pg,x['id'],round(difflib.SequenceMatcher(None,x['read'],x['text'],autojunk=False).ratio(),2),x['read'],x['text']) for pg in order for x in map(json.loads,open(f'{OUT}/site/n{pg}.jsonl'))]
bad=sorted([b for b in bad if b[2]<.86],key=lambda b:b[2]); print('unlike',len(bad)); [print(*b) for b in bad[:45]]
