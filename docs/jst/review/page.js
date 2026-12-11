
function card(el){return el.closest('.card')}
function tokens(c){return [...c.querySelectorAll('tr.text td.w')]}
function base(c){return c.dataset.base.trim().split(/\s+/)}   // as Python's split()
function current(c){const b=base(c);return tokens(c).map((td,i)=>td.dataset.now??b[i])}
function lineOf(c){return current(c).map(s=>s.trim()).filter(Boolean).join(' ')}
function refresh(c){
  const b=base(c), now=current(c); let edited=false;
  tokens(c).forEach((td,i)=>{
    const ch=now[i]!==b[i]; edited=edited||ch;
    td.classList.toggle('ed',ch&&now[i]!=='');
    td.classList.toggle('gone',ch&&now[i]==='');
    if(!td.querySelector('input')) td.textContent=(now[i]===''?b[i]:now[i]);
  });
  // a reader's whole line taken that differs from the text only by spacing
  // (the text's doubled space) changes no word, yet is a correction: the
  // line saved is the reader's, single-spaced (Sol, 2026-11-18)
  if(!edited&&c.querySelector('tr.whole')&&lineOf(c)!==c.dataset.base.trim()) edited=true;
  c.querySelector('.will').textContent=edited?lineOf(c):'';
  c.querySelector('.corr').disabled=!edited;
  c.querySelector('.reset').disabled=!edited;
  c.querySelector('.asis').disabled=edited;
  inkAlign(c);
}
// On a wide screen each word sits under its ink (John, 2026-12-11): the picture
// starts so that the first word's ink is over the first word column, and each
// column widens until its word starts where its ink starts.  The words carry
// their ink's place (data-x, a share of the crop's width).  A phone keeps the
// plain layout: its picture is narrower than the words.
const WIDE=900;
function inkAlign(c){
  const img=c.querySelector('img.ink'), wrap=c.querySelector('.inkwrap'),
        tb=c.querySelector('table.rows'), sc=c.querySelector('.scroll'), ws=tokens(c);
  if(!img||!tb||!ws.length) return;
  let cg=tb.querySelector('colgroup');
  if(!cg){cg=document.createElement('colgroup');
    for(let i=0;i<=ws.length;i++) cg.appendChild(document.createElement('col'));
    tb.prepend(cg)}
  const cols=[...cg.children];
  cols.forEach(k=>k.style.width='');
  wrap.style.marginLeft=''; wrap.style.maxWidth=''; wrap.style.transform=''; sc.scrollLeft=0;
  // a folded card, a phone, a line with no word placed on the ink: plain layout
  const at=k=>{const x=ws[k].dataset.x; return x?+x.split(',')[0]:null};
  const k0=ws.findIndex((_,k)=>at(k)!=null);
  if(innerWidth<WIDE||tb.offsetParent===null||!img.naturalWidth||k0<0) return;
  // the picture is set back so the first placed word's ink is over that word;
  // set back, it is narrowed to stay in the card, which rescales it
  let left=0, W=0;
  for(let pass=0;pass<3;pass++){
    W=img.getBoundingClientRect().width; if(!W) return;
    const f=at(k0)*W; let th=ws[k0].offsetLeft;
    if(th<f){cols[k0].style.width=((k0?ws[k0-1].getBoundingClientRect().width:
      ws[0].offsetLeft)+f-th)+'px'; th=ws[k0].offsetLeft}
    left=th-f;
    wrap.style.marginLeft=left+'px'; wrap.style.maxWidth=`calc(100% - ${left}px)`;
  }
  W=img.getBoundingClientRect().width;
  // each column widens until its word starts at its ink.  All places are read
  // first and all widths written after (one layout, not one per word): widening
  // word i-1's column moves word i and every word after it by the same amount.
  // A word whose column is already too wide (a long reading, a retyped word)
  // stays right of its ink: a column is never narrower than its word.
  for(let pass=0;pass<2;pass++){
    const lx=ws.map(w=>w.offsetLeft), wd=ws.map(w=>w.getBoundingClientRect().width);
    const set=[]; let moved=0;
    for(let i=k0+1;i<ws.length;i++){
      const t=at(i); if(t==null) continue;
      const short=left+t*W-(lx[i]+moved);
      if(short>0.5){set.push([i,wd[i-1]+short]); moved+=short}
    }
    if(!set.length) break;
    for(const [i,w] of set) cols[i].style.width=w+'px';   // cols[i] is word i-1's column
  }
}
function alignAll(){document.querySelectorAll('.card').forEach(inkAlign)}
// the picture follows the words when their row is scrolled sideways
document.addEventListener('scroll',ev=>{const sc=ev.target;
  if(!(sc instanceof Element)||!sc.classList.contains('scroll')) return;
  const wrap=card(sc)?.querySelector('.inkwrap');
  if(wrap&&wrap.style.marginLeft) wrap.style.transform=`translateX(${-sc.scrollLeft}px)`},true);
