import fs from 'node:fs';
import { pairUnits, pairContext, pairGreekBoth, pairGreekWindow, unitAtEnglish } from '@s/paired-hit';
import { levelPairs, levelPlaces, levelLine, PAIRED_WORKS } from '@s/level-window';
import { englishPlace, overlayPieces } from '@s/english-place';
import { translationTexts, plainEnglish } from '@s/english-hit';
import { englishWords } from '@s/search';
import { searchableTranslations, WORKS } from '@s/works';
// The Greek beside an English hit as the page shows it, where back.ts takes a translation at a time. Every word of
// the English is searched by itself over the whole corpus, and each result judged for the translation shown first
// (the one with most hits) and for every other name a reader can choose under it. Three ways of drawing the Greek:
//   own    the shown translation's own lines
//   first  the lines of the first translation that has the word there, whichever is shown (until 29 December)
//   lines  the same, placed by lines (the site as released on 26 December)
// OUT=part.json sh run.sh shown <build/dist> <yard folder> [works, comma between]     one part; ONE_IN=5 takes one word in five
// sh run.sh shown sum part.json part.json …
const [,, D, YARD, ONLY]=process.argv; const only=ONLY?.split(','), ONE_IN=Number(process.env.ONE_IN??1);
const taken=(w:string)=>[...w].reduce((h,ch)=>(h*31+ch.charCodeAt(0))>>>0,7)%ONE_IN===0;
if(D==='sum'){ sum(process.argv.slice(3)); process.exit(); }
const STOP=new Set('the a an of and or to in is are be it its that this these those which who whom whose what for as by with on at from not no but if then than so we they he she his her their our you i them him us was were been being has have had do does did will would can may might must should shall also there here when where while such any some all one other others same more most very both either neither each only into about out up upon again too nor because since through thus hence therefore'.split(' '));
const W=/[A-Za-z’'-]+/g; const name=(c:string,l:any)=>`${c}|${l.n}${l.sub??''}${l.again?`~${l.again}`:''}`;
// One translation's words in one result: its Greek both ways, and whether the matches put the word in it.
interface Row { t: string; hits: number; own: string; lines: string; ok: boolean | null; test: (win: string) => boolean | null }
const results=new Map<string, Row[][]>(); const counts=new Map<string, Map<string,number>>(); let skipped=0;
for(const w of (WORKS as any[]).filter(w=>!only||only.includes(w.id))) for(const f of fs.existsSync(`${D}/${w.id}`)?fs.readdirSync(`${D}/${w.id}`).filter(f=>/^book-/.test(f)):[]){
 const n=+f.match(/\d+/)![0], yf=`${YARD}/${w.id}-${n}.json`; const yard=fs.existsSync(yf)?JSON.parse(fs.readFileSync(yf,'utf8')):{};
 const book=JSON.parse(fs.readFileSync(`${D}/${w.id}/${f}`,'utf8')), lf=`${D}/${w.id}/level/${f}`; const lv=PAIRED_WORKS.has(w.id)&&fs.existsSync(lf)?JSON.parse(fs.readFileSync(lf,'utf8')):null;
 const ts=searchableTranslations(w) as any[]; const ix=pairUnits(book,ts); const at=new Map<string,number>(); let k=0; for(const s of book.segments) for(const l of s.greek) at.set(name(s.column,l),k++);
 const unitId=new Map<any,number>(); const made=new Map<string, Row[]>();     // word, unit, chapter → a result's rows
 for(const t of ts){ const key=t.slot==='overlay'?`overlay:${t.id}`:t.slot, y=yard[key]; const inv=new Map<number,number[]>(), apart=new Set<number>();
  for(const [q,[lit]] of Object.entries(y??{}) as any){ const [col,ln]=q.split('|'), li=at.get(`${col}|${ln}`); if(li!==undefined) for(const j of lit){ if(at.has(`${col}|${ln}~2`)) apart.add(j); (inv.get(j)??inv.set(j,[]).get(j)!).push(li); } }
  // The matches know the two lines of a repeated number by one name: not judged here.
  for(const j of apart) inv.delete(j);
  const places=levelPlaces(book,t,levelPairs(lv,t)); let j=0, cur='null';
  for(const s of book.segments){ const ps:[string,string][]=[];
   if(t.slot==='english'){ const e=s.english?.text??''; let a=0; for(const q of [...(s.chapterStarts??[])].sort((x:any,z:any)=>x.engOffset-z.engOffset)){ ps.push([cur,e.slice(a,q.engOffset)]); a=q.engOffset; cur=String(q.chapter);} ps.push([cur,e.slice(a)]); }
   else for(const p of overlayPieces(s,t)) ps.push([String((p as any).chapter),(p as any).text]);
   const ew=translationTexts(s,t).flatMap((x:string)=>englishWords(x)); let pos=0;
   for(const [ch,raw] of ps) for(const m of plainEnglish(raw).trim().matchAll(W)){ const jj=j++; const word=englishWords(m[0])[0]?.word; if(!word) continue;
    let p=pos; while(p<ew.length&&p<pos+60&&ew[p].word!==word) p++; if(ew[p]?.word!==word){ skipped++; continue; } pos=p+1; if(STOP.has(word)||!taken(word)) continue;
    const c=counts.get(word)??counts.set(word,new Map()).get(word)!; c.set(t.id,(c.get(t.id)??0)+1);
    const unit=unitAtEnglish(ix,s,t,p); const id=`${word}\t${unitId.get(unit)??unitId.set(unit,unitId.size).get(unit)}\t${ch}`;
    const rows=made.get(id)??made.set(id,[]).get(id)!;
    const old=rows.find(r=>r.t===t.id); if(old){ old.hits++; continue; }      // the passage goes by the first of the words
    const home=book.segments.find((q:any)=>q.column===unit.section)??s, e=englishPlace(s,t,[p],[word],false), line=e?.line??unit.greek[0]?.n??1, d=pairContext(ix,home,unit,'3');
    const byLine=pairGreekWindow(home,d,line,'3'), level=places&&home===s?levelLine(places,s,p):null, own=level?pairGreekBoth(home,d,level,{n:line,sub:e?.sub},'3'):byLine;
    const win=(u:any)=>u.greek.map((l:any)=>at.get(name(home.column,l))).join(' '); const target=inv.get(jj);
    const test=(x:string)=>target?target.some(z=>x.split(' ').includes(String(z))):null;
    rows.push({t:t.id,hits:1,own:win(own),lines:win(byLine),ok:null,test});
   } } }
 for(const [id,rows] of made){ const word=id.split('\t')[0]; for(const r of rows){ r.ok=r.test(r.own); } (results.get(word)??results.set(word,[]).get(word)!).push(rows); } }
// Which one is shown goes by the whole corpus's counts, so the works can be read apart: a part writes its rows, and the sum
// of the parts is taken together.
interface Part { counts: [string,[string,number][]][]; results: [string,[string,boolean|null,boolean|null,boolean|null,boolean][]][] }
{ const part:Part={counts:[...counts].map(([w,m])=>[w,[...m]]),results:[]};
 for(const [word,list] of results) for(const rows of list) part.results.push([word,rows.map(r=>[r.t,r.test(r.own),r.test(rows[0].own),r.test(rows[0].lines),r.own===rows[0].own])]);
 fs.writeFileSync(process.env.OUT!,JSON.stringify(part)); console.log(process.env.OUT,part.results.length,'results, words not found',skipped); }

function sum(files:string[]){
 const short=new Map((WORKS as any[]).flatMap(w=>w.translations.map((t:any)=>[t.id,t.short] as [string,string])));
 const parts:Part[]=files.map(f=>JSON.parse(fs.readFileSync(f,'utf8'))); const counts=new Map<string,Map<string,number>>();
 for(const p of parts) for(const [w,m] of p.counts){ const c=counts.get(w)??counts.set(w,new Map()).get(w)!; for(const [t,n] of m) c.set(t,(c.get(t)??0)+n); }
 const tally=()=>({n:0,own:0,first:0,lines:0,other:0}); const all=tally(), many=tally(), later=tally(), pick=tally(); let results=0, several=0, shownLater=0;
 for(const p of parts) for(const [word,rows] of p.results){ results++; const n=counts.get(word)!;
  const shown=[...rows].sort((a,b)=>n.get(b[0])!-n.get(a[0])!||(short.get(a[0])??a[0]).localeCompare(short.get(b[0])??b[0]))[0];
  if(rows.length>1) several++; if(shown!==rows[0]) shownLater++;
  const add=(c:ReturnType<typeof tally>,r:Part['results'][number][1][number])=>{ if(r[1]===null) return; c.n++; c.own+=+r[1]; c.first+=+r[2]!; c.lines+=+r[3]!; c.other+=+!r[4]; };
  add(all,shown); if(rows.length>1) add(many,shown); if(shown!==rows[0]) add(later,shown); for(const r of rows) if(r!==shown) add(pick,r); }
 const pc=(a:number,b:number)=>(100*a/b).toFixed(2)+'%'; const say=(what:string,c:ReturnType<typeof tally>)=>console.log(`${what.padEnd(46)} ${String(c.n).padStart(7)}  own ${pc(c.own,c.n)}  first made ${pc(c.first,c.n)}  by lines ${pc(c.lines,c.n)}  first made's is another passage ${pc(c.other,c.n)}`);
 console.log(`${results} results, ${several} in several translations, ${shownLater} opening on one that was not the first made`);
 say('as the result opens',all); say('  of those, in several translations',many); say('  of those, opening on a later one',later); say('after another name is chosen',pick);
}
