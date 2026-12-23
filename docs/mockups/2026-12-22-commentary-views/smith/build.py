"""Page for John: Smith's De anima on the site against the 1931 printing.
python3 -I build.py WORK OUT   WORK holds the working files (page images, line boxes, findings); they stay out of the repository."""
import json,re,sys,os,html,bisect
from PIL import Image
S,OUT=sys.argv[1:3]; H=os.path.dirname(os.path.abspath(__file__)); L=lambda f:json.load(open(f'{S}/{f}.json'))
P,LN,IT,FO,CO,BK=L('pairs'),dict(L('lines')),L('italics'),L('found'),L('cols'),L('bek'); T={b['book']:b['text'] for b in L('site')}
os.makedirs(OUT,exist_ok=True); pi={}
for i,p in enumerate(P): pi.setdefault((p['page'],p['line']),i)
marks=sorted((pi[(p,l)],k) for k,p,l in BK); num=lambda k:re.match(r'(\d+[ab])(\d+)',k).groups()
def bek(pg,l):
    """Bekker line, counted between the numbers in the print's margin"""
    i=pi[(pg,l)]; j=bisect.bisect_right([x for x,_ in marks],i)-1; i0,k0=marks[j]; c,n=num(k0); n=int(n)
    if j+1==len(marks): return f'{c}{n+i-i0}'
    i1,k1=marks[j+1]; c1,n1=num(k1); n1=int(n1); same=c==c1; step=n1-n if same else 5
    m=n+int((i-i0)*step/max(1,i1-i0)); return f'{c}{min(m,n1-1) if same else m}'
e=html.escape; pics=0
def crop(name,pg,l0,l1=None,word=None,part=1.0,alt=''):
    """lines l0..l1 of a page; with word, only the part of the line around it"""
    global pics; l1=l1 if l1 is not None else l0; B=[LN[pg][l][1] for l in range(l0,l1+1)]; x0=min(b[0] for b in B); x1=max(b[2] for b in B); y0=B[0][1]-16; y1=B[-1][3]+16
    if word:
        w=[b for l in range(l0,l1+1) for t,b in LN[pg][l][3] if word in t]; assert w,(name,word,[t for t,_ in LN[pg][l0][3]]); c=(w[0][0]+w[0][2])/2; W=(x1-x0)*part; x0=max(x0,min(c-W/2,x1-W)); x1=x0+W
    im=Image.open(f'{S}/img/n{pg}.jpg').convert('RGB').crop((int(x0)-14,int(y0),int(x1)+14,int(y1))); k=min(1,1300/im.width); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    im.save(f'{OUT}/{name}.webp',quality=62,method=6); pics+=1
    return f'<img src="{name}.webp" width="{im.width}" height="{im.height}" loading="lazy" alt="{e(alt or "The print")}">'
link=lambda pg:f'<a href="https://archive.org/details/worksofaristotle03arisuoft/page/n{pg}/mode/1up" target="_blank" rel="noopener">page image n{pg}</a>'
def span(a,z,b): s=T[b].index(a); return b,s,T[b].index(z,s)+len(z)
def text(sp,it=False,sub=()):
    b,s,z=sp; t='' ; o=s
    for x in [x for x in IT if x['b']==b and s<=x['o']<z] if it else []: t+=e(T[b][o:x['o']],False)+'<em>'+e(T[b][x['o']:x['e']],False)+'</em>'; o=x['e']
    t+=e(T[b][o:z],False)
    for a,c in sub: assert t.count(a)==1,(a,t.count(a)); t=t.replace(a,c)
    return '<p>'+re.sub(r'\s*\n\s*','</p><p>',t.replace("'",'’') if False else t)+'</p>'