addEventListener('load',alignAll);
// a picture that arrives late (or is reloaded) aligns its own card
document.querySelectorAll('img.ink').forEach(i=>i.addEventListener('load',()=>inkAlign(card(i))));
{let t; addEventListener('resize',()=>{clearTimeout(t); t=setTimeout(alignAll,150)})}
function setTok(c,i,text){const td=tokens(c)[i]; td.dataset.now=text;}
let ed=null;                       // the word open for typing
function commit(keep){
  if(!ed) return; const e=ed; ed=null;
  setTok(e.c,e.i,(keep?e.inp.value:e.val).normalize('NFC').trim());
  e.inp.remove(); e.c.classList.remove('editing'); refresh(e.c);
}
function open_(w){
  commit(true);
  const c=card(w), i=+w.dataset.i, val=current(c)[i];
  const inp=document.createElement('input'); inp.value=val;
  inp.size=Math.max(3,val.length+1);
  inp.setAttribute('autocapitalize','off'); inp.setAttribute('autocorrect','off');
  inp.spellcheck=false;
  w.textContent=''; w.appendChild(inp); ed={c,i,inp,val};
  c.classList.add('editing'); inp.focus();
  inp.addEventListener('keydown',e=>{
    if(e.key==='Enter'){e.preventDefault();commit(true)}
    if(e.key==='Escape'){commit(false)}});
  inp.addEventListener('input',()=>{inp.size=Math.max(3,inp.value.length+1)});
}
function ins(ch){
  if(!ed) return; const el=ed.inp;
  let a=el.selectionStart, b=el.selectionEnd;
  if(a===null||a===undefined){a=b=el.value.length}
  if(ch==='back'){
    if(a!==b){el.value=el.value.slice(0,a)+el.value.slice(b)}
    else if(a>0){let n=a-1; while(n>0&&/\p{M}/u.test(el.value[n])) n--;
      el.value=el.value.slice(0,n)+el.value.slice(a); a=n}
    b=a;
  } else { el.value=el.value.slice(0,a)+ch+el.value.slice(b); a=b=a+ch.length }
  el.size=Math.max(3,el.value.length+1);
  el.focus(); el.setSelectionRange(a,b);
}
// a palette key must not take the focus off the word being typed
document.addEventListener('pointerdown',ev=>{
  if(ev.target.closest('.palette')) ev.preventDefault()});
document.addEventListener('click',ev=>{
  const key=ev.target.closest('.palette .sort');
  if(key){ev.preventDefault();
    if(key.dataset.ch==='ok') commit(true); else ins(key.dataset.ch); return}
  if(ed&&ev.target===ed.inp) return;
  commit(true);
  const c0=card(ev.target); if(c0) setCur(c0);
  const th=ev.target.closest('th.take');
  if(th){takeRow(th.closest('tr')); return;}
  const alt=ev.target.closest('td.alt');
  if(alt){takeCell(alt); refresh(card(alt)); return;}
  const w=ev.target.closest('tr.text td.w');
  if(w) open_(w);
});
function takeCell(alt){const c=card(alt), i=+alt.dataset.i, n=+alt.dataset.n;
  setTok(c,i,alt.dataset.text); for(let k=i+1;k<i+n;k++) setTok(c,k,'');
  alt.classList.add('taken')}
