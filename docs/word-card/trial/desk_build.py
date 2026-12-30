import re
S='/tmp/claude-0/s/179854040096/scratchpad/'
j=open(S+'proto/proto.js').read()
core=j[j.index("  // ── the same cards the reader builds"):j.index("  const place = (t)")]
core=core.replace("(mode === 'today' ? W.A : W.B)","W.B")
times=j[j.index("  const times = (c)"):j.index("  const step =")]
ent=j[j.index("  const shards = new Map();"):j.index("  function putBeside()")]
main=open(S+'tools/desk_main.js').read().replace('/*CORE*/',core).replace('/*TIMES*/',times).replace('/*ENTRY*/',ent)
open(S+'desk/desk.js','w').write(main)
d='''<div class="dk-top"><b>Word card on a desktop</b><span role="group" aria-label="Design" id="designs"></span><span class="dk-try">Try <button data-try="φρόνησις">one word</button><button data-try="νοῦν">two words</button><button data-try="οὗ">four words</button></span><span class="wc-sizes" role="group" aria-label="Type size" id="sizes"></span></div><p class="dk-note" id="note"></p>'''
open(S+'desk/index.html','w').write(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Word card on a desktop</title>
<meta name="claude:search" content="Three working designs for the Aristotle reader's word card on a desktop: a corner card, a card level with the word, and the heading bar. Real text from Nicomachean Ethics VI.1-7 in Both, Greek and Compare. Nothing in the text moves when a card or a dictionary entry opens.">
<meta name="viewport" content="width=1280">
<link rel="stylesheet" href="site.css"><link rel="stylesheet" href="desk.css"></head>
<body><div class="frame dir-b pg-reader" id="app">{d}
<div class="dk-head"><span class="dk-l"><i>☰</i><b>Nicomachean Ethics</b> Book VI ⌄ <span>Chapter 3</span></span><span class="dk-slot" id="slot"></span><span class="dk-r" role="group" aria-label="View" id="views"></span></div>
<div id="T-both">{open(S+'desk/both.html').read()}</div><div id="T-compare" hidden>{open(S+'desk/compare.html').read()}</div></div>
<script src="words.js"></script><script src="desk.js"></script></body></html>''')
