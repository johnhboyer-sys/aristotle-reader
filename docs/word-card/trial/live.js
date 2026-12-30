// Measures the live word card. One page per word, all at once.
const {chromium}=require('playwright');const out=process.argv[2];
(async()=>{const b=await chromium.launch({proxy:process.env.HTTPS_PROXY?{server:process.env.HTTPS_PROXY}:undefined});
const c=await b.newContext({viewport:{width:393,height:659},hasTouch:true,isMobile:true,deviceScaleFactor:1});
const p=await c.newPage();await p.goto('https://aristotle.johnhboyer.com/EN/book/6/',{timeout:45000,waitUntil:'domcontentloaded'}).catch(e=>console.log(e.message));
console.log(p.url());await p.waitForSelector('.tok',{timeout:30000});await p.waitForTimeout(2500);
console.log(await p.evaluate(()=>{const t=[...document.querySelectorAll('.tok')];return t.length+' '+t.slice(0,30).map(x=>x.textContent).join(' ')+' | '+t[0].outerHTML+' | '+document.querySelector('.b-text')?.className+' '+document.querySelector('.b-text')?.dataset.view}));
await p.screenshot({path:out+'/closed.png'});
const w=p.locator('.tok',{hasText:'τυγχάνομεν'}).first();await w.scrollIntoViewIfNeeded();const y0=await w.evaluate(e=>e.getBoundingClientRect().top);
await w.tap();const fr=[];for(let i=0;i<8;i++){fr.push(await p.evaluate(()=>{const s=document.querySelector('.b-side');return s?[Math.round(s.getBoundingClientRect().top),getComputedStyle(s).animationName,getComputedStyle(s).transitionDuration]:null}));await p.waitForTimeout(50)}
await p.waitForTimeout(1500);console.log(JSON.stringify(fr));
console.log(JSON.stringify(await p.evaluate(()=>{const s=document.querySelector('.b-side'),r=s.getBoundingClientRect();return{h:r.height,vh:innerHeight,parts:[...s.querySelectorAll('.b-side-h,.b-w,.b-loc,.b-x,.b-card,.b-lem,.b-gls,.b-prs,.b-card-f,.b-card-f button,.b-card-f a,.b-keys,.b-keys button')].map(e=>{const q=e.getBoundingClientRect();return[e.className||e.tagName,Math.round(q.top-r.top),Math.round(q.width),Math.round(q.height),e.textContent.slice(0,60)]})}})));
console.log('word y',y0,await w.evaluate(e=>e.getBoundingClientRect().top));await p.screenshot({path:out+'/tyg.png'});
// does a tap on the text (not a Greek word) close it?
const before=await p.evaluate(()=>{const e=document.elementFromPoint(300,90);return e.className+'|'+e.tagName});await p.touchscreen.tap(300,90);await p.waitForTimeout(400);console.log('tap on',before,'open after:',await p.locator('.b-side').count());
await p.context().storageState({path:out+'/state.json'});await b.close()})().catch(e=>{console.log(e.message);process.exit(1)})
