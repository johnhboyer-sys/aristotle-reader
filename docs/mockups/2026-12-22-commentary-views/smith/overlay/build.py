"""The review page: each correction with the line of print and the site's text laid over it.
python3 -I build.py WORK STRIPS OUT     (PIL needed; WORK and STRIPS stay out of the repository)"""
import sys,re,json,os,html,bisect,difflib
from PIL import Image
S,ST,OUT=sys.argv[1:4]; H=os.path.dirname(os.path.abspath(__file__)); L=lambda f:json.load(open(f'{S}/{f}.json'))
P,LN,IT,FO,CO,BK=L('pairs'),dict(L('lines')),L('italics'),L('found'),L('cols'),L('bek'); T={b['book']:b['text'] for b in L('site')}
os.makedirs(OUT,exist_ok=True); e=lambda s:html.escape(s,False); m=lambda s:f'<mark>{s}</mark>'; plain=lambda s:html.unescape(re.sub('<[^>]+>','',s))
# the hand lists and the Bekker counting are those of the first page
src=open(H+'/../build.py').read(); new=json.load(open(H+'/new.json')) if os.path.exists(H+'/new.json') else []
pi={}
for i,p in enumerate(P): pi.setdefault((p['page'],p['line']),i)
marks=sorted((pi[(p,l)],k) for k,p,l in BK); num=lambda k:re.match(r'(\d+[ab])(\d+)',k).groups()
exec(re.search(r'def bek\(.*?(?=\ne=)',src,re.S)[0])
for k in('PU','QU','WO','PA','VE','AC'): exec(re.search(rf'^{k}=\[.*?\]$',src,re.S|re.M)[0])
pics=0
def save(im,name,k=1,q=70):
    global pics; im=im.convert('RGB')
    if k!=1: im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    im.save(f'{OUT}/{name}.webp',quality=q,method=6); pics+=1; return im.size
def overlay(id,pg,l,word,at=None):
    """the line as the tool drew it, with the place to show in the middle of a narrow screen"""
    D=json.load(open(f'{ST}/n{pg}.json'))[f'L{l}']; ch=D['ch']; run=''; own=[]
    for i,c in enumerate(ch):
        for q in re.sub('[ⁱˢᴮ↑]','',c): run+=q; own.append(i)
    n=lambda s:re.sub(r'\s','',s).replace("'",'’').replace('‘','’'); w=n(word); r=run.replace('‘','’').replace("'",'’')
    if at=='end': c=D['x'][-1]
    elif at=='start': c=D['x'][0]
    else:
        a=r.find(w); assert a>=0,(id,word,run); assert r.count(w)==1 or at is not None,(id,'twice',word,run)
        if isinstance(at,int):
            for _ in range(at): a=r.find(w,a+1)
        c=(D['x'][own[a]]+D['x'][own[a+len(w)-1]])/2
    b=Image.open(f'{ST}/n{pg}-L{l}-both.png'); s=Image.open(f'{ST}/n{pg}-L{l}-ink.png'); w_,h_=b.size
    save(b,f'{id}-o'); save(s,f'{id}-p'); return dict(o=f'{id}-o.webp',p=f'{id}-p.webp',w=w_,h=h_,c=round(c))
def scan(id,pg,l0,l1=None,word=None,k=.61):
    """the page picture itself, at the overlay's size"""
    l1=l0 if l1 is None else l1; B=[LN[pg][l][1] for l in range(l0,l1+1)]; x0=min(b[0] for b in B)-14; x1=max(b[2] for b in B)+14; y0=B[0][1]-14; y1=B[-1][3]+14; c=(x1-x0)/2
    if word:
        w=[b for l in range(l0,l1+1) for t,b in LN[pg][l][3] if word in t]; assert w,(id,word,[t for t,_ in LN[pg][l0][3]]); c=(w[0][0]+w[0][2])/2-x0
    im=Image.open(f'{S}/img/n{pg}.jpg').convert('L').crop((int(x0),int(y0),int(x1),int(y1))); w_,h_=save(im,f'{id}-p',k); return dict(p=f'{id}-p.webp',w=w_,h=h_,c=round(c*k))
