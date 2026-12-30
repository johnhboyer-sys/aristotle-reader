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
desc='''<ul><li><b>Small sheet.</b> Rises from the foot, as tall as what it holds.</li><li><b>Beside.</b> A small card next to the word.</li><li><b>Today.</b> The live card.</li></ul>'''
def page(framed):
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Word card on a phone</title>
<meta name="claude:search" content="Two working designs, in three sizes of type, for the card that opens when a Greek word is tapped in the Aristotle reader, beside the card in use today. Real text from Nicomachean Ethics VI.1-7, with parses and dictionary entries. Switch designs at the top and tap any Greek word.">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="stylesheet" href="site.css"><link rel="stylesheet" href="proto.css"></head>
<body><div class="frame dir-b pg-reader" id="app">
<div id="reader" hidden><nav class="wc-bar" aria-label="Designs"></nav>
<div class="wc-in" id="intro"><h1>Sheet or beside, and how large?</h1><p>Choose a card at the top, then tap any Greek word. The three A’s change the size of its type.</p>{desc}<p>Close it by swiping down, tapping the text, or the ×. Today’s has no swipe.</p>{chips}<p><b>New:</b> the type starts smaller than the passage’s. When a form could be more than one word, each is listed with its own meaning and parse, none cut short. The LSJ entry opens without moving the text or the card.</p><small>Ethics VI.1–7. The English is Peters (1893). Level columns is off on this page.</small></div>
<div class="b-rd">{text}</div></div>
<div id="wide" class="wc-wide" hidden><div class="wc-in"><h1>Sheet or beside, and how large?</h1><p>Three phones, same passage. Click any Greek word, or open one word in all three. The A’s change the size of the card’s type.</p>{chips}{desc}</div><div class="row"></div></div>
</div><script>window.FRAMED={'true' if framed else 'false'}</script><script src="words.js"></script><script src="proto.js"></script></body></html>'''
open(p+'/index.html','w').write(page(False)); open(p+'/phone.html','w').write(page(True))
