/* node check.cjs PAGE_DIR : the page at 390 and 1440, light and dark. Exits 1 on any fault. */
const {chromium}=require('playwright'),fs=require('fs'),dir=process.argv[2];
(async()=>{const b=await chromium.launch();let ok=0,bad=0;const t=(c,m)=>{c?ok++:(bad++,console.log('FAIL',m))};
for(const w of [390,1440])for(const scheme of ['light','dark']){const at=`${w} ${scheme}: `,cx=await b.newContext({viewport:{width:w,height:844},colorScheme:scheme}),p=await cx.newPage(),errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{const D={},L={},doc=k=>({set:async v=>{if(window.__down)throw Error('down');D[k]=v;(L[k]||[]).forEach(f=>f(snap(k)))},get:async()=>snap(k),onSnapshot:f=>{(L[k]=L[k]||[]).push(f);f(snap(k))}}),snap=k=>({exists:!!D[k],data:()=>D[k],metadata:{hasPendingWrites:false,fromCache:false}});window.__D=D;window.claude={use:async()=>({doc})}});
 await p.goto('file://'+dir+'/index.html');await p.waitForTimeout(400);
 await p.evaluate(()=>{document.querySelectorAll('details').forEach(d=>d.open=true);document.querySelectorAll('img').forEach(i=>i.loading='eager')});await p.waitForTimeout(900);
 const r=await p.evaluate(()=>{const vis=e=>e.getClientRects().length;return{side:document.documentElement.scrollWidth-innerWidth,img:[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src),small:[...document.querySelectorAll('button,summary,a')].filter(e=>vis(e)&&e.getBoundingClientRect().height<43.5).map(e=>e.textContent),over:[...document.querySelectorAll('main *')].filter(e=>vis(e)&&e.getBoundingClientRect().right>innerWidth+.5).map(e=>e.tagName),
  sec:[...document.querySelectorAll('details.g')].map(g=>[g.querySelector('summary').textContent,+g.querySelector('summary span').textContent,g.querySelectorAll('li').length]),it:document.querySelectorAll('#italics details li').length,n:+document.querySelector('#slips h2 b').textContent}});
 t(r.side<=0,at+'scrolls sideways '+r.side);t(!r.img.length,at+'pictures missing '+r.img);t(!r.small.length,at+'small taps '+r.small.slice(0,3));t(!r.over.length,at+'runs off the side '+r.over.slice(0,3));
 r.sec.forEach(([n,a,c])=>t(a===c,at+`${n} count ${a}, rows ${c}`));t(r.sec.reduce((s,x)=>s+x[2],0)===r.n,at+'total');t(r.it===240,at+'italics listed '+r.it);
 for(const id of ['italics','a419','greek','commas']){const q=p.locator('#'+id),box=()=>q.locator('.two').first().boundingBox();const shown=()=>q.evaluate(e=>[...e.querySelectorAll('.v')].filter(v=>getComputedStyle(v).visibility==='visible').map(v=>v.innerHTML).join());
  const a=await shown(),ba=await box();await q.locator('[data-t=B]').click();const c=await shown(),bb=await box();t(a!==c,at+id+' A and B look the same');t(ba.height===bb.height&&Math.abs(ba.x-bb.x)<1,at+id+' moves');
  await q.locator('.go').click();await p.waitForTimeout(60);t(await p.evaluate(k=>__D['answers/'+k]?.choice,id)==='B'&&/Saved: B/.test(await q.locator('.go').textContent()),at+id+' not saved');}
 await p.evaluate(()=>window.__down=1);await p.locator('#ok').click();await p.waitForTimeout(60);t(/Not saved/.test(await p.locator('#slips>.name').textContent())&&!/Approved/.test(await p.locator('#ok').textContent()),at+'says approved when the store failed');
 await p.evaluate(()=>window.__down=0);await p.locator('#ok').click();await p.waitForTimeout(60);t(await p.evaluate(()=>__D['answers/slips']?.choice)==='all'&&await p.locator('#ok').textContent()==='Approved',at+'approve not saved');
 t(!errs.length,at+errs);await cx.close()}
await b.close();console.log(`${ok} passed, ${bad} failed`);process.exit(bad||!ok?1:0)})();
