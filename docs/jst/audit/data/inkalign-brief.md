# Review brief (static read only — do NOT run a browser, server, or any data; do not edit tracked files)

Review commit c829bad1cc in /Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn: a function `inkAlign(c)` added to docs/jst/review/page.js, a review page's script. Read docs/jst/review/page.js whole, docs/jst/review/page.css, and docs/jst/review/line_review.py lines 128-232 (card_html: how the table, `td.w` words with `data-x="x0,x1"` as shares of the crop's width, reader rows with colspan cells, the `.inkwrap`/`img.ink`, and the ruled/`open` states are built).

Goal of the change: at window widths >= 900px, each word of the text row (`tr.text td.w`) starts horizontally where its ink starts in the picture above. Below 900px the layout must be exactly as before (no col width, no margin, no max-width). It must not break: taking a reader's word or row, retyping a word (an `<input>` inside a td), undo, the ruled/folded cards (table hidden), reopening a card, resize, cards with a second reader row, cards where some words have no data-x, tall crops (`line_h`), and the `.ctx` picture.

Find concrete defects: a sequence of events or a card's data that leaves a word off its ink by more than a few px, overflows the card, throws, leaves stale widths after a resize below 900, misaligns after an edit, or slows the page badly (pages hold up to ~160 cards). For each: file:line, the exact input or event sequence, what happens, what should. Say "No finding" for areas you checked and found sound, and list what you could not check. Findings only; no rewrites.

## The diff
commit c829bad1ccec76be43043752be701398ef0bb61c
Author: John Boyer <johnhboyer@gmail.com>
Date:   Fri Dec 11 13:09:22 2026 -0600

    JST review pages: each word under its ink on a wide screen
    
    John 12-11: "each reading sits directly under the ink it's supposed to
    transcribe ... (or at least on desktop widths)". At 900px and wider,
    inkAlign() sets the picture back so the first word's ink is over the first
    word column, then widens each column until its word starts where its ink
    starts (data-x, already on each word). It runs on load, on resize, after
    every edit (refresh), and when a ruled card reopens. A phone keeps the old
    layout. Measured in Chrome at 1654px: pages 25, 26, and 27, 899 words, every
    word within 1px of its ink, after taking a whole reader's line too; at
    402px no column or margin is set.
    
    Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
    Claude-Session: https://claude.ai/code/session_013qEqWcN8sJSUoMss4Epxmt

diff --git a/docs/jst/review/page.js b/docs/jst/review/page.js
index 81c23b1584..8ca76180e5 100644
--- a/docs/jst/review/page.js
+++ b/docs/jst/review/page.js
@@ -20,7 +20,53 @@ function refresh(c){
   c.querySelector('.corr').disabled=!edited;
   c.querySelector('.reset').disabled=!edited;
   c.querySelector('.asis').disabled=edited;
+  inkAlign(c);
 }
+// On a wide screen each word sits under its ink (John, 2026-12-11): the picture
+// starts so that the first word's ink is over the first word column, and each
+// column widens until its word starts where its ink starts.  The words carry
+// their ink's place (data-x, a share of the crop's width).  A phone keeps the
+// plain layout: its picture is narrower than the words.
+const WIDE=900;
+function inkAlign(c){
+  const img=c.querySelector('img.ink'), wrap=c.querySelector('.inkwrap'),
+        tb=c.querySelector('table.rows'), ws=tokens(c);
+  if(!img||!tb||!ws.length) return;
+  let cg=tb.querySelector('colgroup');
+  if(!cg){cg=document.createElement('colgroup');
+    for(let i=0;i<=ws.length;i++) cg.appendChild(document.createElement('col'));
+    tb.prepend(cg)}
+  const cols=[...cg.children];
+  cols.forEach(k=>k.style.width=''); wrap.style.marginLeft=''; wrap.style.maxWidth='';
+  if(innerWidth<WIDE||tb.offsetParent===null||!img.naturalWidth) return;
+  const at=k=>{const x=ws[k].dataset.x; return x?+x.split(',')[0]:null};
+  // the picture is set back so the first word's ink is over the first word
+  // column; set back, it is narrowed to stay in the card, which rescales it
+  let left=0, W=0;
+  for(let pass=0;pass<3;pass++){
+    W=img.getBoundingClientRect().width; if(!W) return;
+    const f=(at(0)??0)*W; let th=ws[0].offsetLeft;
+    if(th<f){cols[0].style.width=f+'px'; th=ws[0].offsetLeft}
+    left=th-f;
+    wrap.style.marginLeft=left+'px'; wrap.style.maxWidth=`calc(100% - ${left}px)`;
+  }
+  W=img.getBoundingClientRect().width;
+  // each column widens until its word starts at its ink; measured again after
+  // each change, since a column's width is its widest cell's
+  for(let pass=0;pass<3;pass++){
+    let moved=false;
+    for(let i=1;i<ws.length;i++){
+      const t=at(i); if(t==null) continue;
+      const short=left+t*W-ws[i].offsetLeft;
+      if(short>0.5){const k=cols[i];   // cols[i] is word i-1's column
+        k.style.width=(ws[i-1].getBoundingClientRect().width+short)+'px'; moved=true}
+    }
+    if(!moved) break;
+  }
+}
+function alignAll(){document.querySelectorAll('.card').forEach(inkAlign)}
+addEventListener('load',alignAll);
+{let t; addEventListener('resize',()=>{clearTimeout(t); t=setTimeout(alignAll,150)})}
 function setTok(c,i,text){const td=tokens(c)[i]; td.dataset.now=text;}
 let ed=null;                       // the word open for typing
 function commit(keep){
@@ -99,7 +145,7 @@ function curCard(){
   if(cur&&document.body.contains(cur)&&live(cur)&&seen(cur)) return cur;
   setCur([...document.querySelectorAll('.card')].filter(live).find(seen)||null); return cur}
 // a ruled card unfolded to change it: its rows, buttons and keys come back
-function unfold(btn){const c=card(btn); c.classList.add('open'); setCur(c);
+function unfold(btn){const c=card(btn); c.classList.add('open'); setCur(c); inkAlign(c);
   // saved on this page since it loaded: the editor already holds that line
   const saved=c.querySelector('tr.saved'); if(saved&&!c.dataset.kept) takeRow(saved)}
 document.addEventListener('keydown',ev=>{
