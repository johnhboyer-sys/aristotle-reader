// The phone's word card in the real reader (astro dev on :4400, or BASE=...), on the Ethics with the reviewed tables applied.
// Chromium: it shows no rubber-band bounce and no pull-down gesture. Word links are off on the site, so they are tested in
// shared/__tests__/reader-word-links.test.ts. Exits 1 on any failure, or if a part did not run.
const {chromium}=require('playwright');const BASE=process.env.BASE||'http://localhost:4400',OUT=process.argv[2]||'.';
(async()=>{
const b=await chromium.launch({proxy:process.env.HTTPS_PROXY?{server:process.env.HTTPS_PROXY,bypass:'localhost'}:undefined});
let bad=0;const ran={};
const say=(part,ok,...a)=>{ran[part]=(ran[part]||0)+1;if(!ok)bad++;if(!ok||process.env.V)console.log(ok?'ok ':'BAD',part+':',...a)};
const open=async(ls={},vp={width:402,height:700},late)=>{
  const c=await b.newContext({viewport:vp,isMobile:true,hasTouch:true,serviceWorkers:'block'});      // or it answers before any delay here can
  await c.addInitScript(o=>{for(const k in o)localStorage.setItem(k,o[k])},{'reader-trans-EN':process.env.TRANS||'ross','reader-level-notice':'1','reader-word-links-notice':'1',...ls});
  const p=await c.newPage();p.on('pageerror',e=>say('page',false,'error',e.message));
  let go;const gate=new Promise(r=>{go=r});p.go=go;                      // `hold`: kept back until p.go()
  if(late)await p.route(late.hold||late,async r=>{await(late.hold?gate:new Promise(x=>setTimeout(x,900)));r.continue()});
  await p.goto(process.env.PAGE||BASE+'/EN/book/6/',{waitUntil:'domcontentloaded'});
  await p.waitForFunction(()=>document.querySelectorAll('.tok').length>4000&&!document.querySelector('astro-island[ssr]'),{timeout:45000});
  await p.waitForTimeout(2000);p.cdp=await c.newCDPSession(p);return p};
const swipe=async(p,sel,d,end='touchEnd',wait=450)=>{const g=await p.evaluate(s=>{const r=document.querySelector(s).getBoundingClientRect();return[r.left+Math.min(60,r.width/2),r.top+Math.min(12,r.height/2)]},sel);
  const ev=(t,y)=>p.cdp.send('Input.dispatchTouchEvent',{type:t,touchPoints:/End|Cancel/.test(t)?[]:[{x:g[0],y}]});
  await ev('touchStart',g[1]);for(let i=1;i<7;i++){await ev('touchMove',g[1]+d*i/6);await p.waitForTimeout(14)}await ev(end);if(wait)await p.waitForTimeout(wait)};
// puts a word at y (with Level columns on, a scroll does not move the Greek one for one), taps it, and follows the page
const tapAt=(p,w,y,ms=1500)=>p.evaluate(async([w,y,ms])=>{
  const t=[...document.querySelectorAll('.tok')].filter(x=>x.textContent.trim()===w).at(-1),top=()=>t.getClientRects()[0].top;
  for(let i=0;i<20;i++){const d=top()-y;if(Math.abs(d)<4)break;scrollBy(0,d);await new Promise(r=>setTimeout(r,60))}
  await new Promise(r=>setTimeout(r,450));const was=top(),s0=scrollY;t.click();
  const path=[],t0=performance.now();let ready=0;
  while(performance.now()-t0<ms){await new Promise(requestAnimationFrame);path.push([performance.now()-t0,scrollY]);if(!ready&&document.querySelector('.b-sheet')?.getAttribute('aria-busy')==='false')ready=performance.now()-t0}
  let moves=0,going=false,last=s0,quiet=0;for(const[at,s]of path){if(Math.abs(s-last)>.4){if(!going){moves++;going=true}quiet=at}else if(going&&at-quiet>120)going=false;last=s}
  const r=t.getClientRects()[0],c=document.querySelector('.b-sheet').getBoundingClientRect(),h=document.querySelector('.b-rh');
  return{was:Math.round(was),now:Math.round(r.top),foot:Math.round(r.bottom),card:Math.round(c.top),head:h.classList.contains('b-rh-away')?0:h.offsetHeight,scrolled:Math.round(scrollY-s0),moves,ready:Math.round(ready),early:Math.round(Math.max(0,...path.filter(x=>x[0]<ready-20).map(x=>Math.abs(x[1]-s0))))}},[w,y,ms]);
const shut=async p=>{await p.evaluate(()=>document.querySelector('.b-sheet .b-x')?.click());await p.waitForTimeout(450)};
const words=p=>p.evaluate(()=>[...document.querySelectorAll('.b-sheet .b-sh-row b')].map(e=>e.textContent.normalize('NFC')));
// every frame while the entry opens (late), stands and closes: the page, the sheet, and each thing in the sheet
const still=(p,ms)=>p.evaluate(async ms=>{
  const q=s=>[...document.querySelectorAll(s)];
  const page=q('.b-text .tok, .b-text .bk-seg, .b-text .b-ln').filter(e=>{const r=e.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight});
  const own=q('.b-sheet, .b-sheet .b-x, .b-sh-row, .b-sh-l, .b-sh-l b, .b-sh-l i, .b-sh-p, .b-sh-p span, .b-sh-f, .b-sh-lsj, .b-sh-f a, .b-sh-n, .b-sh-n button');
  const W=page.concat(own),at=()=>W.map(e=>{const r=e.getBoundingClientRect();return[r.left,r.top,r.right]}),p0=at(),s0=scrollY;let M=0,who='';
  const see=async(ms,done=()=>true)=>{const t=performance.now();while(performance.now()-t<ms||!done()&&performance.now()-t<6000){await new Promise(requestAnimationFrame);at().forEach((a,i)=>{const d=Math.max(...a.map((v,k)=>Math.abs(v-p0[i][k])));if(d>M){M=d;who=W[i].className||W[i].tagName}})}};
  const k=document.querySelector('.b-sh-lsj');k.click();await see(ms,()=>document.querySelector('.b-sh-entry').textContent.length>250);const e=document.querySelector('.b-sh-entry'),r=e.getBoundingClientRect(),len=e.textContent.length;k.click();await see(300);
  return{moved:+M.toFixed(2),who,scroll:scrollY-s0,page:page.length,own:own.length,len,top:Math.round(r.top)}},ms);
const jobs=[];
for(const [name,level] of [['plain','0'],['level','1']])jobs.push(async()=>{
  const p=await open({'reader-level':level},undefined,/lsj|grc-/i);
  say(name,(await p.evaluate(()=>document.querySelectorAll('.lc-row').length)>0)===(level==='1'),'Level columns is',level==='1'?'on':'off');
  for(const [w,want] of [['φρόνησις',['φρόνησις']],['νοῦν',['νόος','νέω']]])for(const y of [120,330,640]){
    const r=await tapAt(p,w,y);
    say(name,r.now>=r.head-1&&r.foot<=r.card+1&&r.moves<=1,w,y,'in sight, in one movement at most',JSON.stringify(r));
    if(y===120)say(name,Math.abs(r.scrolled)<2,w,'no needless scroll',r.scrolled);
    say(name,JSON.stringify(await words(p))===JSON.stringify(want),w,'lists',JSON.stringify(await words(p)));
    const s=await still(p,1500);say(name,s.moved<=.5&&s.scroll===0&&s.len>250&&s.top>=r.head&&s.page>20&&s.own>9,w,y,'still',JSON.stringify(s));
    const y0=await p.evaluate(()=>scrollY);await shut(p);const d=await p.evaluate(()=>[scrollY,!!document.querySelector('.b-sheet')]);
    say(name,Math.abs(d[0]-y0)<2&&!d[1],w,y,'closing moves nothing',d[0]-y0)}
  if(level==='0'){await tapAt(p,'φρόνησις',300);await p.screenshot({path:OUT+'/one.png'});await p.click('.b-sh-lsj');await p.waitForTimeout(2200);await p.screenshot({path:OUT+'/entry.png'})}
  await p.close()});
for(const level of ['0','1'])jobs.push(async()=>{const part='late word, level '+level;          // the analysis itself arrives some seconds after the tap (the reader fetches it ahead)
  const late={hold:/analyses\.json/};const p=await open({'reader-level':level},{width:402,height:640},late);
  setTimeout(p.go,5000);const r=await tapAt(p,'νοῦν',590,7000);
  say(part,r.ready>1000&&r.early<2&&r.moves===1&&r.foot<=r.card+1,JSON.stringify(r));await p.close();
  const q=await open({'reader-level':level},{width:402,height:640},late);                             // the reader scrolls meanwhile: it is theirs
  setTimeout(q.go,4500);const o=await q.evaluate(async()=>{const t=[...document.querySelectorAll('.tok')].filter(x=>x.textContent.trim()==='νοῦν').at(-1);for(let i=0;i<20;i++){const d=t.getClientRects()[0].top-590;if(Math.abs(d)<4)break;scrollBy(0,d);await new Promise(r=>setTimeout(r,60))}t.click();await new Promise(r=>setTimeout(r,700));dispatchEvent(new WheelEvent('wheel',{deltaY:-60,bubbles:true}));scrollBy(0,-60);await new Promise(r=>setTimeout(r,80));const s=scrollY;await new Promise(r=>setTimeout(r,6000));return[Math.round(scrollY-s),document.querySelector('.b-sheet')?.getAttribute('aria-busy')]});
  say(part,Math.abs(o[0])<2&&o[1]==='false','a scroll meanwhile is left alone',JSON.stringify(o));await q.close()});
jobs.push(async()=>{const p=await open();const st=()=>p.evaluate(()=>[!!document.querySelector('.b-sheet'),!!document.querySelector('.b-sh-entry'),Math.round(scrollY)]),S='swipe';
  for(const [name,sel,d,want,end] of [['down on the words','.b-sh-l',60,[false,false]],['down on the bottom row','.b-sh-f',40,[false,false]],['taken over','.b-sh-l',40,[false,false],'touchCancel'],['up','.b-sh-l',-60,[true,true]]]){
    await tapAt(p,'φρόνησις',300);const y=(await st())[2];await swipe(p,sel,d,end);const r=await st();say(S,r[0]===want[0]&&r[1]===want[1]&&Math.abs(r[2]-y)<2,name,JSON.stringify(r),'page',r[2]-y)}
  await p.waitForTimeout(1500);const y=(await st())[2];await swipe(p,'.b-sh-entry',90);const r=await st();say(S,r[0]&&!r[1]&&r[2]===y,'down on the entry closes it alone',JSON.stringify(r));
  const q=await p.evaluate(()=>{const c=document.querySelector('.b-sheet').getBoundingClientRect().top;for(let y=90;y<c-20;y+=7)for(let x=230;x<390;x+=9){const e=document.elementFromPoint(x,y);if(e&&e.closest('.b-ec')&&!e.closest('a,button'))return[x,y]}});
  await p.touchscreen.tap(...q);await p.waitForTimeout(500);say(S,!(await st())[0],'a tap on the English closes it');
  // swiped away, and another word tapped before it is gone
  await tapAt(p,'φρόνησις',300);await swipe(p,'.b-sh-l',40,'touchEnd',0);
  const over=await p.evaluate(async()=>{const l=[...document.querySelectorAll('.tok')],a=document.querySelector('.tok.active'),n=l[l.indexOf(a)+1];n.click();await new Promise(r=>setTimeout(r,900));const s=document.querySelector('.b-sheet');return[s?.getAttribute('aria-label')==='Word: '+n.textContent,s?.style.transform]});say(S,over[0]&&!over[1],'the next word stays',JSON.stringify(over));await shut(p);
  await tapAt(p,'φρόνησις',300);const near=await p.evaluate(()=>{const l=[...document.querySelectorAll('.tok')],i=l.indexOf(document.querySelector('.tok.active'));return[1,2,1].map(d=>l[i+d].textContent)});
  const got=[];for(const l of ['Next word','Next word','Previous word']){await p.click(`[aria-label="${l}"]`);await p.waitForTimeout(700);got.push(await p.evaluate(()=>document.querySelector('.b-sheet').getAttribute('aria-label').slice(6)))}
  say('step',JSON.stringify(got)===JSON.stringify(near),JSON.stringify(got),JSON.stringify(near));await p.close()});
for(const [fs,vp] of [[1.4,{width:402,height:700}],[.75,{width:402,height:700}],[1,{width:320,height:568}],[1.4,{width:320,height:640}]])jobs.push(async()=>{const part=`size ${fs} at ${vp.width}`;
  const p=await open({'reader-fs-EN':String(fs)},vp);
  for(const [w,rows] of [['οὗ',4],['φρόνησις',1]]){const r=await tapAt(p,w,300);
    const o=await p.evaluate(()=>{const s=document.querySelector('.b-sheet'),q=x=>[...s.querySelectorAll(x)];return{off:q('button,a,b,i,.b-sh-p span').filter(e=>{const r=e.getBoundingClientRect();return r.left<0||r.right>innerWidth+.5}).length,wide:document.documentElement.scrollWidth>innerWidth,small:q('button,a').filter(e=>e.offsetHeight<44||e.offsetWidth<40).length,rows:q('.b-sh-row').length,pct:Math.round(s.offsetHeight/innerHeight*100)}});
    say(part,!o.off&&!o.wide&&!o.small&&o.rows===rows&&o.pct<=50&&r.foot<=r.card+1,w,JSON.stringify(o),JSON.stringify(r));
    if(rows===1){const s=await still(p,1500);say(part,s.moved<=.5&&s.own>9,w,'still',JSON.stringify(s))}
    await p.screenshot({path:`${OUT}/fs${fs}-${vp.width}-${rows}.png`});await shut(p)}
  await p.close()});
// the entry's own buttons: a long entry (λόγος) turns from one numeral to another, and the page and the card stay (John, 1 Jan 2027)
jobs.push(async()=>{const p=await open();await p.evaluate(async()=>{const t=[...document.querySelectorAll('.tok')].find(x=>/^λόγο[νς]$/.test(x.textContent.normalize('NFC')));for(let i=0;i<20;i++){const d=t.getClientRects()[0].top-150;if(Math.abs(d)<4)break;scrollBy(0,d);await new Promise(r=>setTimeout(r,60))}t.click()});
  await p.waitForSelector('.b-sh-lsj');await p.waitForTimeout(600);await p.tap('.b-sh-lsj');await p.waitForSelector('.b-sh-entry .t8-tabs',{timeout:20000});const y=await p.evaluate(()=>scrollY);
  for(const d of ['II','V','I']){await p.locator(`.b-sh-entry .t8-tabs [data-div="${d}"]`).tap({timeout:4000});await p.waitForTimeout(200);
    const o=await p.evaluate(()=>[[...document.querySelectorAll('.b-sh-entry .t8-division')].filter(e=>e.offsetHeight).map(e=>e.dataset.div).join(),scrollY,!!document.querySelector('.b-sheet')]);say('numerals',o[0]===d&&o[1]===y&&o[2],d,JSON.stringify(o))}
  await p.close()});
jobs.push(async()=>{const p=await open({},{width:780,height:390});await p.evaluate(()=>[...document.querySelectorAll('.tok')].find(x=>x.textContent==='φρόνησις').click());await p.waitForSelector('.b-side .b-card',{timeout:8000}).catch(()=>{});say('sideways',await p.evaluate(()=>!document.querySelector('.b-sheet')&&!!document.querySelector('.b-side .b-card')),'keeps the side panel');await p.close()});
// three pages at a time: more, and a busy machine fails the timings
const todo=jobs.slice();await Promise.all([0,1,2].map(async()=>{for(let j;(j=todo.shift());)await j().catch(e=>say('crash',false,e.message.slice(0,300)))}));
const want={plain:27,level:27,'late word, level 0':2,'late word, level 1':2,swipe:7,step:1,'size 1.4 at 402':3,'size 0.75 at 402':3,'size 1 at 320':3,'size 1.4 at 320':3,sideways:1,numerals:3};
for(const k in want)if((ran[k]||0)!==want[k]){bad++;console.log('BAD',k,'ran',ran[k]||0,'of',want[k])}
console.log(Object.values(ran).reduce((a,x)=>a+x,0),'checks,',bad,'bad');await b.close();process.exitCode=bad?1:0})()
