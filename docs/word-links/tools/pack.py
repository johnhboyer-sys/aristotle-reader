import re,shutil,os,sys
from pathlib import Path
S=Path(sys.argv[1]);D=S/'main/app/dist';O=S/'preview';shutil.rmtree(O,ignore_errors=True);O.mkdir()
LIVE='https://aristotle.johnhboyer.com'
def href(m):
    u=m.group(2)
    h=u.split('#',1);tail='#'+h[1] if len(h)>1 else '';p=h[0].split('?')[0].strip('/')
    k=re.fullmatch(r'EN/book/(\d+)',p)
    if k: v=('index.html' if k[1]=='1' else f'book-{k[1]}.html')+tail
    elif p=='EN': v='ethics.html'+tail
    elif p=='word-links': v='word-links.html'
    elif re.match(r'(_astro|fonts|plates|favicon)',p): v='./'+u.lstrip('/')
    else: return f'{m.group(1)}"{LIVE}{u}"'
    return f'{m.group(1)}"{v}"'
plates=set()
def page(src,dst,title):
    t=(D/src).read_text()
    t=re.sub(r'<link rel="manifest"[^>]*>|<link rel="canonical"[^>]*>|<meta (?:property|name)="(?:og|twitter):[^>]*>|<script type="application/ld\+json">.*?</script>','',t,flags=re.S)
    t=re.sub(r'<title>.*?</title>',f'<title>{title}</title><meta name="claude:search" content="Private preview of a Greek and English reading page with a switch, in the Aa menu, that lights matching words in the two languages.">',t,count=1,flags=re.S)
    t=t.replace("'serviceWorker' in navigator","false")
    t=re.sub(r'(href=|src=|component-url=|renderer-url=|before-hydration-url=)"(/[^"/][^"]*|/)"',href,t)
    t=re.sub(r'(from|import)\s*"/_astro/',r'\1"./_astro/',t)
    t=re.sub(r'(srcset=")([^"]*)"',lambda m:m[1]+re.sub(r'(^|, )/',r'\1./',m[2])+'"',t)
    plates.update(re.findall(r'\./(plates/[^" ,]+)',t))
    t=t.replace('</body>','''<script>addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href^="/"]');if(!a)return;const h=a.getAttribute('href'),m=h.match(/^\\/EN\\/book\\/(\\d+)\\/?(?:\\?[^#]*)?(#.*)?$/);a.setAttribute('href',m?(m[1]==='1'?'index.html':'book-'+m[1]+'.html')+(m[2]||''):'https://aristotle.johnhboyer.com'+h)},true)</script></body>''')
    (O/dst).write_text(t);return t
for n in range(1,11): page(f'EN/book/{n}/index.html','index.html' if n==1 else f'book-{n}.html','Word links preview')
page('EN/index.html','ethics.html','Word links preview: the Ethics');page('word-links/index.html','word-links.html','Word links preview: the explainer')
shutil.copytree(D/'_astro',O/'_astro')
for f in (O/'_astro').glob('*.js'):
    t=f.read_text()
    t=re.sub(r'(["`])/?word-links/\1',r'\1word-links.html\1',t)
    t=t.replace('${`/`.replace(/\\/$/,``)}/word-links/','word-links.html');f.write_text(t)
(O/'fonts').mkdir()
for f in (D/'fonts').iterdir():
    if not re.search('cyrillic|hebrew|runic|gothic|vietnamese|old-italic|bodoni|dm-mono',f.name): shutil.copy(f,O/'fonts')
for p in plates: (O/p).parent.mkdir(parents=True,exist_ok=True);shutil.copy(D/p,O/p)
shutil.copy(D/'favicon.svg',O)
(O/'data/EN').mkdir(parents=True)
for f in ('lsj-heads.json','lemmata.json'): shutil.copy(D/'data'/f,O/'data')
for f in ('analyses.json','columns.json','footnotes.json','chapters.json','manifest.json'): shutil.copy(D/'data/EN'/f,O/'data/EN')
for d in ('level','word-links'): shutil.copytree(D/'data/EN'/d,O/'data/EN'/d)
fs=[f for f in O.rglob('*') if f.is_file()];print(len(fs),'files',sum(f.stat().st_size for f in fs)//2**20,'MB')
print(set(re.findall(r'"/[a-zA-Z_][^"]{0,30}',(O/'index.html').read_text())))
