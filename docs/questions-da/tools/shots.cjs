// node shots.cjs <out folder> : the page at phone and desktop size, light and dark; fails on script errors, sideways scroll, small tap targets, dead behaviour
const {chromium}=require('playwright');const out=process.argv[2];(async()=>{const b=await chromium.launch();let bad=0;const no=m=>{bad++;console.log('FAIL',m)};
await Promise.all([['m',390,844],['s',360,640],['d',1280,800]].flatMap(([n,w,h])=>['light','dark'].map(async cs=>{const c=await b.newContext({viewport:{width:w,height:h},colorScheme:cs,ignoreHTTPSErrors:true,deviceScaleFactor:n==='s'?1:1.5});const p=await c.newPage(),t=n+'-'+cs;p.on('pageerror',e=>no(t+' '+e.message));
await p.goto('http://localhost:8931/',{waitUntil:'networkidle'});await p.waitForSelector('.q');await p.screenshot({path:`${out}/${t}-top.png`});
const wide=async k=>{const x=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);if(x>0)no(`${t} ${k}: ${x}px sideways`)};await wide('top');
const q=p.locator('#b-soul-apart-from-body');await q.click();if(await q.getAttribute('aria-expanded')!=='true')no(t+' does not open');await q.scrollIntoViewIfNeeded();
await p.locator('#soul-apart-from-body .sh').nth(1).click();if(!await p.locator('#soul-apart-from-body mark').count())no(t+' no marked words');await wide('open');
await p.locator('#soul-apart-from-body').screenshot({path:`${out}/${t}-open.png`});
const small=await p.evaluate(()=>[...document.querySelectorAll('button,a.ref,summary,.see a')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43.5).map(e=>e.className+e.id+':'+e.textContent.slice(0,20)));if(small.length)no(t+' small targets '+small.slice(0,5));
await p.click('#w-all');const all=await p.locator('.q').count();if(all<100)no(t+' all shows '+all);await wide('all');
await p.click('#s-2');const open=await p.locator('.q').count(),said=+(await p.textContent('#s-2')).match(/\d+/)[0];if(open!==said)no(`${t} filter ${open} vs ${said}`);await p.click('#s-2');
await p.fill('#find','democritus');const f=await p.locator('.q').count();if(!f||f>20)no(t+' search '+f);await p.fill('#find','');
if(n!=='s'&&cs==='light'){await p.click('#w-all');const ids=await p.evaluate(()=>[...document.querySelectorAll('.q')].map(e=>e.id));for(const i of ids)await p.click('#b-'+i);await wide('everything open')}
else{await p.click('#w-main');await p.screenshot({path:`${out}/${t}-main.png`})}
await p.click('#v-changes');await p.waitForTimeout(300);if(!/Not saved/.test(await p.textContent('#said')))no(t+' claims to save with no store');await p.locator('#verdict').screenshot({path:`${out}/${t}-verdict.png`});
await p.evaluate(()=>{location.hash='light'});await p.waitForTimeout(200);if(await p.locator('#b-light').getAttribute('aria-expanded')!=='true')no(t+' link to a question');
await c.close()})));await b.close();console.log(bad?bad+' failures':'all checks pass');process.exit(bad?1:0)})()