hl=lambda s:f'<mark>{s}</mark>'
CASES=[]
def case(id,title,ask,names,blocks,rec,more=''):
    n=len(CASES)+1; bl=''
    for head,img,a,b in blocks:
        bl+=(f'<h3>{head}</h3>' if head else '')+f'<figure><figcaption>Print</figcaption>{img}</figure><figcaption>Site</figcaption><div class="two"><div class="v" data-v="A">{a}</div><div class="v" data-v="B" aria-hidden="true">{b}</div></div>'
    CASES.append(f'''<section class="q" id="{id}" data-a="{e(names[0])}" data-b="{e(names[1])}"><h2><b>{n}</b> {title}</h2><p class="ask">{ask}</p>{bl}
<div class="row"><button data-t="A" aria-pressed="true">A</button><button data-t="B" aria-pressed="false">B</button><button class="go">Choose A</button></div><p class="name" role="status"></p><p class="rec">{rec}</p>{more}</section>''')
kinds=[('stress','Stressed words'),('letter','Letters: (a), (b), (c), (d)'),('latin','Latin'),('ABCD','A, B, C, D in the proportion'),('title','Titles')]
def ctx(x):
    t=T[x['b']]; a=t.rfind(' ',0,max(1,x['o']-14))+1; z=t.find(' ',x['e']+12); z=len(t) if z<0 else z
    return (e(t[a:x['o']],False)+'<em>'+e(t[x['o']:x['e']],False)+'</em>'+e(t[x['e']:z],False)).replace('\n',' ')
tot=len(IT); lst=''.join(f'<h4>{n} <span>{sum(x["cat"]==k for x in IT)}</span></h4><ul>'+''.join(f'<li><b>{bek(*x["src"])}</b> {ctx(x)}</li>' for x in IT if x['cat']==k)+'</ul>' for k,n in kinds)
s1=span('We are in the habit of recognizing','exercise of knowledge.',2); s2=span('But since it is also a body','what is attributed to it.',2)
l=lambda pg,w:next(i for i,x in enumerate(LN[pg]) if w in ' '.join(t for t,_ in x[3]))
case('italics','Italics',f'The print has {tot} italics. The site has none. Put them in?',('Italics as printed','No italics'),
 [('412a6',crop('q1',223,l(223,'We are in the habit'),l(223,'exercise of knowledge')),text(s1,True),text(s1)),('412a17',crop('q1b',223,24,26),text(s2,True),text(s2))],
 'I would put them all in.',f'<details><summary>All {tot}</summary>{lst}</details>')
s3=span('Colour sets in movement','sets the latter in movement.',2)
case('a419','419a15, “of” or “to”','The print has “from the object of the organ”. It looks like a misprint for “to”: the Greek says the air is continuous and moves the organ. The site had “to” until November, when it was changed to match the print.',('to the organ','of the organ'),
 [('',crop('q2',241,l(241,'Colour sets in'),l(241,'sets the latter'))+crop('q2z',241,l(241,'sets the latter'),None,'object',.55),text(s3,sub=[('object of the organ','object '+hl('to')+' the organ')]),text(s3,sub=[('object of the organ','object '+hl('of')+' the organ')]))],'I would put “to” back.','<p class="gk" lang="grc">τὸ μὲν χρῶμα κινεῖ τὸ διαφανές, οἷον τὸν ἀέρα, ὑπὸ τούτου δὲ συνεχοῦς ὄντος κινεῖται τὸ αἰσθητήριον.</p>')
s4=span('those who identify soul with the hot','(katapsuxis).',1); a=text(s4,sub=[(' sen ',' '+hl('ζῆν')+' '),(' sein ',' '+hl('ζεῖν')+' '),('psuche',hl('ψυχή')),('katapsuxis',hl('κατάψυξις'))]); b=text(s4,sub=[(' sen ',' '+hl('sen')+' '),(' sein ',' '+hl('sein')+' '),('psuche',hl('psuche')),('katapsuxis',hl('katapsuxis'))])
i5=T[3].index('Phantasia'); st=max(T[3].rfind('. ',0,i5)+2,T[3].rfind('\n',0,i5)+1); s5=(3,st,T[3].index('.',i5)+1)
case('greek','Greek words','Smith prints six words in Greek. The site has them in English letters.',('Greek, as printed','English letters'),
 [('405b26',crop('q3',207,8,12),a,b),('429a2',crop('q3b',268,l(268,'highly developed') if any('highly developed' in ' '.join(t for t,_ in x[3]) for x in LN[268]) else 9,11),text(s5,sub=[('Phantasia',hl('φαντασία')),('Phaos',hl('φάος'))]),text(s5,sub=[('Phantasia',hl('Phantasia')),('Phaos',hl('Phaos'))]))],'I would use the Greek.')
