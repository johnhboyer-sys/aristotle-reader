import json,os,re,shutil,glob
S='/tmp/claude-0/s/179854040096/scratchpad/'; D=S+'prev/app/dist/'; O=S+'built/'; shutil.rmtree(O,ignore_errors=True); os.makedirs(O+'lsj')
shutil.copytree(D+'_astro',O+'_astro'); shutil.copytree(D+'fonts',O+'fonts'); shutil.copytree(D+'data',O+'data',symlinks=False)
h=open(D+'EN/book/6/index.html').read(); assert not re.search(r'stwald|ackham',re.sub(r'<[^>]*>','',h)),re.findall(r'.{60}(?:stwald|ackham).{40}',h)[:5]
print('root refs:',sorted(set(re.findall(r'(?:src|href|component-url|renderer-url|before-hydration-url)="(/[^"/]*)',h))))
h=re.sub(r'((?:src|component-url|renderer-url|before-hydration-url)=")/',r'\1./',h); h=re.sub(r'href="/(_astro|fonts|favicon|icon|manifest)',r'href="./\1',h)
h=re.sub(r'href="/(?=[A-Za-z#?"])','href="https://aristotle.johnhboyer.com/',h)
h=re.sub(r'<meta (?:property|name)="(?:og|twitter):[^>]*>|<link rel="canonical"[^>]*>|<script type="application/ld\+json">.*?</script>|<link rel="(?:icon|manifest|sitemap|apple-touch-icon)"[^>]*>','',h,flags=re.S)
t='Word card, as built'
h=re.sub(r'<title>.*?</title>',f'<title>{t}</title><meta name="claude:search" content="The Aristotle reader with its new word card for phones, built from the site\'s own code. Nicomachean Ethics VI in Greek with the Peters and Ross translations. Tap a Greek word for its meaning and parse, open the dictionary entry, and swipe the card away.">',h,count=1,flags=re.S)
shim='''<script>/* This test page only: no address changes, and links to other pages open the live site. */
try{history.replaceState=function(){};history.pushState=function(){}}catch(e){}
try{if(!localStorage.getItem('reader-trans-EN'))localStorage.setItem('reader-trans-EN','peters');localStorage.setItem('reader-level-notice','1')}catch(e){}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="/"]');if(a){a.href='https://aristotle.johnhboyer.com'+a.getAttribute('href');a.target='_blank'}},true)</script>'''
h=h.replace('<head>','<head>'+shim,1) if '<head>' in h else re.sub(r'(<head[^>]*>)',r'\1'+shim,h,1)
L=json.load(open(S+'cap/lsj-all.json')); need=json.load(open(S+'need.json')); N=8; bins=[[0,{}] for _ in range(N)]
for k in sorted((k for k in need if k in L),key=lambda k:-len(L[k])): b=min(bins,key=lambda b:b[0]); b[0]+=len(L[k]); b[1][k]=L[k]
at={}
for i,(n,d) in enumerate(bins): json.dump(d,open(O+f'lsj/{i}.json','w'),ensure_ascii=False); at.update({k:i for k in d})
open(O+'_astro/lookup.js','w').write('''// The dictionary for this test page: the entries of Ethics VI as the site's own widget draws them, and that widget's own
// code (widget.js) behind them: the numerals, the examples, the abbreviations. Looking up a further word needs the network.
import { renderEntry } from './widget.js';
const AT = %s;
const files = new Map();
export async function lookup(word, el, { key }) {
  try { renderEntry({ head: '' }, el, { lang: 'grc' }); } catch { /* only its listeners are wanted */ }
  el.textContent = 'Looking up\\u2026';
  const n = AT[key];
  if (n === undefined) { el.textContent = 'No entry on this test page.'; return; }
  if (!files.has(n)) files.set(n, fetch(new URL(`../lsj/${n}.json`, import.meta.url)).then((r) => r.json()));
  el.innerHTML = (await files.get(n))[key];
}
'''%json.dumps(at,ensure_ascii=False))
open(O+'_astro/widget.js','w').write(open(S+'lookup.live.js').read().replace('https://grammata.pages.dev','.'))
css=open(S+'proto/lsj.css').read(); [shutil.copy(f,O+'fonts/') for f in glob.glob(S+'athena/*.woff2')]; css=re.sub(r'https://grammata\.pages\.dev/fonts/(AthenaLyceum-\w+\.woff2)[^)"\']*',r'fonts/\1',css); shutil.copy(S+'dev-dist/EN/columns.json',O+'data/EN/'); h=h.replace('</head>',f'<style>{css}</style></head>',1)
open(O+'index.html','w').write(h)
for f in glob.glob(O+'_astro/*.js'):
    s=open(f).read(); n=s
    n=re.sub(r'return\s*[`"\']/[`"\']\s*\+\s*(\w)',r'return new URL("../"+\1,import.meta.url).href',n)
    if n!=s: open(f,'w').write(n); print('preload fixed',os.path.basename(f))
for f in glob.glob(O+'_astro/*.css')+glob.glob(O+'fonts/*.css'):
    s=open(f).read(); n=re.sub(r'url\((["\']?)/(fonts|_astro)/',lambda m:f'url({m[1]}../{m[2]}/',s)
    if n!=s: open(f,'w').write(n)
m=json.load(open(O+'data/EN/manifest.json')); [m['work'].pop(k,None) for k in list(m['work']) if k.startswith('english')]; json.dump(m,open(O+'data/EN/manifest.json','w'))
n=sum(len(fs) for _,_,fs in os.walk(O)); print(n,'files',sum(os.path.getsize(os.path.join(r,f)) for r,_,fs in os.walk(O) for f in fs)//1024,'KB')
keep=re.compile(r'(gentium-book-plus|literata|sofia-sans|oswald|gdr|AthenaLyceum)',re.I); cssf=open(O+'fonts/fonts.css').read()
for f in os.listdir(O+'fonts'):
    if f.endswith('.woff2') and (not keep.search(f) or re.search(r'cyrillic|vietnamese',f)): os.remove(O+'fonts/'+f)
    elif not f.endswith(('.woff2','fonts.css')): os.remove(O+'fonts/'+f)
open(O+'fonts/fonts.css','w').write(''.join(x for x in re.findall(r'@font-face\s*\{[^}]*\}|[^@]+',cssf) if not x.startswith('@font-face') or all(os.path.exists(O+'fonts/'+os.path.basename(u)) for u in re.findall(r'url\(["\']?([^)"\']+)',x))))
# the host keeps names that begin with _ for itself
os.rename(O+'_astro',O+'code')
for f in glob.glob(O+'code/_*'): os.rename(f,O+'code/x'+os.path.basename(f))
ren={os.path.basename(f)[1:]:os.path.basename(f) for f in glob.glob(O+'code/x_*')}
for f in [O+'index.html',*glob.glob(O+'code/*.js'),*glob.glob(O+'code/*.css'),O+'fonts/fonts.css']:
    t=open(f).read(); n=t.replace('_astro/','code/')
    for a,b in ren.items(): n=n.replace(a,b)
    if n!=t: open(f,'w').write(n)
fs=sorted(os.path.relpath(os.path.join(r,f),O) for r,_,l in os.walk(O) for f in l); print(len(fs)); print(json.dumps([{'as':f,'path':O+f} for f in fs]))
