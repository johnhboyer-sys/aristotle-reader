import fs from 'node:fs';
import { pairUnits, pairContext, pairGreekBoth, pairGreekWindow, unitAtEnglish } from '@s/paired-hit';
import { levelPlaces, levelLine, PAIRED_WORKS } from '@s/level-window';
import { englishPlace, overlayPieces } from '@s/english-place';
import { translationTexts, plainEnglish } from '@s/english-hit';
import { englishWords } from '@s/search';
import { WORKS } from '@s/works';
// SHARE=1 takes every hit; WORKS_ONLY=EN,Pol keeps to those works.
const [,, D, YARD, ROWS]=process.argv; const SHARE=Number(process.env.SHARE??.03), ONLY=process.env.WORKS_ONLY?.split(','); const rows:any[]=[];
let seed=20261226; const rnd=()=>{ seed=(seed+0x6D2B79F5)|0; let t=Math.imul(seed^seed>>>15,1|seed); t=t+Math.imul(t^t>>>7,61|t)^t; return((t^t>>>14)>>>0)/4294967296; };
const STOP=new Set('the a an of and or to in is are be it its that this these those which who whom whose what for as by with on at from not no but if then than so we they he she his her their our you i them him us was were been being has have had do does did will would can may might must should shall also there here when where while such any some all one other others same more most very both either neither each only into about out up upon again too nor because since through thus hence therefore'.split(' '));
// A number that stands twice in a column has two names. The matches know it by one, so the words
// they give to either line are counted apart (`repeated`): shared/__tests__/repeated-lines-search.test.ts judges those.
const name=(column:string,l:any)=>`${column}|${l.n}${l.sub??''}${l.again?`~${l.again}`:''}`;
const W=/[A-Za-z’'-]+/g; const c:any={n:0,repeated:0,A:0,B:0,used:0,fixed:0,broke:0}; const dA:number[]=[],dB:number[]=[];
for(const w of (WORKS as any[]).filter(w=>!ONLY||ONLY.includes(w.id))) for(const f of fs.existsSync(`${D}/${w.id}`)?fs.readdirSync(`${D}/${w.id}`).filter(f=>/^book-/.test(f)):[]){
 const n=+f.match(/\d+/)![0]; const yf=`${YARD}/${w.id}-${n}.json`; if(!fs.existsSync(yf)) continue; const yard=JSON.parse(fs.readFileSync(yf,'utf8')),book=JSON.parse(fs.readFileSync(`${D}/${w.id}/${f}`,'utf8')); const lf=`${D}/${w.id}/level/${f}`; const lv=(process.env.PAIRS||PAIRED_WORKS.has(w.id))&&fs.existsSync(lf)?JSON.parse(fs.readFileSync(lf,'utf8')):null;
 const ts=w.translations.filter((t:any)=>!t.private&&!(w.id==='EN'&&t.id==='rackham')); const ix=pairUnits(book,ts);
 const lineIdx=new Map<string,number>(),lineAt:any[]=[],tokLine:number[]=[]; for(const s of book.segments) for(const l of s.greek){ lineIdx.set(name(s.column,l),lineAt.length); for(const _ of l.tokens) tokLine.push(lineAt.length); lineAt.push([s,l]); }
 for(const t of ts){ const key=t.slot==='overlay'?`overlay:${t.id}`:t.slot; const y=yard[key]; if(!y) continue;
  const inv=new Map<number,number[]>(), apart=new Set<number>(); for(const [k,[lit]] of Object.entries(y) as any){ const [col,ln]=k.split('|'); const li=lineIdx.get(`${col}|${ln}`); if(li===undefined) continue; if(lineIdx.has(`${col}|${ln}~2`)) for(const j of lit) apart.add(j); for(const j of lit)(inv.get(j)??inv.set(j,[]).get(j)!).push(li); }
  const starts=new Map<any,number>(); let q0=0; for(const s of book.segments){ starts.set(s,q0); for(const x of translationTexts(s,t)) q0+=(plainEnglish(x).match(W)??[]).length; }
  const places=levelPlaces(book,t,lv?.t[key]?.a); const upto=new Map<string,number>(); let j=0; let cur='null';
  for(const s of book.segments){ const ps:any[]=[]; if(t.slot==='english'){ const e=s.english?.text??''; let a=0; for(const q of [...(s.chapterStarts??[])].sort((x:any,y:any)=>x.engOffset-y.engOffset)){ ps.push([cur,e.slice(a,q.engOffset)]); a=q.engOffset; cur=String(q.chapter);} ps.push([cur,e.slice(a)]);} else for(const p of overlayPieces(s,t)) ps.push([String((p as any).chapter),(p as any).text]);
   const segText=translationTexts(s,t); const ew=segText.flatMap((x:string)=>englishWords(x)); let k=0;
   for(const [ch,raw] of ps){ const txt=plainEnglish(raw).trim(); if(!txt) continue; const base=(upto.get(ch)??-1)+1; upto.set(ch,base+txt.length);
    for(const m of txt.matchAll(W)){ const jj=j++; const word=englishWords(m[0])[0]?.word; if(!word||STOP.has(word)||!inv.has(jj)||rnd()>SHARE) continue; if(apart.has(jj)){ c.repeated++; continue; }
     // the index's word position: the occurrence of this word nearest the same share of the section
     const want=jj-(segStart(s)); let pos=-1; for(let r=0;r<60;r++){ if(ew[want+r]?.word===word){pos=want+r;break;} if(ew[want-r]?.word===word){pos=want-r;break;} } if(pos<0) continue;
     const target=inv.get(jj)!; const unit=unitAtEnglish(ix,s,t,pos); const home=book.segments.find((q:any)=>q.column===unit.section)??s; const old=englishPlace(s,t,[pos],[word],false); const line=old?.line??unit.greek[0]?.n??1;
     const win=pairGreekWindow(home,pairContext(ix,home,unit,'3'),line,'3'); const A=win.greek.map((l:any)=>lineIdx.get(name(home.column,l))!);
     let B=A, Bg=win; const at=places&&home===s?levelLine(places,s,pos):null; if(at){ Bg=pairGreekBoth(home,pairContext(ix,home,unit,'3'),at,{n:line,sub:old?.sub},'3'); B=Bg.greek.map((l:any)=>lineIdx.get(name(home.column,l))!); c.used++; }
     const has=(Z:number[])=>target.some(x=>Z.includes(x)); if(has(B)&&!has(A)) c.fixed++; if(has(A)&&!has(B)) c.broke++;
     if(ROWS) rows.push({w:w.id,b:n,t:t.id,src:lv?.t[key]?.src??'none',word:m[0],pre:txt.slice(Math.max(0,m.index!-110),m.index!),post:txt.slice(m.index!+m[0].length,m.index!+m[0].length+110),col:home.column,line:unit.greek[0]?.n,A:win.greek.map((l:any)=>l.text),B:Bg.greek.map((l:any)=>l.text),a:has(A),z:has(B),L:[lineIdx.get(`${home.column}|${line}`),at?lineIdx.get(name(home.column,at)):null,[...new Set(target)],lineIdx.get(`${home.column}|${home.greek[0].n}${home.greek[0].sub??''}`),home.greek.length],lines:target.map(x=>`${lineAt[x][0].column}${lineAt[x][1].n}`)});
     const d=(Z:number[])=>Math.min(...target.map(x=>Math.abs(x-(Z[0]+Z.at(-1)!)/2))); c.n++; c.A+=target.some(x=>A.includes(x))?1:0; c.B+=target.some(x=>B.includes(x))?1:0; dA.push(d(A)); dB.push(d(B)); } }
   function segStart(x:any){ return starts.get(x) ?? 0; }
  }

 }
}
const med=(z:number[])=>z.sort((a,b)=>a-b); console.log(c,"line distance median",med(dA)[dA.length>>1],med(dB)[dB.length>>1],"exact line A",dA.filter(x=>x===0).length,"B",dB.filter(x=>x===0).length);
if(ROWS) fs.writeFileSync(ROWS,JSON.stringify(rows));