link=lambda pg:f'<a href="https://archive.org/details/worksofaristotle03arisuoft/page/n{pg}/mode/1up" target="_blank" rel="noopener">Page</a>'
ITEMS=[]
def readings(site,pr):
    """the words that differ, for the buttons: (print, site); a mark takes the word beside it"""
    A,B=plain(site).split(),plain(pr).split(); i=j=0
    while i<min(len(A),len(B)) and A[i]==B[i]: i+=1
    while j<min(len(A),len(B))-i and A[-1-j]==B[-1-j]: j+=1
    f=lambda W:' '.join(W[i:len(W)-j]); bare=lambda W:re.sub(r'[^\w]','',f(W))
    if bare(A)==bare(B) and '—' not in f(B):
        if j: j-=1
        else: i-=1
    return f(B),f(A)
def sentence(find,*mk):
    """the whole sentence round these words, as the site has it now"""
    t=next(t for t in T.values() if find in t); i=t.index(find); a=max(k.end() for k in re.finditer(r'(?<!e\.g)\.\s',t[:i]))
    z=next(k.end() for k in re.finditer(r'\.(?=\s)',t) if k.end()>=i+len(find) and t[k.end()-4:k.end()]!='e.g.'); s=e(t[a:z])
    for w in mk:
        assert len(re.findall(rf'\b{w}\b',s))==1,(w,s); s=re.sub(rf'\b{w}\b',m(w),s)
    return f'<p class="sent">{s}</p>'
def card(kind,id,bk,pg,pic,site,pr,note='',to=None,names=None,extra='',caps=('Print','Site now'),sent=''):
    fit=pic if isinstance(pic,list) else [pic]; ph=''
    for q in fit:
        big=f'<img class="p" src="{q["p"]}" width="{q["w"]}" height="{q["h"]}" loading="lazy" alt="The print">'; ov=f'<img class="o" src="{q["o"]}" width="{q["w"]}" height="{q["h"]}" loading="lazy" alt="The site’s text over the print">' if 'o' in q else ''
        ph+=f'<div class="pic{"" if ov else " flat"}" style="--w:{q["w"]}px;--c:{q["c"]}px;--h:{q["h"]}px">{ov}{big}</div>'
    ITEMS.append(dict(id=id,kind=kind,bekker=bk,page=pg,site=plain(site),proposed=plain(to or pr)))
    # the print's reading comes first; "accept" still means the proposed reading and "reject" the site's
    a,b=names or readings(site,pr); two=[('accept',a,pr),('reject',b,site)]
    if id=='a419': two.reverse()
    words='<dl>'+''.join(f'<dt>{c}</dt><dd>{x[2]}</dd>' for c,x in zip(caps,two))+'</dl>' if site else ''
    btn=''.join(f'<button data-v="{v}">{f"<small>{c}</small>" if c else ""}<span>{e(w)}</span></button>' for c,(v,w,_) in zip(caps,two)); slip=' data-slip' if kind not in('judgement','italics','bekker') else ''
    return f'<article class="c" id="{id}"{slip} data-to="{html.escape(plain(to or pr))}"><h3>{bk}{link(pg) if pg else ""}</h3>{ph}{sent}{words}{f"<p class=note>{note}</p>" if note else ""}{extra}<div class="b">{btn}<button data-v="own">{"Something else" if kind in("italics","para","verse","bekker") else "My own wording"}</button></div><div class="own" hidden><textarea rows="2" aria-label="Your wording"></textarea><button data-v="save">Save</button></div><p class="pick" role="status"></p><p class="say" role="status"></p></article>'
G=[]
def group(title,cards,fold=0,cls=''): G.append((title,cards,fold,cls))
# 1. places that need judgement
gk='<p class="gk" lang="grc">ὑπὸ τούτου δὲ συνεχοῦς ὄντος κινεῖται τὸ αἰσθητήριον</p>'
def worn(id,pg,l,w):
    # the overlay drops ink this faint: the page itself, twice the size
    b=next(b for t,b in LN[pg][l][3] if w in t); s=scan(id,pg,l,None,w,1.22); return s|dict(c=s['c']+round((b[2]-b[0])/2*1.22))
