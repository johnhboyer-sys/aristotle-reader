// Taps the outside reviews named, on a phone (26 Dec 2026): the page still scrolling, a finger on the word panel, a
// second word at once, a finger on the page. Serve app/dist, then: NODE_PATH=$(npm root -g) node tap-review.mjs PORT
import {createRequire} from 'node:module'; const {chromium}=createRequire(process.env.NODE_PATH+'/x.js')('playwright'); const b=await chromium.launch(); const B='http://127.0.0.1:'+process.argv[2]; let bad=0,n=0;
const runs=[];for(const lv of ['1','0'])for(const [u] of [['/EN/book/6/'],['/DA/book/2/']])runs.push([lv,u]);
await Promise.all([0,1,2,3].map(async()=>{for(let j;j=runs.shift();){const [lv,u]=j;const c=await b.newContext({viewport:{width:390,height:700},isMobile:true,hasTouch:true});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.addInitScript(lv=>{for(const [k,v] of Object.entries({'reader-view':'both','reader-level':lv,'reader-level-notice':'1','reader-word-links-notice':'1'}))localStorage.setItem(k,v)},lv);
await p.goto(B+u);await p.waitForFunction(()=>document.querySelectorAll('.reader-body .tok').length>500);await p.waitForTimeout(1500);
const r=await p.evaluate(async()=>{const wait=ms=>new Promise(r=>setTimeout(r,ms)),raf=()=>new Promise(r=>requestAnimationFrame(r)),R=e=>e.getClientRects()[0];const all=[...document.querySelectorAll('.greek-col .tok')];const out=[];
const put=async(e,y)=>{for(let q=0;q<14;q++){scrollTo({top:scrollY+R(e).top-y,behavior:'instant'});await raf()}await wait(250)};
const sheet=()=>document.querySelector('.b-side')?.getBoundingClientRect().top??700;const clear=e=>R(e).top>=50&&R(e).bottom<=sheet()+1;const close=async()=>{document.querySelector('.b-side .b-x')?.click();await wait(600)};
for(const f of [.2,.45,.7]){const e=all[Math.floor(all.length*f)];
 await put(e,560);e.click();await wait(1100);out.push(['ordinary',clear(e),Math.round(R(e).bottom),Math.round(sheet())]);await close();
 for(const d of [90,-90]){await put(e,540);e.click();scrollBy({top:d,behavior:'instant'});await wait(1100);out.push(['scrolled '+d,clear(e),Math.round(R(e).bottom),Math.round(sheet())]);await close()}
 for(const d of [40,-40]){await put(e,180);e.click();scrollBy({top:d,behavior:'instant'});await raf();const was=R(e).top;await wait(1100);out.push(['in sight, scrolled '+d,Math.abs(R(e).top-was)<3&&Math.abs(was-180+d)<25,Math.round(was),Math.round(R(e).top)]);await close()}
 await put(e,560);e.click();await wait(70);document.querySelector('.b-side').dispatchEvent(new Event('touchstart',{bubbles:true}));await wait(1100);out.push(['finger on sheet',clear(e),Math.round(R(e).bottom),Math.round(sheet())]);await close();
 await put(e,560);const vis=all.filter(x=>{const t=R(x)?.top;return t>70&&t<400});const o=vis[0];if(!o)out.push(['none',true]);else{e.click();await wait(50);const y=R(o).top;o.click();let lo=1e9;for(let i=0;i<40;i++){await raf();lo=Math.min(lo,R(o).top)}await wait(700);out.push(['second word',clear(o)&&lo>=Math.min(45,y-2),Math.round(R(o).bottom),'lowest '+Math.round(lo),'at click '+Math.round(y)]);await close();}
 await put(e,560);e.click();await wait(60);document.body.dispatchEvent(new Event('touchstart',{bubbles:true}));const y1=R(e).top;await wait(500);out.push(['finger on page stops it',Math.abs(R(e).top-y1)<12,Math.round(y1),Math.round(R(e).top)]);await close();
}return out});
for(const x of r){n++;if(!x[1]){bad++;console.log('FAIL',u,'level',lv,JSON.stringify(x))}}if(errs.length)console.log('ERR',errs);await c.close()}}));await b.close();console.log(process.argv[2],n,'cases',bad,'failed');
