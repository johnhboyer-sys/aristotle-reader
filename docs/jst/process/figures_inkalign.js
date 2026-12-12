const {webkit}=require('/Users/johnboyer/Developer/moerbeke/node_modules/playwright');
const out='/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/docs/jst/process/img/';
(async()=>{const b=await webkit.launch();
let pg=await b.newPage({viewport:{width:1300,height:1000},deviceScaleFactor:1});
await pg.goto('http://localhost:8850/');await pg.waitForTimeout(2500);
await pg.addStyleTag({content:'header{position:static!important}'});
const cs=await pg.$$('.card');
const bb=[];for(const c of [cs[1],cs[2]]){await c.scrollIntoViewIfNeeded();}
await pg.evaluate(()=>window.scrollTo(0,0));
const r1=await cs[1].boundingBox(), r2=await cs[2].boundingBox();
await pg.screenshot({path:out+'review-card-inkalign.png',fullPage:true,clip:{x:r1.x-4,y:r1.y-4,width:r1.width+8,height:r2.y+r2.height-r1.y+8}});
let ph=await b.newPage({viewport:{width:402,height:714},deviceScaleFactor:2});
await ph.goto('http://localhost:8850/');await ph.waitForTimeout(2500);
await ph.addStyleTag({content:'header{position:static!important}'});
const pc=(await ph.$$('.card'))[1]; await ph.evaluate(()=>window.scrollTo(0,0)); const r=await pc.boundingBox();
await ph.screenshot({path:out+'review-card-inkalign-phone.png',fullPage:true,clip:{x:r.x-4,y:r.y-4,width:r.width+8,height:r.height+8}});
await b.close()})()