s6=span('It is doubtless better','with his soul.',1); s7=span('Hence it is absurd in this','infima species.',2)
case('commas','Two worn marks','The print has a mark in each place, but the type is worn. A comma fits both. The site has nothing.',('A comma in both','No comma'),
 [('408b14',crop('q4',214,29,None,'thinks',.55),text(s6,sub=[('learns or thinks and','learns or thinks'+hl(',')+' and')]),text(s6)),('414b25',crop('q4b',230,4,None,'definition',.55),text(s7,sub=[('general definition which','general definition'+hl(',')+' which')]),text(s7))],'I would put the commas in.')
# slips with one possible correction: page, line, word to show, site, print
def rows(R,part=.62):
    o=''
    for i,(pg,ln,w,site,pr) in enumerate(R):
        o+=f'<li><b>{bek(pg,ln)}</b>{crop(f"s{pg}-{ln}",pg,ln,ln+1) if (pg,ln)==(198,37) else crop(f"s{pg}-{ln}",pg,ln,None,w,part)}<div class="sp"><span>Site</span><i>{site}</i><span>Print</span><i>{pr}</i></div>{link(pg)}</li>'
    return f'<ul class="slips">{o}</ul>'
m=hl
PU=[(207,15,'for,',f'for doubtless, not only',f'for{m(",")} doubtless, not only'),(218,8,'eight',f'out of eight{m(",")} And four','out of eight And four'),(226,18,'decay','decay and growth',f'decay{m(",")} and growth'),(233,13,'cause',f'principal cause{m(",")} that is',f'principal cause{m(";")} that is'),(239,8,'is)',f'where that is{m(".)")}',f'where that is{m(").")}'),(254,12,'viz',f'viz{m(",")} hot cold',f'viz{m(".")} hot cold'),(259,38,'bile',f'of bile{m(",")} the assertion',f'of bile{m(";")} the assertion'),(263,34,'being','in its being but',f'in its being{m(",")} but'),(264,6,'two',f"limit as two{m(chr(39))} it",f'limit as two{m(",")} it'),(285,28,'g.,','Such, e.g. is sight',f'Such, e.g.{m(",")} is sight')]
QU=[(198,37,'this',f"'a this-somewhat, {m(chr(39))}a substance",f"'a this-somewhat{m(chr(39))}, a substance"),(206,9,'immortals',f"'the immortals{m(','+chr(39))} and",f"'the immortals{m(chr(39)+',')} and"),(206,10,'things',f"'things divine{m(','+chr(39))} moon",f"'things divine{m(chr(39)+',')} moon"),(227,40,'later',f"considered later.{m(chr(39))} A similar",'considered later. A similar'),(241,19,'proper',"its own proper' colour",f"its own {m(chr(39))}proper' colour"),(245,5,'explained',f"we have explained{m(chr(39))} not",'we have explained not')]
WO=[(276,22,'when','and (when the mind',f'and ({m("2)")} when the mind')]
PA=[(207,13,'Such','… (katapsuxis). Such are the traditional','New paragraph: Such are the traditional'),(220,26,'Certain','… the straight. Certain thinkers say','New paragraph: Certain thinkers say'),(224,22,'We','… the actuality. We have now given','New paragraph: We have now given'),(263,36,'But','… undivided. But is not this impossible?','New paragraph: But is not this impossible?')]
VE=[(204,10,None,"Three lines run together: For 'tis by Earth we see Earth, by Water Water, By Ether …",'Three lines of verse'),(218,7,None,'Three lines run into the prose: The kindly Earth in its broad-bosomed moulds Won of …','Three lines of verse')]
AC=[(222,3,'r',"the separate role of each",f'the separate r{m("ô")}le of each')]
DA=[f for f in FO if f['kind']=='dash']; dn=sum(f['print'].count('—') for f in DA)
def dash(f):
    s,p=e(f['site'],False),e(f['print'],False); return f'<li><b>{bek(f["page"],f["L"])}</b> <i>{p.replace("—",m("—"))}</i> {"" if "-" in f["site"].replace("sense-organ","") else "<span>site: "+s+"</span> "}{link(f["page"])}</li>'