def greek(id,pg,l,at): s=scan(id,pg,l); return s|dict(c=round(s['w']*at))
j=[card('judgement','a419',bek(241,33),241,overlay('a419',241,33,'object of the organ'),f'the object {m("of")} the organ',f'the object {m("to")} the organ','The print has “of”. The site had “to” until November.',names=('to the organ','of the organ'),caps=('Print and site','Until November'),sent=sentence('object of the organ','object of the organ'),extra=gk),
 card('judgement','c408',bek(214,29),214,worn('c408',214,29,'thinks'),'pities or learns or thinks and',f'pities or learns or thinks{m(",")} and','A worn mark. I read a comma.',sent=sentence('pities or learns or thinks and','thinks and')),
 card('judgement','c414',bek(230,4),230,worn('c414',230,4,'definition'),'general definition which',f'general definition{m(",")} which','A worn mark. I read a comma.',sent=sentence('general definition which','definition which')),
 card('judgement','c413',bek(226,18),226,worn('c413',226,18,'decay'),'decay and growth',f'decay{m(",")} and growth','A worn mark. I read a comma.',sent=sentence('nutrition, decay and growth','decay and')),
 card('judgement','g405',bek(207,8),207,[greek('g405a',207,9,.44),greek('g405b',207,10,.07),greek('g405c',207,11,.2),greek('g405d',207,12,.5)],f'{m("sen")} … {m("sein")} … {m("psuche")} … {m("katapsuxis")}',f'{m("ζῆν")} … {m("ζεῖν")} … {m("ψυχή")} … {m("κατάψυξις")}','I would use the Greek.',names=('ζῆν, ζεῖν, ψυχή, κατάψυξις','sen, sein, psuche, katapsuxis'),sent=sentence('argue that sen (to live)','sen','sein','psuche','katapsuxis')),
 card('judgement','g429',bek(268,10),268,[greek('g429a',268,10,.1),greek('g429b',268,10,.76)],f'{m("Phantasia")} … {m("Phaos")}',f'{m("φαντασία")} … {m("φάος")}','I would use the Greek.',names=('φαντασία, φάος','Phantasia, Phaos'),sent=sentence('the name Phantasia','Phantasia','Phaos'))]
group('Your judgement',j)
# 2. italics, once
def ital(id,pg,w): 
    l=next(i for i,x in enumerate(LN[pg]) if i in {p['line'] for p in P if p['page']==pg} and w in ' '.join(t for t,_ in x[3])); return scan(id,pg,l,None,w.split()[0])
kinds=[('stress','Stressed words'),('letter','(a), (b), (c), (d)'),('latin','Latin'),('ABCD','A, B, C, D in the proportion'),('title','Titles')]
def ctx(x):
    t=T[x['b']]; a=t.rfind(' ',0,max(1,x['o']-14))+1; z=t.find(' ',x['e']+12); z=len(t) if z<0 else z
    return (e(t[a:x['o']])+'<em>'+e(t[x['o']:x['e']])+'</em>'+e(t[x['e']:z])).replace('\n',' ')
lst=''.join(f'<h4>{n} <span>{sum(x["cat"]==k for x in IT)}</span></h4><ul>'+''.join(f'<li><b>{bek(*x["src"])}</b> {ctx(x)}</li>' for x in IT if x['cat']==k)+'</ul>' for k,n in kinds)
it=card('italics','italics','',0,[ital('it1',223,'cannot be soul'),ital('it2',198,'soul lies'),ital('it3',223,'thirdly')],'','',f'The print has {len(IT)} italics and the site has none. I would put them all in.',to=f'All {len(IT)} italics as printed',names=('With italics','No italics'),extra=f'<details><summary>All {len(IT)}</summary>{lst}</details>')
group('Italics',[it])
# 3. slips, by kind
def slips(k,R,plainpic=False,**at):
    o=[]
    for r in sorted(R,key=lambda r:(r[0],r[1])):
        pg,l,w,site,pr=r[:5]; id=f'{k}{pg}-{l}'; o.append(card(k,id,bek(pg,l),pg,overlay(id,pg,l,w,at.get(f'n{pg}_{l}')),site,pr))
    return o
