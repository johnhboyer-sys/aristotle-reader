(P)=>{ // drawn over the real page for the design pictures only
const st=document.createElement('style');st.textContent=`
:root{--wl-fill:#f1dc98;--wl-gold:#a87c10;--wl-red:#b42419}
:root[data-theme=dark]{--wl-fill:#5a4917;--wl-gold:#d9ad3c;--wl-red:#ff7b70}
.reader-body.mk-on .line-text,.reader-body.mk-on .overlay-prose{color:color-mix(in srgb,var(--ink) 30%,transparent)}
.reader-body.mk-on .ctx{color:var(--ink)}
.reader-body .tok.lit,.reader-body :is(.w,.gp).lit{background:var(--wl-fill);border-radius:2px;color:var(--ink)}
.reader-body :is(.w,.gp).loose{box-shadow:inset 0 -2px 0 var(--wl-gold);color:var(--ink)}
.reader-body :is(.w,.gp).sup{text-decoration:underline dashed var(--wl-gold) 2px;text-underline-offset:4px;color:var(--ink)}
.reader-body .tok.src{box-shadow:inset 0 -2px 0 var(--wl-red);color:var(--ink)!important;background:var(--wl-fill)!important}
.wl-key{display:grid;gap:8px;margin:0;color:var(--ink);font:400 17px/1.35 var(--read)}
.wl-key div{display:grid;grid-template-columns:auto 1fr;gap:12px;align-items:baseline;justify-content:start}
.wl-key dt{justify-self:start}.wl-key dd{margin:0;font:400 14.5px/1.35 var(--sans);color:var(--mid)}
.k1{background:var(--wl-fill);border-radius:2px;padding:0 1px}.k2{box-shadow:inset 0 -2px 0 var(--wl-gold)}.k3{text-decoration:underline dashed var(--wl-gold) 2px;text-underline-offset:4px}
.wl-more{display:inline-flex;align-items:center;min-height:44px;color:var(--ink);font:500 14.5px/1 var(--sans);text-decoration:underline!important;text-decoration-color:var(--red-ink)!important;text-decoration-thickness:2px!important;text-underline-offset:.32em}
.wl-edge{position:fixed;z-index:30;min-height:44px;padding:0 14px;background:var(--wl-fill);color:var(--ink);border:1px solid var(--ink);font:500 16px/1 var(--sans)}
.wl-strip{position:fixed;left:0;right:0;bottom:0;z-index:30;background:var(--paper);border-top:1px solid var(--ink);display:flex;align-items:center;gap:20px;padding:4px 4px 4px 16px;font:400 17px/1.3 var(--read)}
.wl-strip span{white-space:nowrap}.wl-strip button{margin-left:auto;min-width:44px;min-height:44px;border:0;background:none;font:500 15px var(--sans)}
.b-aa .wl-row span::before{flex:none}
#dev-toolbar,astro-dev-toolbar{display:none!important}
`;document.head.append(st);document.querySelector('astro-dev-toolbar')?.remove();
const rb=document.querySelector('.reader-body');if(!rb)return;
const gap=x=>{const e=document.createElement('span');e.className='gp';e.textContent=x;return e};const RX=/[A-Za-z’'-]+/g,T={},W={},GS={},ES={};
for(const row of rb.querySelectorAll('.seg-row[data-chapter]')){const c=row.dataset.chapter;if(!P[c])continue;
 T[c]=(T[c]||[]);T[c].push(...row.querySelectorAll('.greek-col .tok'));W[c]=W[c]||[];
 const col=row.querySelector('.english-col');const tw=document.createTreeWalker(col,NodeFilter.SHOW_TEXT);const ns=[];while(tw.nextNode()){const n=tw.currentNode;if(!n.parentElement.closest('.bk-num,.fn-marker,.eng-table')&&n.parentElement.closest('.overlay-prose'))ns.push(n)}
 for(const n of ns){const f=document.createDocumentFragment();let p=0;const s=n.data;for(const m of s.matchAll(RX)){if(m.index>p)f.append(gap(s.slice(p,m.index)));const e=document.createElement('span');e.className='w';e.textContent=m[0];f.append(e);W[c].push(e);p=m.index+m[0].length}if(p<s.length)f.append(gap(s.slice(p)));n.replaceWith(f)}
 let k=0;ES[c]=W[c].map((e,i)=>{const r=document.createRange();const nx=W[c][i+1];r.setStartAfter(e);nx?r.setEndBefore(nx):r.setEndAfter(col.lastChild);const v=k;if(/[.?!]/.test(r.toString()))k++;return v});
 k=0;GS[c]=T[c].map((e,i)=>{const v=k;const L=e.closest('.line-text'),r=document.createRange();r.setStartAfter(e);r.setEndAfter(L.lastChild);const a=r.toString();if(/^\s*[.·;·;]/.test(a))k++;return v});
 if(W[c].length!==P[c].n)console.log('COUNT',c,W[c].length,P[c].n)}
const all=[...rb.querySelectorAll('.w,.gp')],ix=new Map(all.map((e,i)=>[e,i]));const prevW=g=>{const e=all[ix.get(g)-1];return e?.classList.contains('w')?e:null},nextW=g=>{const e=all[ix.get(g)+1];return e?.classList.contains('w')?e:null};
window.WL={P,T,W,light(c,form,nth=0){const i=T[c].map((e,i)=>e.textContent.replace(/[’ʼ']/g,'’')===form?i:-1).filter(i=>i>=0)[nth];const u=P[c].u.find(u=>u[0].includes(i));
 const g=new Set(u[0].map(t=>GS[c][t])),es=new Set([...u[1],...u[2],...u[3]].map(w=>ES[c][w]));
 T[c].forEach((e,i)=>g.has(GS[c][i])&&e.classList.add('ctx'));W[c].forEach((e,i)=>es.has(ES[c][i])&&e.classList.add('ctx'));
 u[0].forEach(t=>T[c][t].classList.add('lit'));u[1].forEach(w=>W[c][w].classList.add('lit'));u[2].forEach(w=>W[c][w].classList.add('loose'));u[3].forEach(w=>W[c][w].classList.add('sup'));
 for(const g of rb.querySelectorAll('.gp')){const a=g.previousElementSibling,b=g.nextElementSibling;const pa=prevW(g),nb=nextW(g);if(pa?.classList.contains('ctx'))g.classList.add('ctx');if(pa&&nb&&/^\s+$/.test(g.textContent))for(const k of['lit','loose','sup'])if(pa.classList.contains(k)&&nb.classList.contains(k))g.classList.add(k)}
 T[c][i].classList.add('src');rb.classList.add('mk-on');document.querySelectorAll('.gkp').forEach(e=>e.replaceWith(...e.childNodes));this.src=T[c][i];this.en=[...u[1],...u[2],...u[3]].map(w=>W[c][w]);return this.en.map(e=>e.textContent).join(' ')},
 clear(){rb.classList.remove('mk-on');rb.querySelectorAll('.lit,.loose,.sup,.src,.ctx').forEach(e=>e.classList.remove('lit','loose','sup','src','ctx'));document.querySelector('.wl-edge')?.remove()},
 key(){return `<dl class="wl-key"><div><dt><span class="k1">art</span></dt><dd>Literal: the Greek word’s own meaning</dd></div><div><dt><span class="k2">or applied science</span></dt><dd>Loose: the translator’s phrasing</dd></div><div><dt><span class="k3">the activity</span></dt><dd>Supplied: added in English</dd></div></dl><a class="wl-more" href="#">About Greek–English word links</a>`},
 row(name,on,where,key){const aa=document.querySelector('.b-aa');const h=`<div class="wl-block"><label class="b-chk wl-row"><input type="checkbox" ${on?'checked':''}><span>${name}</span></label>${on&&key?this.key():''}</div>`;
  if(where==='top')aa.querySelector('.b-seg').insertAdjacentHTML('afterend',h);else{const lv=[...aa.querySelectorAll('.b-chk')].find(x=>/Level/.test(x.textContent));lv.insertAdjacentHTML('beforebegin',h)}},
 menu(){for(const b of document.querySelectorAll('.b-pick button'))if(/Ostwald/.test(b.textContent))b.insertAdjacentHTML('beforeend','<small style="color:var(--red-ink);margin-top:2px;line-height:1.25">Greek–English word links (experimental)</small>')},
 note(t){const g=document.querySelector('.b-new-go');g.textContent=t},
 edge(c){const e=document.createElement('button');e.className='wl-edge';const r=document.querySelector('.english-col').getBoundingClientRect();const y=this.en[0].getBoundingClientRect().top;e.textContent=(y>0?'↓ ':'↑ ')+this.en.slice(0,3).map(x=>x.textContent).join(' ');e.style.left=Math.max(12,r.left+8)+'px';y>0?e.style.bottom='16px':e.style.top='64px';document.body.append(e)}};
}
