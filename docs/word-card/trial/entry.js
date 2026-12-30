// Does opening the LSJ entry move the page or the card? Live site, frame by frame.
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({proxy:process.env.HTTPS_PROXY?{server:process.env.HTTPS_PROXY}:undefined});
const run=async(dev,level,word,late)=>{const n=[dev,level?'level':'plain',word,late?'late':'']. join(' ');
 const c=await b.newContext(dev==='phone'?{viewport:{width:393,height:659},hasTouch:true,isMobile:true}:{viewport:{width:1280,height:900}});
 await c.addInitScript(v=>{localStorage.setItem('reader-level',v);localStorage.setItem('reader-level-notice','1')},level?'1':'0');
 const p=await c.newPage();
 try{await p.goto('https://aristotle.johnhboyer.com/EN/book/6/',{timeout:45000,waitUntil:'domcontentloaded'});await p.waitForSelector('.tok',{timeout:30000});await p.waitForTimeout(3000);
 const view=await p.evaluate(()=>document.querySelector('.b-text')?.dataset.view+' lv:'+(document.querySelectorAll('[style*="transform"]').length));
 const h=await p.evaluateHandle(w=>[...document.querySelectorAll('.tok')].find(x=>x.textContent.trim()===w),word);
 await h.evaluate((e,top)=>{scrollTo(0,scrollY+e.getBoundingClientRect().top-top)},dev==='phone'?430:450);await p.waitForTimeout(900);
 const y0=await h.evaluate(e=>e.getBoundingClientRect().top);await h.evaluate(e=>e.click());await p.waitForSelector('.b-side .b-card-f button',{timeout:15000});await p.waitForTimeout(1500);const y1=await h.evaluate(e=>e.getBoundingClientRect().top);
 if(late)await p.route(/lsj/i,async r=>{await new Promise(x=>setTimeout(x,1500));r.continue()});
 const res=await p.evaluate(async([ms])=>{
  const word=document.querySelector('.tok.active, .tok.tok-active, .tok[aria-current]');
  const seen=(e)=>{const r=e.getBoundingClientRect();return r.bottom>60&&r.top<innerHeight&&r.width};
  const page=[...document.querySelectorAll('.b-text .tok')].filter(seen).slice(0,120).concat([...document.querySelectorAll('.b-text p, .b-text .b-el, .b-text .b-en')].filter(seen).slice(0,40));
  const card=[...document.querySelectorAll('.b-side .b-w, .b-side .b-lem, .b-side .b-gls, .b-side .b-prs li, .b-side .b-card-f button')].slice(0,5).concat(document.querySelector('.b-side'));
  const at=(l)=>l.map(e=>{const r=e.getBoundingClientRect();return[r.left,r.top]});const p0=at(page),c0=at(card),s0=scrollY;
  const go=async(ms)=>{let P=0,C=0,S=0;const t=performance.now();while(performance.now()-t<ms){await new Promise(requestAnimationFrame);at(page).forEach((q,i)=>P=Math.max(P,Math.abs(q[0]-p0[i][0]),Math.abs(q[1]-p0[i][1])));at(card).forEach((q,i)=>C=Math.max(C,Math.abs(q[0]-c0[i][0]),Math.abs(q[1]-c0[i][1])));S=Math.max(S,Math.abs(scrollY-s0))}return{page:+P.toFixed(1),card:+C.toFixed(1),scroll:S}};
  const q=()=>document.querySelector('.b-side .b-card-f button');
  q().click();const open=await go(ms);const len=document.querySelector('.card-entry:not([hidden])')?.textContent.trim().length;q().click();const shut=await go(700);return{watched:page.length,open,entry:len,shut}},[late?4500:2500]);
 console.log(n,'|',view,'| tap moved word',(y1-y0).toFixed(1),JSON.stringify(res));
 }catch(e){console.log(n,'FAIL',e.message.slice(0,200))}await c.close()};
const J=[];for(const d of ['phone','desk'])for(const l of [0,1])for(const [w,t] of [['φρόνησις',0],['νοῦν',1]])J.push([d,l,w,t]);
for(let i=0;i<J.length;i+=4)await Promise.all(J.slice(i,i+4).map(x=>run(...x)));await b.close()})()