AT=json.load(open(H+'/at.json')); fx=lambda R:[(r[0],*AT.get(f'{r[0]}-{r[1]}',[r[1],r[2]]),*r[3:]) for r in R]
group('A lost number',slips('word',fx(WO)))
group('A lost accent',slips('accent',fx(AC)))
group('Punctuation',slips('punct',fx([x for x in PU if x[:2]!=(226,18)])+[tuple(x[1:]) for x in new if x[0]=='punct']))
group('Quotation marks',slips('quote',fx(QU)+[tuple(x[1:]) for x in new if x[0]=='quote']))
nx=[x for x in new if x[0] not in('punct','quote')]
if nx: group('Found by the overlay',slips('new',[tuple(x[1:]) for x in nx]))
group('New paragraphs lost',[card('para',f'para{pg}-{l}',bek(pg,l),pg,scan(f'para{pg}-{l}',pg,l-1,l)|dict(c=0),a,b,names=('New paragraph','No new paragraph')) for pg,l,_,a,b in PA])
group('Verse set as prose',[card('verse',f'verse{pg}-{l}',bek(pg,l),pg,scan(f'verse{pg}-{l}',pg,l-1,l+3)|dict(c=0),a,b,names=('Set as verse','Run on as prose')) for pg,l,_,a,b in VE])
d=[]
for f in (f for f in FO if f['kind']=='dash'):
    pg,l=f['page'],f['L']; D=json.load(open(f'{ST}/n{pg}.json'))[f'L{l}']; line=re.sub(r'\s','',D['text']).replace('‘','’'); a,b=f['site'],f['print']
    # the word before the first dash that the site lacks
    sm=difflib.SequenceMatcher(None,a,b,autojunk=False); i=next(i1 for op,i1,i2,j1,j2 in sm.get_opcodes() if op!='equal' and '—' in b[j1:j2]); t=re.sub(r'\s','',a).replace("'",'’').replace('‘','’'); i=len(re.sub(r'\s','',a[:i])); at=None; w=None
    if 'end' in f.get('note','') : at='end'; w=''
    else:
        for n in range(14,1,-1):
            z=t[max(0,i-n//2):i+n-n//2]
            if len(z)>2 and line.count(z)==1: w=z; break
        if w is None: at='end' if line.endswith(t[max(0,i-5):i]) else 'start'; w=''
    id=f'dash{pg}-{l}'; id+='b'*sum(x['id'].rstrip('b')==id for x in ITEMS)
    s=e(a); q=e(b).replace('—',m('—'))
    d.append(card('dash',id,bek(pg,l),pg,overlay(id,pg,l,w,at),s,q))
group('Hyphens for dashes',d,3)
# 4. Bekker numbers, one button
OFF=[c for c in CO if c['d_print'] is not None and abs(c['d_print'])>=2]
ne=lambda s:e(re.sub(r'\s+',' ',s).strip()); cut=lambda s,n=5:' '.join(ne(s).split()[:n]); exec(re.search(r'^KN=\[.*?\]$',src,re.S|re.M)[0]); key=lambda k:(int(k[:3]),k[3],int(k[4:]))
ab=sorted([(c['k'],cut(c['site']),cut(c['m'])) for c in OFF]+KN,key=lambda r:key(r[0]))
bl='<ul class="bk">'+''.join(f'<li><b>{k}</b><dl><dt>Now</dt><dd>{a} …</dd><dt>Right</dt><dd>{b} …</dd></dl></li>' for k,a,b in ab)+'</ul>'
bekc=card('bekker','bekker','',0,[],'','',f'{len(ab)} numbers stand at the wrong English line, most of them two to six lines out. The right place is where the Greek line begins.',to=f'All {len(ab)} moved',names=("At the Greek line","Where they are now"),caps=("",""),extra=f'<details><summary>All {len(ab)}</summary>{bl}</details>')
page=open(H+'/page.html').read(); body=''
for t,c,fold,cls in G:
    n=f' <span>{len(c)}</span>' if len(c)>1 else ''; rest=f'<details class="more"><summary>The other {len(c)-fold}</summary>{"".join(c[fold:])}</details>' if fold and len(c)>fold else ''
    body+=f'<section><h2>{t}{n}</h2>{"".join(c[:fold] if fold else c)}{rest}</section>'
last=f'<section id="last"><h2>Bekker numbers <span>{len(ab)}</span></h2>{bekc}</section>'
for k,v in dict(BODY=body,LAST=last).items(): page=page.replace('{{'+k+'}}',v)
assert '{{' not in page; open(OUT+'/index.html','w').write(page)
RULED={'a419':'of the organ. John, 2026-12-23: keep "of the organ" as printed'}
for x in ITEMS:
    if x['id'] in RULED: x['ruling']=RULED[x['id']]
ids=[x['id'] for x in ITEMS]; assert len(ids)==len(set(ids)),[i for i in ids if ids.count(i)>1]
json.dump(ITEMS,open(H+'/list.json','w'),ensure_ascii=False,indent=0); print(len(ITEMS),'cards',{k:sum(x['kind']==k for x in ITEMS) for k in dict.fromkeys(x['kind'] for x in ITEMS)},pics,'pictures',sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT))//1024,'KB')
# the same page in one file, to send
import base64
os.makedirs(OUT+'-one',exist_ok=True); open(OUT+'-one/index.html','w').write(re.sub(r'src="([^":]+\.webp)"',lambda k:'src="data:image/webp;base64,'+base64.b64encode(open(f'{OUT}/{k[1]}','rb').read()).decode()+'"',page))
