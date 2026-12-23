/* Question 2b: how several headings that begin on one line are set, drawn over ../app.html for its pictures only.
   One opening = the headings that begin on the same line: the outer ones, then the one that owns the text */
const base = `
.ar .run{margin:0;padding:18px 0 0}.ar .part+.run{padding-top:20px}.ar .run .dh,.ar .part>.dh{padding:0}
.ar .part>.dh{font-size:22px!important;line-height:29px!important;padding:10px 0 9px;text-wrap:balance}
.ar .run .dh{font-size:16.5px!important;line-height:25px!important}
@media (max-width:900px){.ar .dh{text-wrap:balance}.ar .dh .bk{display:inline;margin-left:7px;line-height:inherit}.ar .dh .pm{margin-right:6px}
.ar .part>.dh{font-size:20px!important;line-height:26px!important}.ar .run .dh{font-size:16px!important;line-height:23px!important}}
`;
const css = {
/* marks in the margin, headings over the Greek, ranges over the English; a phone: path and range on a line, the heading under it */
aligned: `
.ar .run .dh:is([data-r="4"],[data-r="7"]):not(:first-child){margin-top:8px}
@media (min-width:901px){
.ar .dh{display:grid;grid-template-columns:50px minmax(0,1fr) minmax(0,1fr);margin-left:-62px;align-items:baseline}
.ar .dh .pm{margin:0;text-align:right;line-height:inherit}.ar .dh .tt{padding-left:12px}
.ar .dh .bk{margin:0 0 0 28px;line-height:inherit}
.ar .dh{grid-template-columns:50px calc(50% - 31px + 12px) minmax(0,1fr)}
.ar .part>.dh{padding-top:15px}}
@media (min-width:901px) and (min-width:901px) and (max-width:1240px){.ar .dh .bk{margin-left:16px}}
@media (max-width:900px){.ar .dh{display:grid;grid-template-columns:minmax(0,1fr) auto}.ar .dh .pm{grid-row:1;margin:0;line-height:20px}.ar .dh .bk{grid-row:1;grid-column:2;margin:0;line-height:20px}.ar .dh .tt{grid-column:1/-1;text-wrap:balance}
.ar .run .dh{padding:0 0 9px}.ar .part>.dh{padding-top:8px}}
`,
/* a column for each face, over the Greek and the English */
faces: `@media (min-width:901px){
.ar .run{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:56px;align-items:start}
.ar .dh{display:grid;grid-template-columns:30px minmax(0,1fr)}
.ar .run .dh{padding:0 0 8px;line-height:23px!important}
.ar .dh .pm{margin:0;line-height:inherit}.ar .run .dh .bk{grid-column:2;margin:0;line-height:19px}
.ar .part>.dh{padding-top:12px;grid-template-columns:30px minmax(0,max-content) max-content;align-items:baseline}}
@media (min-width:901px) and (min-width:901px) and (max-width:1240px){.ar .run{column-gap:32px}}
@media (max-width:900px){.ar .run .dh{padding:0 0 5px}}
`,
};
const wrap = `document.querySelectorAll('.ar .part').forEach(p=>{const a=[];let x=p.previousElementSibling;while(x&&x.classList.contains('dh')){a.unshift(x);x=x.previousElementSibling}if(!a.length)return;const d=document.createElement('div');d.className='run';d.dataset.n=a.length+1;a[0].before(d);a.forEach(h=>{h.innerHTML=h.innerHTML.replace(/(<\\/span>)?([^<]*(?:<i>[^<]*<\\/i>[^<]*)*)<span class="bk"/,'$1<span class="tt">$2</span><span class="bk"');d.append(h,' ')})});document.querySelectorAll('.ar .part>.dh').forEach(h=>{h.innerHTML=h.innerHTML.replace(/(<\\/span>)?([^<]*(?:<i>[^<]*<\\/i>[^<]*)*)<span class="bk"/,'$1<span class="tt">$2</span><span class="bk"')});`;
const group = `document.querySelectorAll('.ar .run').forEach(d=>{const g={};[...d.querySelectorAll('.dh')].forEach(h=>{const k=Math.floor((h.dataset.r-1)/3);(g[k]=g[k]||[]).push(h)});d.textContent='';Object.values(g).forEach(a=>{const c=document.createElement('div');c.append(...a);d.append(c)})});`;
/* 429a10 set out by part, as Book II lecture 16 is: the Greek from the reader, the English from Wallace, cut where the parts begin */
const parts37 = `{const l=DA.lectures.find(x=>x.id==='3.7'),G=DA.greek,g=(a,z)=>{const i=G.findIndex(x=>x[0]===a),j=G.findIndex(x=>x[0]===z);return G.slice(i,j+1).map(x=>x.slice())},cut=(s,m)=>{const i=s.indexOf(m);if(i<0)throw Error(m);return i},W=DA.wallace['3.4'].t;
const a=g('429a10','429a13'),b=g('429a13','429a18'),la=a[a.length-1],lb=b[b.length-1];la[1]=la[1].slice(0,cut(la[1],'εἰ δή')).trim();b[0][1]=b[0][1].slice(cut(b[0][1],'εἰ δή'));lb[1]=lb[1].slice(0,cut(lb[1],'ἀνάγκη')).trim();
const i=cut(W,'Thinking, we may'),j=cut(W,'Reason therefore, since');l.parts=[{id:'III.3.1.1.1.1.1.1.1',gr:a,en:W.slice(0,i).trim()},{id:'III.3.1.1.1.1.1.1.2.1',gr:b,en:W.slice(i,j).trim()}];dispatchEvent(new Event('hashchange'))}`;
const face = v => `{${wrap}${v === 'faces' ? group : ''}const c=document.createElement('style');c.textContent=${JSON.stringify(base + css[v])};document.head.append(c);scrollTo(0,0)}`;
module.exports = { face, parts37 };