// a reader's whole line in one tap: the text set back, then every cell of
// that row where it differs taken — which leaves exactly the reader's line
function takeRow(tr){const c=card(tr); clear(c);
  tr.querySelectorAll('td.alt').forEach(takeCell); tr.classList.add('whole');
  refresh(c)}
function clear(c){
  tokens(c).forEach(td=>{delete td.dataset.now});
  c.querySelectorAll('td.taken').forEach(t=>t.classList.remove('taken'));
  c.querySelectorAll('tr.whole').forEach(t=>t.classList.remove('whole'))}
function reset(btn){const c=card(btn); clear(c); refresh(c)}
// the card the keys act on: the last one touched (or the one a save moved
// to), if not ruled and on screen; else the first not ruled on screen; else
// none. A key never acts on a card out of sight (Sol, 2026-11-18: scrolled
// from A to B, Enter saved A).
let cur=null;
function setCur(c){if(cur) cur.classList.remove('cur'); cur=c; if(c) c.classList.add('cur')}
function seen(c){const r=c.getBoundingClientRect(),
  top=document.querySelector('header').getBoundingClientRect().bottom;
  return r.bottom>top+40&&r.top<innerHeight-40}
function live(c){return !c.classList.contains('done')||c.classList.contains('open')}
function curCard(){
  if(cur&&document.body.contains(cur)&&live(cur)&&seen(cur)) return cur;
  setCur([...document.querySelectorAll('.card')].filter(live).find(seen)||null); return cur}
// a ruled card unfolded to change it: its rows, buttons and keys come back
function unfold(btn){const c=card(btn); c.classList.add('open'); setCur(c); inkAlign(c);
  // saved on this page since it loaded: the editor already holds that line
  const saved=c.querySelector('tr.saved'); if(saved&&!c.dataset.kept) takeRow(saved)}
