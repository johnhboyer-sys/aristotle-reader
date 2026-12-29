import fs from 'node:fs';
import { pairUnits, pairContext, pairGreekWindow, unitAtGreek, unitEnglish, pairEnglishWindow, printedAt } from '@s/paired-hit';
import { levelPlaces, levelEnglish, PAIRED_WORKS } from '@s/level-window';
import { overlayPieces } from '@s/english-place';
import { printedOrder } from '@s/moved-lines';
import { WORKS } from '@s/works';
// N: the share of the hits to draw, or `all`. WORKS_ONLY=EN,Pol keeps to those works.
const [,, DIST, YARD, LEVEL, OUT, Ns, seedS] = process.argv; const ALL=Ns==='all'; const ONLY=process.env.WORKS_ONLY?.split(',');
const N=+Ns; let seed=+seedS;
const rnd=()=>{ seed=(seed+0x6D2B79F5)|0; let t=Math.imul(seed^seed>>>15,1|seed); t=t+Math.imul(t^t>>>7,61|t)^t; return((t^t>>>14)>>>0)/4294967296; };
const STOP=new Set(('ο η το οι αι τα του τησ των τω τη τοισ ταισ τον την τουσ τασ δε και μεν γαρ τε ου ουκ ουχ μη ουδε μηδε ουτε μητε αλλα αλλ δ τ γ γε αν εαν ει η ειτε ωσ ωσπερ οτι διο ουν δη εν εισ εκ εξ απο υπο περι κατα μετα προσ παρα επι δια προ συν υπερ αντι επ υπ απ κατ μετ παρ εφ υφ αφ καθ μεθ δι οσ ην ον ω οισ αισ ουσ ασ ου ησ ων α αυτο αυτοσ αυτη αυτου αυτησ αυτω αυτον αυτην αυτοισ αυταισ αυτων αυτα αυτουσ αυτασ τουτο ουτοσ αυτη τουτου ταυτησ τουτω ταυτη τουτον ταυτην τουτων τουτοισ ταυταισ ταυτα τουτουσ ταυτασ ουτωσ ουτω τισ τι τινοσ τινι τινα τινεσ τινων τισι εστι εστιν ειναι ηδη ετι αρα ομωσ οταν οτε επει επειδη διοτι καν μονον').split(' '));
const fold=(s:string)=>s.normalize('NFD').replace(/[^\u0370-\u03ff]/g,'').toLowerCase().replace(/ς/g,'σ').replace(/ϲ/g,'σ');
const FN=/\[\^[^\]]+\]|\[\[[^\]]+\]\]/g, W=/[A-Za-z’'-]+/g;
const words=(t:string)=>t.replace(FN,'').match(W)??[];
const rows:any[]=[]; const sizes:any={};
for (const w of (WORKS as any[]).filter(w=>!ONLY||ONLY.includes(w.id))) for (const f of fs.existsSync(`${DIST}/${w.id}`)?fs.readdirSync(`${DIST}/${w.id}`).filter(f=>/^book-\d+\.json$/.test(f)):[]) {
  const n=+f.match(/\d+/)![0]; const yf=`${YARD}/${w.id}-${n}.json`; if(!fs.existsSync(yf)) continue;
  const book=JSON.parse(fs.readFileSync(`${DIST}/${w.id}/${f}`,'utf8')); const yard=JSON.parse(fs.readFileSync(yf,'utf8'));
  const lf=`${LEVEL}/${w.id}/level/${f}`; const level=(process.env.PAIRS||PAIRED_WORKS.has(w.id))&&fs.existsSync(lf)?JSON.parse(fs.readFileSync(lf,'utf8')):null;
  const ts=w.translations.filter((t:any)=>!t.private&&!(w.id==='EN'&&t.id==='rackham'));
  const ix=pairUnits(book,ts);
  const toks:any[]=[];
  book.segments.forEach((seg:any)=>{ let p=0; for(const l of seg.greek) l.tokens.forEach((t:any,i:number)=>{ toks.push({seg,l,i,p:p++,t:t.t}); }); });
  // The matches name a word by its line's number, so the two lines of a number that stands twice share one answer: they
  // are counted apart, and judged by the tests of the real books (shared/__tests__/repeated-lines-search.test.ts).
  const twice=new Set<string>(book.segments.flatMap((s:any)=>s.greek.filter((l:any)=>l.again).map((l:any)=>`${s.column}|${l.n}${l.sub??''}`)));
  const ordOf=new Map(toks.map((t,i)=>[t,i]));
  for (const t of ts) {
    const key=t.slot==='overlay'?`overlay:${t.id}`:t.slot; const y=yard[key]; if(!y) continue;
    const flat:string[]=[]; const segStart=new Map<any,number>();
    for(const s of book.segments){ segStart.set(s,flat.length); const ps=t.slot==='english'?[s.english?.text??'']:overlayPieces(s,t).map((p:any)=>p.text); for(const x of ps) flat.push(...words(x)); }
    const la=level?.t[key]; const places=levelPlaces(book,t,la?.a);
    const pool=toks.filter(k=>!STOP.has(fold(k.t))&&fold(k.t).length>1);
    const want=ALL?pool.length:Math.max(1,Math.round(N*pool.length)); 
    // locate a window string in the flat words, the occurrence nearest the target
    const locate=(txt:string,near:number)=>{ const ws=words(txt.replace(/^… | …$/g,'')); if(!ws.length) return null; let best=-1;
      for(let r=0;r<flat.length;r++){ for(const s of r?[near-r,near+r]:[near]) if(s>=0&&s+ws.length<=flat.length&&flat[s]===ws[0]){ let k=1; while(k<ws.length&&flat[s+k]===ws[k])k++; if(k===ws.length){best=s;break;} } if(best>=0||r>4000)break; }
      return best<0?null:[best,best+ws.length]; };
    for(let q=0;q<want;q++){
      const k=ALL?pool[q]:pool[Math.floor(rnd()*pool.length)]; if(twice.has(`${k.seg.column}|${k.l.n}${k.l.sub??''}`)){ rows.push({w:w.id,b:n,t:t.id,none:'repeated'}); continue; } const y1=y[`${k.seg.column}|${k.l.n}${k.l.sub??''}|${k.i}`];
      if(!y1) { rows.push({w:w.id,b:n,t:t.id,none:'notcovered'}); continue; }
      const target=y1[0].length?y1[0]:y1[1]; if(!target.length){ rows.push({w:w.id,b:n,t:t.id,none:'noenglish'}); continue; }
      const unit=unitAtGreek(ix,k.seg,k.p); const out:any={w:w.id,b:n,t:t.id,src:la?.src??'none',col:k.seg.column,line:k.l.n,sub:k.l.sub??'',i:k.i,g:k.t,lit:y1[0].length?1:0,target};
      const mid=target[Math.floor(target.length/2)];
      // ticks round the line, reordering round the word
      const bt=(t.slot==='english'?k.seg.english?.bekker:overlayPieces(k.seg,t).flatMap((p:any)=>p.bekker??[]))??[]; const ns=bt.map((x:any)=>x.n);
      out.tickgap=Math.min(...ns.filter((x:number)=>x<=k.l.n).map((x:number)=>k.l.n-x),99);
      out.edge=k.l===k.seg.greek[0]||k.l===k.seg.greek.at(-1)?1:0;
      out.moved=t.slot==='english'&&printedOrder(k.seg)?1:0;
      const o=ordOf.get(k)!; let inv=0,tot=0; for(let d=-8;d<=8;d++){ const z=toks[o+d]; if(!d||!z||z.seg!==k.seg)continue; const yy=y[`${z.seg.column}|${z.l.n}${z.l.sub??''}|${z.i}`]; if(yy?.[0].length){tot++; if((yy[0][0]-mid)*d<0)inv++;} } out.inv=tot?inv/tot:0;
      const near=segStart.get(k.seg)!+Math.round(k.p*1.5);
      for(const ctx of (ALL?['3']:['3','1']) as ('3'|'1')[]){
        const display=pairContext(ix,k.seg,unit,ctx); const gw=pairGreekWindow(k.seg,display,k.l.n,ctx,undefined,k.l.sub,k.l.again??1);
        const cnt=gw.greek.reduce((a:number,l:any)=>a+l.text.split(/\s+/).length,0);
        const at=printedAt(book.segments,k.seg,t,k.l.n,k.l.again); const A=pairEnglishWindow(at.seg,t,{...display,english:{...display.english,[t.id]:unitEnglish(ix,display,t.id)}},at.line,cnt);
        const B=places&&levelEnglish(places,k.seg,k.p,k.p,cnt);
        const j=(txt:string|null)=>{ if(txt===null)return null; const r=locate(txt,mid); if(!r) return {in:-1}; const d=Math.min(...target.map((x:number)=>Math.abs(x-(r[0]+r[1]-1)/2))); return {in:target.some((x:number)=>x>=r[0]&&x<r[1])?1:0,d,n:r[1]-r[0]}; };
        out['A'+ctx]=j(A); out['B'+ctx]=j(B); if(ctx==='3'){ out.greek=gw.greek.map((l:any)=>l.text).join(' / '); out.At=A; out.Bt=B; }
      }
      rows.push(out);
    }
  }
}
fs.writeFileSync(OUT,JSON.stringify(rows)); console.log(rows.length);
