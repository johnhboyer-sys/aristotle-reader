import fs from 'node:fs';
import { pairUnits, pairContext, pairGreekWindow, unitAtEnglish } from '@s/paired-hit';
import { levelPlaces } from '@s/level-window';
import { englishPlace, overlayPieces } from '@s/english-place';
import { translationTexts, plainEnglish } from '@s/english-hit';
import { englishWords } from '@s/search';
import { WORKS } from '@s/works';
const [,, D, YARD]=process.argv;
let seed=20261226; const rnd=()=>{ seed=(seed+0x6D2B79F5)|0; let t=Math.imul(seed^seed>>>15,1|seed); t=t+Math.imul(t^t>>>7,61|t)^t; return((t^t>>>14)>>>0)/4294967296; };
const STOP=new Set('the a an of and or to in is are be it its that this these those which who whom whose what for as by with on at from not no but if then than so we they he she his her their our you i them him us was were been being has have had do does did will would can may might must should shall also there here when where while such any some all one other others same more most very both either neither each only into about out up upon again too nor because since through thus hence therefore'.split(' '));
const W=/[A-Za-z’'-]+/g; const c:any={n:0,A:0,B:0,used:0}; const dA:number[]=[],dB:number[]=[];
for(const w of WORKS as any[]) for(const f of fs.existsSync(`${D}/${w.id}`)?fs.readdirSync(`${D}/${w.id}`).filter(f=>/^book-/.test(f)):[]){
 const n=+f.match(/\d+/)![0]; const yf=`${YARD}/${w.id}-${n}.json`; if(!fs.existsSync(yf)) continue; const yard=JSON.parse(fs.readFileSync(yf,'utf8')),book=JSON.parse(fs.readFileSync(`${D}/${w.id}/${f}`,'utf8')); const lf=`${D}/${w.id}/level/${f}`; const lv=fs.existsSync(lf)?JSON.parse(fs.readFileSync(lf,'utf8')):null;
 const ts=w.translations.filter((t:any)=>!t.private&&!(w.id==='EN'&&t.id==='rackham')); const ix=pairUnits(book,ts);
 const lineIdx=new Map<string,number>(),lineAt:any[]=[],tokLine:number[]=[]; for(const s of book.segments) for(const l of s.greek){ lineIdx.set(`${s.column}|${l.n}${l.sub??''}`,lineAt.length); for(const _ of l.tokens) tokLine.push(lineAt.length); lineAt.push([s,l]); }
 for(const t of ts){ const key=t.slot==='overlay'?`overlay:${t.id}`:t.slot; const y=yard[key]; if(!y) continue;
  const inv=new Map<number,number[]>(); for(const [k,[lit]] of Object.entries(y) as any){ const [col,ln]=k.split('|'); const li=lineIdx.get(`${col}|${ln}`); if(li===undefined) continue; for(const j of lit)(inv.get(j)??inv.set(j,[]).get(j)!).push(li); }
  const starts=new Map<any,number>(); let q0=0; for(const s of book.segments){ starts.set(s,q0); for(const x of translationTexts(s,t)) q0+=(plainEnglish(x).match(W)??[]).length; }
  const places=levelPlaces(book,t,lv?.t[key]?.a); const upto=new Map<string,number>(); let j=0; let cur='null';
  for(const s of book.segments){ const ps:any[]=[]; if(t.slot==='english'){ const e=s.english?.text??''; let a=0; for(const q of [...(s.chapterStarts??[])].sort((x:any,y:any)=>x.engOffset-y.engOffset)){ ps.push([cur,e.slice(a,q.engOffset)]); a=q.engOffset; cur=String(q.chapter);} ps.push([cur,e.slice(a)]);} else for(const p of overlayPieces(s,t)) ps.push([String((p as any).chapter),(p as any).text]);
   const segText=translationTexts(s,t); const ew=segText.flatMap((x:string)=>englishWords(x)); let k=0;
   for(const [ch,raw] of ps){ const txt=plainEnglish(raw).trim(); if(!txt) continue; const base=(upto.get(ch)??-1)+1; upto.set(ch,base+txt.length);
    for(const m of txt.matchAll(W)){ const jj=j++; const word=englishWords(m[0])[0]?.word; if(!word||STOP.has(word)||!inv.has(jj)||rnd()>.03) continue;
     // the index's word position: the occurrence of this word nearest the same share of the section
     const want=jj-(segStart(s)); let pos=-1; for(let r=0;r<60;r++){ if(ew[want+r]?.word===word){pos=want+r;break;} if(ew[want-r]?.word===word){pos=want-r;break;} } if(pos<0) continue;
     const target=inv.get(jj)!; const unit=unitAtEnglish(ix,s,t,pos); const home=book.segments.find((q:any)=>q.column===unit.section)??s; const line=englishPlace(s,t,[pos],[word],false)?.line??unit.greek[0]?.n??1;
     const win=pairGreekWindow(home,pairContext(ix,home,unit,'3'),line,'3'); const A=win.greek.map((l:any)=>lineIdx.get(`${home.column}|${l.n}${l.sub??''}`)!);
     let B=A; const chs=places?.chapters.filter((q:any)=>q.text.startsWith(txt,base)); if(chs?.length===1){ const q=chs[0]; const e=base+m.index!; const all=[[q.from-1,0],...q.pairs,[q.to,q.text.length]]; const i=all.findIndex((z:any)=>z[1]>e); if(i>0&&all[i][0]-all[i-1][0]<=60){ const g=all[i-1][0]+(all[i][0]-all[i-1][0])*(e-all[i-1][1])/Math.max(1,all[i][1]-all[i-1][1]); const li=tokLine[Math.max(q.from,Math.min(q.to-1,Math.floor(g)))]; const [hs,l]=lineAt[li]; B=pairGreekWindow(hs,pairContext(ix,hs,unit,'3'),l.n,'3',undefined,l.sub).greek.map((x:any)=>lineIdx.get(`${hs.column}|${x.n}${x.sub??''}`)!); c.used++; } }
     const d=(Z:number[])=>Math.min(...target.map(x=>Math.abs(x-(Z[0]+Z.at(-1)!)/2))); c.n++; c.A+=target.some(x=>A.includes(x))?1:0; c.B+=target.some(x=>B.includes(x))?1:0; dA.push(d(A)); dB.push(d(B)); } }
   function segStart(x:any){ return starts.get(x) ?? 0; }
  }

 }
}
const med=(z:number[])=>z.sort((a,b)=>a-b); console.log(c,"line distance median",med(dA)[dA.length>>1],med(dB)[dB.length>>1],"exact line A",dA.filter(x=>x===0).length,"B",dB.filter(x=>x===0).length);