document.addEventListener('keydown',ev=>{
  // a held key repeats: one press, one act — never a run of saves (Sol)
  if(ev.repeat||ed||ev.metaKey||ev.ctrlKey||ev.altKey||ev.shiftKey) return;
  const t=ev.target; if(t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA')) return;
  // Enter on a focused button is that button's own press, on its own card
  if(t&&t.tagName==='BUTTON') return;
  const c=curCard(); if(!c) return;
  if(/^[1-9]$/.test(ev.key)){
    const tr=c.querySelector(`tr[data-k="${ev.key}"]`);
    if(tr){ev.preventDefault(); takeRow(tr)}
  } else if(ev.key==='Enter'){
    ev.preventDefault();
    const corr=!c.querySelector('.corr').disabled;
    accept(c.querySelector(corr?'.corr':'.asis'),corr);
  } else if(ev.key==='u'||ev.key==='Escape'){
    ev.preventDefault(); clear(c); refresh(c);
  }
});
// pointing at a word, of the text or of a reader, lights it on the ink
function light(td){
  const c=card(td); unlight(c);    // a word with no place shows none
  const x=td.dataset.x; if(!x) return;
  const [x0,x1]=x.split(',').map(Number);
  const hl=c.querySelector('.hl'); if(!hl) return;
  hl.style.left=(x0*100)+'%'; hl.style.width=((x1-x0)*100)+'%';
  hl.style.display='block';
  const i=+td.dataset.i, n=+(td.dataset.n||1);
  c.querySelectorAll('tr.text td.w').forEach(w=>{const k=+w.dataset.i;
    if(k>=i&&k<i+n) w.classList.add('lit')});
}
function unlight(c){const hl=c.querySelector('.hl'); if(hl) hl.style.display='none';
  c.querySelectorAll('td.lit').forEach(x=>x.classList.remove('lit'))}
// iOS Safari swallows a tap whose hover handler shows or hides anything, so a
// touch screen lights the word on press, never on hover (John, 2026-12-07:
// "taps aren't registering")
if(matchMedia('(hover: hover) and (pointer: fine)').matches){
  document.addEventListener('mouseover',ev=>{
    const td=ev.target.closest('table.rows td[data-i]');
    if(td) light(td); else {const c=card(ev.target); if(c) unlight(c)}});
} else {
  document.addEventListener('pointerdown',ev=>{
    const td=ev.target.closest('table.rows td[data-i]'); if(td) light(td)},{passive:true});
}
async function accept(btn,corrected){
  commit(true);
  const c=card(btn);
  // a word still open when `Accept as is` was tapped has just changed the
  // line: never save the unedited text over it (Grok) — the buttons have
  // switched, and the corrected line is there to accept
  if(!corrected && lineOf(c)!==base(c).join(' ')) return;
  const text=corrected?lineOf(c):c.dataset.base;
  // a server that is down makes fetch throw: said, never swallowed (John,
  // 2026-11-20: "nothing happens" on a stopped server's tab)
  let r;
  try{
    r=await fetch('rule',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({id:c.dataset.sid,text,base:c.dataset.base})});
  }catch(e){alert('NOT SAVED — the server is not answering. Reload once it is back.');return}
  if(!r.ok){alert('NOT SAVED — '+r.status);return}
  let d=c.querySelector('.ruled');
  if(!d){d=document.createElement('div');d.className='ruled';
    c.querySelector('.inkwrap').after(d)}
  d.innerHTML='<b>✓ ruled</b> <span class="la"></span> <button type="button" '+
    'class="change" onclick="unfold(this)">change</button>';
  d.querySelector('span').textContent=text;
  c.querySelector('tr.saved')?.remove(); c.dataset.kept='1';
  c.classList.add('done'); c.classList.remove('open'); count(); inkAlign(c);
  advance(c);
}
// the next card not ruled below this one, never back to one skipped above
// (John, 2026-12-08: "page takes me back to the skipped card"); at the end,
// round to the first left. At once, not smooth: mid-scroll the next card is
// not yet on screen and a key would fall to whichever card is
function advance(c){
  const open=[...document.querySelectorAll('.card:not(.done)')];
  const next=open.find(x=>c.compareDocumentPosition(x)&Node.DOCUMENT_POSITION_FOLLOWING)||open[0];
  if(next){next.scrollIntoView({block:'start'}); setCur(next)}
}
// set a line aside for investigation, its text unruled (John, 2026-12-08)
async function flagLine(btn){
  const c=card(btn); let r;
  try{
    r=await fetch('rule',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({id:c.dataset.sid,flag:true,base:c.dataset.base})});
  }catch(e){alert('NOT SAVED — the server is not answering. Reload once it is back.');return}
  if(!r.ok){alert('NOT SAVED — '+r.status);return}
  let d=c.querySelector('.ruled');
  if(!d){d=document.createElement('div');d.className='ruled';
    c.querySelector('.inkwrap').after(d)}
  d.classList.add('flagged');
  d.innerHTML='<b>⚑ flagged</b> <button type="button" class="change" onclick="unfold(this)">change</button>';
  c.querySelector('tr.saved')?.remove();
  c.classList.add('done'); c.classList.remove('open'); count(); inkAlign(c);
  advance(c);
}
function count(){const all=document.querySelectorAll('.card').length,
  done=document.querySelectorAll('.card.done').length;
  document.getElementById('n').textContent=done+' of '+all+' lines ruled'}
count();
// a reload opens at the first card not ruled (John, 2026-11-18) — once the
// images above it have loaded, or they push it down after the scroll; never
// once the reader has scrolled, typed or tapped (Sol)
{const first=document.querySelector('.card:not(.done)'); let touched=false;
 for(const t of ['wheel','touchstart','pointerdown','keydown'])
   addEventListener(t,()=>{touched=true},{capture:true,once:true});
 if(first){setCur(first);
   addEventListener('load',()=>{if(!touched&&cur===first) first.scrollIntoView({block:'start'})})}}
