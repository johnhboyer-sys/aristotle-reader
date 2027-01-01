import json,re,sys,os
c,p=sys.argv[1:3]
L=json.load(open(c+'/lsj.json')); w=json.load(open(p+'/words.json')); N=16; b=[[0,{}] for _ in range(N)]
for k,v in sorted(L.items(),key=lambda x:-len(x[1])): t=min(b,key=lambda x:x[0]); t[0]+=len(v); t[1][k]=v
w['S']={}
for i,(n,d) in enumerate(b):
    json.dump(d,open(f'{p}/lsj/{i}.json','w'),ensure_ascii=False,separators=(',',':'))
    for k in d: w['S'][k]=i
open(p+'/words.js','w').write('window.WORDS='+json.dumps(w,ensure_ascii=False,separators=(',',':'))+';')
css=json.load(open(c+'/css.json')); fonts=[v for k,v in css.items() if 'fonts.css' in k][0]; site=[v for k,v in css.items() if 'fonts.css' not in k][0]
have=set(os.listdir(p+'/fonts')); keep=[]
for f in re.findall(r'@font-face\s*{[^}]*}',fonts):
    m=re.search(r'([\w-]+\.woff2)',f)
    if m and m.group(1) in have: keep.append(re.sub(r'url\(["\']?[^)"\']*?([\w-]+\.woff2)["\']?\)',r'url(fonts/\1)',f))
open(p+'/site.css','w').write('\n'.join(keep)+'\n'+site+'\n'+open(p+'/lsj.css').read())
text=open(p+'/text.html').read(); print(len(keep),'faces; view attr:',re.search(r'<div class="reader-body[^>]*>',text).group(0))
chips='<div class="wc-chips"><button type="button" data-try="λέγει">One meaning</button><button type="button" data-try="οὗ">Several words</button><button type="button" data-try="νοῦν">νοῦν</button><button type="button" data-try="ἰατρικὴ">ἰατρικὴ</button><button type="button" data-try="φρόνησις">φρόνησις</button></div>'
desc='''<ul><li><b>Swipe down</b> anywhere on the card: it closes.</li><li><b>Swipe down</b> on the dictionary entry, when it is at its top: the entry closes, the card stays.</li><li><b>Swipe up</b> on the card: the entry opens.</li><li><b>Tap the passage</b>, or the ×: all of it closes.</li></ul>'''
def page(framed):
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Word card on a phone</title>
<meta name="claude:search" content="A working sheet, in three sizes of type, for the card that opens when a Greek word is tapped in the Aristotle reader, with the card in use today. Real text from Nicomachean Ethics VI.1-7, with parses and dictionary entries. Switch designs at the top and tap any Greek word.">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="stylesheet" href="site.css"><link rel="stylesheet" href="proto.css"></head>
<body><div class="frame dir-b pg-reader" id="app">
<div id="reader" hidden><nav class="wc-bar" aria-label="Designs"></nav>
<div class="wc-in" id="intro"><h1>The small sheet, with a new swipe</h1><p>Tap any Greek word, then try to close the card. The three A’s change the size of its type.</p>{desc}{chips}<p>The passage should never move while your finger is on the card. If the whole screen slides down, that is the iPhone’s own gesture, from its bottom edge; no site can switch it off. Start on the card’s first line and it should stay out of the way.</p><small>Ethics VI.1–7. The English is Peters (1893). Level columns is off on this page.</small></div>
<div class="b-rd">{text}</div></div>
<div id="wide" class="wc-wide" hidden><div class="wc-in"><h1>The small sheet</h1><p>Two phones, same passage. The swipe needs a real phone. Click any Greek word, or open one word in both. The A’s change the size of the card’s type.</p>{chips}{desc}</div><div class="row"></div></div>
</div><script>window.FRAMED={'true' if framed else 'false'}</script><script src="words.js"></script><script src="proto.js"></script></body></html>'''
open(p+'/index.html','w').write(page(False)); open(p+'/phone.html','w').write(page(True))
