// Screenshots for steps 16 and 17: an overlay card with a style note (p78, :8961) and the first
// "Opus differs" rows of the two joined-letter pages (:8962, :8963).  The pages must be served.
//   node docs/jst/process/figures_overlay.cjs
const {chromium}=require('/Users/johnboyer/Developer/moerbeke/node_modules/playwright');
const out=__dirname+'/img/';
(async()=>{const b=await chromium.launch({channel:'chrome'});   // the Mac's own Chrome: no Playwright browser is installed
const shot=async(url,pick,name,n=1)=>{
  const pg=await b.newPage({viewport:{width:402,height:714},deviceScaleFactor:2});
  await pg.goto(url);await pg.waitForTimeout(2500);
  await pg.addStyleTag({content:'header{position:static!important}'});
  const box=await pg.evaluate(([pick,n])=>{const rows=[...document.querySelectorAll('.row')];
    const k=rows.findIndex(r=>!r.classList.contains('wrong')&&new Function('r','return '+pick)(r));
    if(k<0)return null;const a=rows[k].getBoundingClientRect(),z=rows[k+n-1].getBoundingClientRect();
    return {x:a.left+scrollX-4,y:a.top+scrollY-4,width:a.width+8,height:z.bottom-a.top+8};},[pick,n]);
  if(!box)throw new Error(name+': no such row');
  await pg.screenshot({path:out+name,fullPage:true,clip:box});await pg.close();};
await shot('http://localhost:8961/',"!!r.querySelector('.style')&&r.textContent.includes('letters set apart')",'overlay-card-phone.png');
await shot('http://localhost:8962/',"r.textContent.includes('Opus differs')&&!!r.querySelector('.wl')",'ligature-oe-phone.png',2);
await shot('http://localhost:8963/',"r.textContent.includes('a e apart')&&r.textContent.includes('Opus differs')",'ligature-ae-phone.png',2);
await b.close()})()
