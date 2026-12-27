import * as P from './pair.mjs'; import {readFileSync,readdirSync,existsSync,mkdirSync,writeFileSync} from 'node:fs';
const D='w/build/dist',U='https://aristotle-data.johnhboyer.com/'; const N=+process.argv[2]||10, seed=+process.argv[3]||26, only=process.argv[4]==='diff';
let s=seed; const r=()=>{s=(s*1664525+1013904223)%4294967296;return s/4294967296}; const pick=a=>a[Math.floor(r()*a.length)];
const {execFileSync}=await import('node:child_process'); mkdirSync('live',{recursive:true});
const live=(w,f)=>{const p=`live/${w}-${f}`; if(!existsSync(p)) execFileSync('curl',['-sf','-o',p,U+w+'/'+f]); return JSON.parse(readFileSync(p))};
const works=readdirSync(D).filter(w=>existsSync(`${D}/${w}/book-01.json`)&&!['Isa','AthPol'].includes(w));
const seen=new Set(), tally={}; let shown=0;
for(const side of ['greek','english']){ let n=0,t=0; const used=new Set();
 while(n<N&&t++<3000){ const w=pick(works); if(used.has(w)) continue; const f=pick(readdirSync(`${D}/${w}`).filter(x=>/^book-\d+\.json$/.test(x)));
  const nb=JSON.parse(readFileSync(`${D}/${w}/${f}`)); const seg=pick(nb.segments.filter(x=>x.greek.length&&x.english?.text)); if(!seg) continue;
  const trs=P.visibleTranslations(P.getWork(w)); const tr=trs.length?pick(trs):null; if(!tr) continue;
  const ob=live(w,f), os=ob.segments.find(x=>x.id===seg.id); if(!os) continue;
  const ni=P.pairUnits(nb,trs), oi=P.pairUnits(ob,trs); let a,b,hit;
  if(side==='greek'){ const toks=seg.greek.flatMap(l=>l.tokens.map(k=>[l.n,k.t])); const pos=Math.floor(r()*toks.length); hit=toks[pos].join(' '); a=P.unitAtGreek(oi,os,pos); b=P.unitAtGreek(ni,seg,pos);}
  else { const wn=P.translationTexts(seg,tr).flatMap(x=>P.englishWords(x)), wo=P.translationTexts(os,tr).flatMap(x=>P.englishWords(x)); if(wn.length<8) continue; const pos=Math.floor(r()*(wn.length-6)); const key=wn.slice(pos,pos+6).map(x=>x.word).join(' '); let po=-1,bd=1e9; for(let i=0;i<wo.length-5;i++) if(wo.slice(i,i+6).map(x=>x.word).join(' ')===key&&Math.abs(i-pos)<bd){po=i;bd=Math.abs(i-pos)} if(po<0) continue; hit=key; a=P.unitAtEnglish(oi,os,tr,po); b=P.unitAtEnglish(ni,seg,tr,pos);}
  const sh=u=>`[${u.section} ${u.greek[0]?.n}-${u.greek.at(-1)?.n}] G: ${u.greek.map(l=>l.text).join(' / ')}\n        E: ${u.english[tr.id]??'(none)'}`;
  const same=sh(a)===sh(b); if(only&&same) continue; used.add(w); n++; console.log(`\n#${++shown} ${side} ${w} ${f} ${tr.id} HIT "${hit}" ${same?'SAME':''}\n  LIVE ${sh(a)}`); if(!same) console.log(`  NEW  ${sh(b)}`);
 }}
