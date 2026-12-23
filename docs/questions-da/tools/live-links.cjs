// node live-links.cjs [part of parts]: opens a spread of the page's links on the live site; the cited line must be tinted and on screen
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const d=JSON.parse(fs.readFileSync(__dirname+'/../page/questions.json'));const L={};d.lines.forEach(l=>L[l.i]=l);
const refs=[...new Set(d.q.flatMap(q=>[...q.raised,...q.views,...q.answers].map(r=>L[r.from].b+' '+L[r.from].l)))];
const pick=[...new Set([...refs.filter((_,i)=>i%16===0),'1 407a17','1 411a24','3 424b22','3 430b20','2 416b25','3 434a30','2 412a3'])];const b=await chromium.launch();let bad=0;
const one=async(r,w,h)=>{const [bk,l]=r.split(' ');const c=await b.newContext({viewport:{width:w,height:h},ignoreHTTPSErrors:true}),p=await c.newPage();await p.goto(`https://aristotle.johnhboyer.com/DA/book/${bk}/#${l}`);await p.waitForTimeout(4500);
const want=d.lines.find(x=>x.l===l).g.match(/[^\W\d_\s]*[Ͱ-Ͽἀ-῿]+/g).slice(0,2).join(' ');const o=await p.evaluate(w=>{const n=s=>s.normalize('NFC').replace(/[^Ͱ-Ͽἀ-῿ ]/g,'').replace(/\s+/g,' ');return [...document.querySelectorAll('.greek-line')].filter(e=>getComputedStyle(e).backgroundColor==='rgb(243, 226, 164)').map(e=>[n(e.textContent).includes(n(w)),Math.round(e.getBoundingClientRect().top)])},want);
if(!o.some(x=>x[0]&&x[1]>=0&&x[1]<h-20)){bad++;console.log(r,w,want,JSON.stringify(o))}await c.close()};
const jobs=pick.map((r,i)=>[r,...(i%2?[390,844]:[1280,800])]);jobs.push(['1 407a17',390,844],['1 411a24',390,844]);
for(let i=0;i<jobs.length;i+=8)await Promise.all(jobs.slice(i,i+8).map(j=>one(...j)));console.log(jobs.length,'opened of',refs.length,'places;',bad,'wrong');await b.close();process.exit(bad?1:0)})()
