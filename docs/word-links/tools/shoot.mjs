import { createRequire } from 'module';import fs from 'fs';const {chromium}=createRequire(process.env.PW_FROM||'/opt/x.js')('playwright');
const S=process.argv[2],only=process.argv[3];const P=JSON.parse(fs.readFileSync(S+'/proto.json'));const src=fs.readFileSync(S+'/proto.js','utf8');
const b=await chromium.launch();const PH={width:402,height:714},LS={width:714,height:402},DK={width:1280,height:800};
const J=[];const add=(n,vp,url,seen,fn)=>J.push([n,vp,url,seen,fn]);const R='/EN/book/1/';
const w=(p,t=350)=>p.waitForTimeout(t);const aa=async p=>{await p.click('[data-aa]');await w(p)};
for(const [k,vp] of [['ph',PH],['dk',DK]]){
 add(k+'-note',vp,R,false,async p=>{await p.evaluate(()=>WL.note('New in Aa: Word links'))});
 add(k+'-note2',vp,R,false,async p=>{await p.evaluate(()=>WL.note('New in Aa: Word links, Level columns'))});
 add(k+'-aaoff',vp,R,true,async p=>{await aa(p);await p.evaluate(()=>WL.row('Word links',false,'top'))});
 add(k+'-aaon',vp,R,true,async p=>{await aa(p);await p.evaluate(()=>WL.row('Word links',true,'top',true))});
 add(k+'-aalow',vp,R,true,async p=>{await aa(p);await p.evaluate(()=>{WL.row('Word links',true,'low',true);const m=document.querySelector('.b-aa');m.scrollTop=9999;document.querySelector('.wl-block').scrollIntoView({block:'center'});scrollTo(0,0)})});
 for(const [i,n] of ['Word links','Linked words','Greek–English links'].entries())add(k+'-name'+i,vp,R,true,async p=>{await aa(p);await p.evaluate(n=>WL.row(n,false,'top'),n)});
 add(k+'-ross',vp,R,'ross',async p=>{await aa(p)});
 add(k+'-grey',vp,R,'ross',async p=>{await aa(p);await p.evaluate(()=>{WL.row('Word links · in Ostwald',false,'top');document.querySelector('.wl-block').style.opacity=.55})});
 add(k+'-menu',vp,R,true,async p=>{if(k=='ph'){await aa(p);await p.evaluate(()=>{WL.menu();const m=document.querySelector('.b-aa');m.scrollTop=230;});}else{await p.click('[data-reader-picker]');await w(p);await p.evaluate(()=>WL.menu())}});
 add(k+'-quiet',vp,R,true,async p=>{});
 add(k+'-lit',vp,R,true,async p=>{console.log(await p.evaluate(()=>WL.light('1','τέχνη')))});
 add(k+'-sup',vp,R,true,async p=>{if(k=='ph')await p.evaluate(()=>scrollTo(0,170));await w(p);console.log(await p.evaluate(()=>WL.light('1','αὐτὰς')))});
 add(k+'-strip',vp,R,true,async p=>{await p.evaluate(()=>{WL.light('1','τέχνη');document.body.firstElementChild;const d=document.createElement('div');d.className='wl-strip';d.innerHTML='<span class="k1">Literal</span><span class="k2">Loose</span><span class="k3">Supplied</span><button>Got it</button>';document.querySelector('.reader-body').parentElement.append(d)})});
 add(k+'-dict',vp,R,true,async p=>{if(k=='ph')await p.evaluate(()=>scrollTo(0,150));await w(p);await p.evaluate(()=>{const t=WL.T['1'][1];t.click()});await w(p,1500);await p.evaluate(()=>WL.light('1','τέχνη'))});
 add(k+'-edge',vp,R,true,async p=>{console.log(k,'edge',await p.evaluate(async()=>{
   const nap=()=>new Promise(r=>setTimeout(r,60));let seen=0,off=[];
   for(const c of ['1','2','6','7']){const top=WL.T[c][0].getBoundingClientRect().top+scrollY,end=WL.T[c].at(-1).getBoundingClientRect().top+scrollY;
    for(let y=top-100;y<end;y+=innerHeight*.6){scrollTo({top:y,behavior:'instant'});await nap();
     for(const u of WL.P[c].u){const en=[...u[1],...u[2],...u[3]].map(w=>WL.W[c][w]);if(!en.length)continue;const t=WL.T[c][u[0][0]];const r=t.getBoundingClientRect().top;if(r<innerHeight*.2||r>innerHeight*.6)continue;seen++;
      const e=en.map(x=>x.getBoundingClientRect().top);if(Math.min(...e)>innerHeight||Math.max(...e)<50)off.push([c,u[0][0],t.textContent,en.map(x=>x.textContent).join(' '),scrollY,r,Math.min(...e)])}}}
   const pick=off.filter(o=>o[2].length>5&&o[6]>innerHeight&&o[3].length>5)[0]||off[0];if(!pick)return ['none of',seen];
   scrollTo({top:pick[4],behavior:'instant'});await nap();const same=WL.T[pick[0]].filter(x=>x.textContent===pick[2]);WL.light(pick[0],pick[2].replace(/[ʼ']/g,'’'),same.indexOf(WL.T[pick[0]][pick[1]]));WL.edge();return [off.length+' off of '+seen,...pick]}))});
}
add('ls-lit',LS,R,true,async p=>{await p.evaluate(()=>scrollTo(0,150));await w(p);await p.evaluate(()=>WL.light('1','τέχνη'))});
add('ls-aa',LS,R,true,async p=>{await aa(p);await p.evaluate(()=>WL.row('Word links',true,'top',true))});
for(const [k,vp] of [['ph',PH],['dk',DK]])add(k+'-work',vp,'/EN/',true,async p=>{if(k=='ph'){await p.getByText('Editions and tools').first().click();await w(p)}await p.evaluate(()=>{const a=[...document.querySelectorAll('.b-edition-row')].find(x=>/Ostwald/.test(x.textContent));const d=document.createElement('div');d.style.cssText='display:flex;align-items:center;gap:14px;border-bottom:'+getComputedStyle(a).borderBottom;a.before(d);a.style.border='0';a.style.flex='none';a.style.gap='10px';d.append(a);d.insertAdjacentHTML('beforeend','<a href="#" style="margin-left:auto;white-space:nowrap;text-decoration:underline;text-decoration-color:var(--red-ink);text-decoration-thickness:2px;text-underline-offset:.32em;font:500 15px/44px var(--sans)">Word links</a>')});await w(p,900);await p.evaluate(()=>{const a=[...document.querySelectorAll('.b-edition-row')].find(x=>/Ostwald/.test(x.textContent));scrollTo({top:a.getBoundingClientRect().top+scrollY-innerHeight/2,behavior:'instant'})});await w(p,500)});
const run=async([n,vp,url,seen,fn])=>{const ph=vp!==DK;const c=await b.newContext({viewport:vp,deviceScaleFactor:2,hasTouch:ph,isMobile:ph});const p=await c.newPage();p.on('console',m=>/COUNT/.test(m.text())&&console.log(n,m.text()));
 await p.addInitScript(([s])=>{localStorage.setItem('reader-trans-EN',s==='ross'?'ross':'ostwald');if(s)localStorage.setItem('reader-level-notice','1')},[seen]);
 try{await p.goto('http://localhost:4395'+url);await p.waitForTimeout(2200);await p.evaluate(`(${src})(${JSON.stringify(P)})`);await fn(p);await w(p);await p.screenshot({path:`${S}/design/img/${n}.jpg`,type:'jpeg',quality:82});}catch(e){console.log(n,String(e).slice(0,300))}await c.close()};
const q=J.filter(j=>!only||new RegExp(only).test(j[0]));await Promise.all([0,1,2,3].map(async()=>{while(q.length)await run(q.shift())}));await b.close();