dl='<ul class="dash">'+''.join(map(dash,DA))+'</ul>'
verse=lambda pg,a,z:crop(f'v{pg}',pg,a,z)
OFF=[c for c in CO if c['d_print'] is not None and abs(c['d_print'])>=2]
ne=lambda s:e(re.sub(r'\s+',' ',s).strip(),False)
cut=lambda s,n=5:' '.join(ne(s).split()[:n])
KN=[('416a35','that what feeds and what','food is acted upon by what'),('418b30','What is capable of taking','when it is potentially, not'),('419a35','What comes between in the','found both in air and water'),('428b30','The motion which is due','If then imagination presents no'),('419b25','That is why it must','An echo occurs, when, a')]
key=lambda k:(int(k[:3]),k[3],int(k[4:]))
allb=sorted([(c['k'],cut(c['site']),cut(c['m']),abs(c['d_print']),'early' if c['d_print']<0 else 'late') for c in OFF]+[(k,a,b,None,'early') for k,a,b in KN],key=lambda r:key(r[0]))
bl='<ul class="bk">'+''.join(f'<li><b>{k}</b><div class="sp"><span>Now</span><i>{a} …</i><span>Right</span><i>{b} …</i></div></li>' for k,a,b,n,d in allb)+'</ul>'
gk=[('416a1','τὸ τὴν γῆν οὕτω φέρεσθαι κατὰ φύσιν, ἄνω δὲ διὰ τὸ')]
t=T[2]; q0=t.index('The same holds of the quantitative'); q1=t.index('the natural tendency of earth'); q2=t.index('if we are to distinguish')
tail=lambda s:'… '+' '.join(s.split()[-7:])
now=f'<div class="ln"><b></b><p class="g">… συρριζουμένοις διὰ</p><p>{ne(tail(t[q0-160:q0]))}</p></div><div class="ln"><b>416a1</b><p class="g">τὸ τὴν γῆν οὕτω φέρεσθαι κατὰ φύσιν, ἄνω δὲ …</p><p>{ne(t[q0:q1])} {ne(t[q1:t.index('to travel upwards',q1)+17])} …</p></div>'
fix=f'<div class="ln"><b></b><p class="g">… συρριζουμένοις διὰ</p><p>{ne(tail(t[q0-160:q0]))} {ne(t[q0:q1])}</p></div><div class="ln"><b>416a1</b><p class="g">τὸ τὴν γῆν οὕτω φέρεσθαι κατὰ φύσιν, ἄνω δὲ …</p><p>{ne(t[q1:t.index('to travel upwards',q1)+17])} …</p></div>'
now,fix=[x.replace('of earth to travel downwards',hl('of earth to travel downwards')) for x in(now,fix)]; now,fix=[x.replace('τὴν γῆν',hl('τὴν γῆν')) for x in(now,fix)]
groups=[('Lines against the wrong Bekker number',len(allb),f'<p>In the English, {len(OFF)} columns start two to six lines too early or too late. Five other numbers are off too. The right place is where the Greek column begins, and the print’s margin agrees within two lines. The fix also moves the other column starts slightly.</p><figure><figcaption>Print, 416a1</figcaption>{crop("b416",232,35,38)}</figure><div class="flip"><button data-f="now" aria-pressed="true">Now</button><button data-f="fix" aria-pressed="false">Right</button></div><div class="two"><div class="v" data-v="now">{now}</div><div class="v" data-v="fix" aria-hidden="true">{fix}</div></div>{bl}'),
 ('Hyphens for dashes',len(DA),dl),('Punctuation',len(PU),rows(PU)),('Quotation marks',len(QU),rows(QU)),('New paragraphs lost',len(PA),rows(PA)),('Verse set as prose',len(VE),'<ul class="slips">'+''.join(f'<li><b>{bek(pg,ln)}</b>{verse(pg,ln,ln+2)}<div class="sp"><span>Site</span><i>{a}</i><span>Print</span><i>{b}</i></div>{link(pg)}</li>' for pg,ln,_,a,b in VE)+'</ul>'),('A lost number',len(WO),rows(WO)),('A lost accent',len(AC),rows(AC))]
N=sum(n for _,n,_ in groups); G=''.join(f'<details class="g"><summary>{t} <span>{n}</span></summary>{b}</details>' for t,n,b in groups)
page=open(H+'/page.html').read()
for k,v in dict(CASES='\n'.join(CASES),GROUPS=G,N=str(N),Q=str(len(CASES))).items(): page=page.replace('{{'+k+'}}',v)
assert '{{' not in page; open(OUT+'/index.html','w').write(page)
json.dump(dict(judge=len(CASES),slips=N,groups=[(t,n) for t,n,_ in groups],italics=tot,dashes=dn,pictures=pics),open(OUT+'/../counts.json','w')); print(open(OUT+'/../counts.json').read())
