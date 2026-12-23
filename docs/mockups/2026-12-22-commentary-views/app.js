{
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const T = s => esc(s).replace(/_(\w+)_/g, '<i>$1</i>');            // _word_: a Latin word kept in italics (John's rule)
const ROM = ['', 'I', 'II', 'III'], rom = id => { const [b, c] = id.split('.'); return ROM[b] + '.' + c; };
const app = $('#app'), phone = () => innerWidth <= 900;

/* ---------- the data ---------- */
const G = DA.greek, IX = {}; G.forEach((g, i) => { if (!(g[0] in IX)) IX[g[0]] = i; });
const CH = {}; DA.chapters.forEach((c, i) => { CH[c.id] = c; c.k = i; });
const LE = {}; DA.lectures.forEach((l, i) => { LE[l.id] = l; l.k = i; });
const N = {}, KID = {}; DA.division.forEach((n, i) => { N[n.id] = n; n.k = i; (KID[n.p] = KID[n.p] || []).push(n); });
DA.division.forEach(n => { n.kids = KID[n.id] || []; n.up = N[n.p]; n.d = n.up ? n.up.d + 1 : 0; });
const NO = {}; NOTES.forEach(n => NO[n.id] = n);
const BY = {}; DA.by.forEach(b => BY[b.id] = b);
const ORDER = ['themistius', 'philoponus', 'simplicius', 'aquinas', 'sophonias'];
const GREEKS = ORDER.filter(x => x !== 'aquinas');
const chapOf = loc => { const i = IX[loc]; return DA.chapters.find(c => c.i0 <= i && i <= c.i1).id; };
const lecOf = n => DA.lectures.find(l => l.n0 <= n && n <= l.n1);
const rng = (a, z) => { if (a === z) return a; const A = a.match(/(\d+)([ab])(\d+)/), Z = z.match(/(\d+)([ab])(\d+)/);
  return a + '–' + (A[1] !== Z[1] ? z : A[2] !== Z[2] ? Z[2] + Z[3] : Z[3]); };
const nn = (a, z) => 'n. ' + a + (z > a ? '–' + z : '');
const lecs = n => n.b === n.b1 ? (n.l === n.l1 ? `${ROM[n.b]}, lect. ${n.l}` : `${ROM[n.b]}, lect. ${n.l}–${n.l1}`) : `${ROM[n.b]}, lect. ${n.l} – ${ROM[n.b1]}, lect. ${n.l1}`;
const chs = n => { const a = chapOf(n.from), z = chapOf(n.to); return a === z ? rom(a) : rom(a) + '–' + (a[0] === z[0] ? z.slice(2) : rom(z)); };
const lecCh = l => { const c = l.ch.map(x => x[0]); return rom(c[0]) + (c.length > 1 ? '–' + c[1].slice(2) : ''); };
const inLec = (n, l) => n.b === l.b && n.l === l.l;
const hits = (n, l) => n.n0 <= l.n1 && n.n1 >= l.n0;
const ed = b => b.edition.replace(/ (\d{4})$/, ' ($1)').replace('Sententia libri De anima; Latin: ', '');

/* the marks D uses for the levels of the division: 1. a. i. (1) (a) (i) 1) a) i) */
const ABC = 'abcdefghijklmnopqrstuvwxyz', RS = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii'];
const MK = [i => i + 1 + '.', i => ABC[i] + '.', i => RS[i] + '.', i => `(${i + 1})`, i => `(${ABC[i]})`, i => `(${RS[i]})`, i => i + 1 + ')', i => ABC[i] + ')', i => RS[i] + ')'];

/* what one lecture holds of the division: its topmost parts, and each part's depth inside it */
function frame(l){
  if (l.fr) return l.fr;
  const mine = DA.division.filter(n => inLec(n, l) && n.id !== 'W');
  const tops = mine.filter(n => !n.up || !inLec(n.up, l) || n.up.id === 'W');
  const base = Math.min(...tops.map(n => n.d)) - (tops.length > 1 ? 1 : 0);
  let g = tops[0];                                                // the part the whole lecture falls under
  while (g.up && g.up.id !== 'W' && !(g.n0 <= Math.max(l.n0, mine[0].n0) && g.n1 >= l.n1)) g = g.up;
  return l.fr = { mine, tops, base, g };
}
const rel = (n, l) => n.d - frame(l).base;
const mark = (n, l) => { const r = rel(n, l); return r < 1 ? '' : MK[(r - 1) % 9](n.up.kids.indexOf(n)); };
const pathMarks = (n, l) => { const o = []; for (let x = n; x && rel(x, l) >= 1; x = x.up) o.unshift(mark(x, l)); return o.join(' '); };
const chain = n => { const o = []; for (let x = n.up; x && x.id !== 'W'; x = x.up) o.unshift(x); return o; };

/* ---------- state ---------- */
const S = { way: 'head', depth: 'face', near: 'group', lang: 'both', side: true, ar: 'gr', who: 'all' };
let R = { v: 'chapter', a: ['3.5'] }, OPENS = new Set(), CUR = null, SHUT = null;
const L = { reader: c => `#reader/${c}`, chapter: c => `#chapter/${c}`, lec: (l, n) => `#lecture/${l.id}${n ? '/' + n : ''}`,
  div: id => `#division/${id.replace(/\./g, '-')}`, one: (w, p, n) => `#one/${w}/${DA.pass[p].from}${n ? '/' + n : ''}`, under: p => `#under/${DA.pass[p].from}` };
const passAt = loc => Math.max(0, DA.pass.findIndex(p => p.from === loc));
const held = c => c === '1.1';                                    // 402a1–403a2 falls in I.1 alone

/* ---------- pieces ---------- */
const lang = (o = 'Latin') => `<div class="tabs dk" role="group" aria-label="Language">${[['orig', o], ['both', 'Both'], ['en', 'English']].map(([k, t]) => `<button data-lang="${k}" aria-pressed="${S.lang === k}">${t}</button>`).join('')}</div>`
  + `<select class="sel ph" id="lg" aria-label="Language">${[['orig', o], ['both', 'Both'], ['en', 'English']].map(([k, t]) => `<option value="${k}"${S.lang === k ? ' selected' : ''}>${t}</option>`).join('')}</select>`;
const nav = on => `<nav class="tabs" aria-label="De anima">${[['reader', L.reader(S.ch || '3.5'), 'Text'], ['index', '#index', 'Chapters'], ['division', '#division', 'Division'], ['one', S.cmp || L.one('philoponus', 0), 'Compare']].map(([k, h, t]) => `<a href="${h}"${k === on ? ' aria-current="page"' : ''}>${t}</a>`).join('')}</nav>`;
const menuI = '<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 5h14M3 10h14M3 15h14" stroke="currentColor" stroke-width="1.6"/></svg>';
const xI = '<svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M3 3l12 12M15 3L3 15" stroke="currentColor" stroke-width="1.7"/></svg>';
const lines = (g, off) => g.map((x, i) => `<p class="gl${off && off(x[0]) ? ' off' : ''}"><span class="n">${i ? (x[0].slice(0, 4) === g[i-1][0].slice(0, 4) ? x[0].slice(3) : x[0]) : x[0]}</span>${esc(x[1])}</p>`).join('');
const paras = t => t.split(/\n+/).filter(Boolean).map(p => `<p>${esc(p.trim())}</p>`).join('');
const gkBetween = (a, z) => G.slice(IX[a], IX[z] + 1);
const two = (a, b, c = '') => `<div class="two${S.lang === 'both' ? '' : ' one1'} ${c}">${S.lang !== 'en' ? a : ''}${S.lang !== 'orig' ? b : ''}</div>`;
const aqP = (n, noNum) => `<div class="pr" id="n${n}" data-n="${n}">${noNum ? '' : `<span class="no">n. ${n}</span>`}${two(`<div lang="la">${paras(AQ[n][0])}</div>`, `<div>${paras(AQ[n][1])}</div>`)}</div>`;

/* one row of a lecture's division: every level indented on a desktop, the path on a phone */
function row(n, l, o = {}){
  const path = phone(), r = Math.max(0, rel(n, l) - (o.shift || 0)), far = !inLec(n, l);
  const i = path ? 0 : r;
  const right = far ? `Lect. ${n.l}${n.l1 > n.l && !hits(n, l) ? '–' + n.l1 : ''}` : '';
  const to = far && !hits(n, l) ? L.lec(lecOf(n.n0), n.n0) : L.lec(l, Math.max(n.n0, l.n0));
  return `<a class="sr${path ? ' path' : ''}${far ? ' far' : ''}" style="--i:${i}" data-id="${n.id}" data-lv="${r + 1}" href="${to}"><span class="m">${path ? pathMarks(n, l) : mark(n, l)}</span><span class="t">${T(n.en)}</span>${right ? `<span class="r">${right}</span>` : ''}</a>`;
}
function tree(n, l, o){
  let h = row(n, l, o);
  if (hits(n, l)) n.kids.forEach(k => { h += tree(k, l, o); });
  return h;
}
const lx = (l, on) => `<a class="lx" href="${L.lec(l)}"${on ? ' aria-current="page"' : ''}><b>Lect. ${l.l}</b><span class="c">${lecCh(l)}</span><span class="s">${T(l.subj)}</span></a>`;
function sidebar(l){
  const f = frame(l), i = l.k, bk = DA.lectures.filter(x => x.b === l.b);
  const own = f.tops.length > 1 ? f.tops.map(t => tree(t, l)).join('') : f.tops[0].kids.map(k => tree(k, l)).join('');
  let h = `<div class="top"><span class="lab">Book ${ROM[l.b]}</span><button class="ib" data-side="0" aria-label="Close the contents">${xI}</button></div>`;
  if (S.near === 'names') h += bk.map(x => x === l ? `<div class="cur" id="cur">${lx(x, 1)}${own}</div>` : lx(x)).join('');
  if (S.near === 'step') {
    const side = x => x ? `<div class="near">${lx(x)}${frame(x).tops.map(t => `<a class="sr" data-id="${t.id}" href="${L.lec(x, t.n0)}"><span class="t">${T(t.en)}</span></a>`).join('')}</div>` : '';
    h += side(DA.lectures[i-1]) + `<div class="cur" id="cur">${lx(l, 1)}${own}</div>` + side(DA.lectures[i+1]);
  }
  if (S.near === 'group') {
    const g = f.g, p = g.up || N.W, sh = g.d - f.base;
    h += `<a class="up" href="${p.id === 'W' ? '#division' : L.div(p.id)}">${p.id === 'W' ? 'De anima' : T(p.en)}</a>`;
    h += p.kids.map(k => k === g
      ? `<div class="sib has" id="cur"><a class="sr far" style="color:var(--redi)" data-id="${k.id}" href="${L.div(k.id)}"><span class="t">${T(k.en)}</span><span class="r">Lect. ${k.l}${k.l1 > k.l && k.b === k.b1 ? '–' + k.l1 : ''}</span></a>${k.kids.map(x => tree(x, l, { shift: sh })).join('')}</div>`
      : `<div class="sib"><a class="sr far" data-id="${k.id}" href="${L.lec(lecOf(k.n0), k.n0)}"><span class="t">${T(k.en)}</span><span class="r">Lect. ${k.l}${k.l1 > k.l && k.b === k.b1 ? '–' + k.l1 : ''}</span></a></div>`).join('');
  }
  return h;
}
/* a heading in the text: flush left, its level told by its type; a phone keeps the whole path before it */
function head(n, l, leaf){
  const r = rel(n, l), m = phone() || S.depth === 'full' ? pathMarks(n, l) : mark(n, l);
  return `<h3 class="dh l${Math.min(9, Math.max(1, r))}${leaf ? ' leaf' : ''}" aria-level="${Math.max(1, r) + 2}" data-h="${n.id}" data-r="${r}">${m ? `<span class="pm">${m}</span>` : ''}${T(n.en)}<span class="bk">${rng(n.from, n.to)}</span></h3>`;
}

/* ---------- Aquinas, one lecture (D) ---------- */
function vLecture(id, at){
  const l = LE[id], f = frame(l), single = f.tops.length === 1, ns = []; for (let n = l.n0; n <= l.n1; n++) ns.push(n);
  const c0 = l.ch[0][0];
  let h = `<header class="hd"><button class="ib" data-side="${S.side ? 0 : 1}" aria-label="Contents" aria-expanded="${S.side}">${menuI}</button><span class="w">Aquinas</span>`
    + l.ch.map(x => `<a class="on" href="${L.chapter(x[0])}">${rom(x[0])}</a>`).join('<span class="cite">and</span>') + `<span class="bk dk">${rng(l.from, l.to)}</span><span class="sp"></span><a class="btn dk" data-todiv href="${L.div(f.tops[0].id)}">Whole division</a><a class="on ph" data-todiv href="${L.div(f.tops[0].id)}">Division</a>${lang()}</header>`;
  let m = `<div class="lh"><p class="cite">Book ${ROM[l.b]} · ${nn(l.n0, l.n1)}</p><h1>Lecture ${l.l}</h1><p class="cite" style="font-size:16px">${T(l.subj)}</p></div>`;
  // Aristotle: set out by part where the English has been placed, else whole
  m += `<section class="ar" aria-label="Aristotle"><div class="hh"><span class="lab">Aristotle</span><span class="bk">${rng(l.from, l.to)}</span><span class="sp"></span><span class="cite dk">Wallace (1882)</span></div>`;
  if (l.parts) {
    const seen = new Set(single ? [f.tops[0].id] : []);
    l.parts.forEach(p => { const n = N[p.id];
      const up = chain(n).filter(x => inLec(x, l) && !seen.has(x.id)); up.forEach(x => { seen.add(x.id); m += head(x, l); });
      m += `<div class="part">${head(n, l, 1)}${two(`<div lang="grc">${lines(p.gr)}</div>`, `<div class="wa">${paras(p.en)}</div>`)}</div>`; });
  } else m += two(`<div lang="grc">${lines(gkBetween(l.from, l.to))}</div>`, `<div class="wa">${l.wal.map(w => paras(w[1])).join('')}</div>`);
  m += '</section><section class="tx" aria-label="Aquinas">';
  m += `<div class="cols">${two('<span class="cite">Marietti, ed. Pirotta (1959)</span>', '<span class="cite">Foster–Humphries (1951)</span>')}</div>`;
  const done = new Set(single ? [f.tops[0].id] : []);
  const put = n => { let o = ''; f.mine.filter(x => x.n0 === n && !done.has(x.id)).forEach(x => { done.add(x.id); const leaf = !x.kids.length; if (leaf || !l.parts) o += head(x, l, leaf); }); return o; };
  ns.forEach((n, i) => {
    const leaf = f.mine.find(x => !x.kids.length && x.n0 === n), intro = i === 0 && leaf && leaf.n1 > n && f.mine.filter(x => x.n0 === n).length > 2;
    m += intro ? aqP(n) + put(n) : put(n) + aqP(n);
  });
  const p = DA.lectures[l.k-1], x = DA.lectures[l.k+1];
  m += `</section><nav class="nx" aria-label="Lectures">${p ? `<a href="${L.lec(p)}">‹ ${p.b !== l.b ? ROM[p.b] + ', ' : ''}Lect. ${p.l}<span>${T(p.subj)}</span></a>` : ''}${x ? `<a class="r" href="${L.lec(x)}">${x.b !== l.b ? ROM[x.b] + ', ' : ''}Lect. ${x.l} ›<span>${T(x.subj)}</span></a>` : ''}</nav>`;
  h += `<div class="wrap"><aside class="side" aria-label="Contents">${sidebar(l)}</aside><main class="main" id="main" tabindex="-1">${m}</main></div>`;
  app.innerHTML = h; body('lec');
  side(at || l.n0);
  if (at) jump('n' + at); 
}
function body(c){ document.body.dataset.depth = S.depth; document.body.className = c + (S.side && !phone() ? '' : ' noside'); }
/* the part being read, marked in the contents; "Division" opens there */
function side(n){
  const l = LE[R.a[0]], f = frame(l), all = f.mine.filter(x => x.n0 <= n && n <= x.n1), under = x => { while (x && x !== CUR) x = x.up; return x; },
    at = CUR && all.some(under) && CUR.n0 === n ? all.filter(under) : all, low = Math.max(...at.map(x => x.n0)),
    leaf = at.filter(x => x.n0 === low).sort((a, b) => a.d - b.d || a.k - b.k).pop() || f.mine[0];                      // the smallest part this paragraph opens or continues
  CUR = leaf; const on = $$('.side .sr').find(a => a.dataset.id === leaf.id);
  $$('.side .sr[aria-current]').forEach(a => a.removeAttribute('aria-current')); if (on) on.setAttribute('aria-current', 'true');
  $$('[data-todiv]').forEach(a => a.href = L.div(leaf.id));
}
function centre(){ const s = $('.side'), c = $('#cur'); if (s && c) s.scrollTop = Math.max(0, c.offsetTop - (R.v === 'one' ? 110 : S.near === 'names' ? (phone() ? 130 : 190) : 250)); }
function jump(id){ const e = document.getElementById(id); if (!e) return false; const h = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--hh')) || 60;
  const k = e.previousElementSibling && e.previousElementSibling.matches('.dh') ? e.previousElementSibling : e; scrollTo(0, k.getBoundingClientRect().top + scrollY - h - ($('.cols') ? 46 : $('.band') ? $('.band').offsetHeight : 0) - 6); return true; }

/* ---------- the whole division ---------- */
const lvl = n => n.d - 1;
function vDivision(id){
  const want = id && N[id.replace(/-/g, '.')]; CUR = want || null;
  if (want) chain(want).forEach(x => OPENS.add(x.id));
  if (!OPENS.size) N.W.kids.forEach(k => { OPENS.add(k.id); k.kids.forEach(x => OPENS.add(x.id)); });
  app.innerHTML = `<header class="hd"><a class="w dk" href="#index">De anima</a>${nav('division')}<span class="sp"></span><div class="lv dk" role="group" aria-label="Open to level">Open to${[1, 2, 3, 4, 6].map(k => `<button data-lv="${k}">${k}</button>`).join('')}<button data-lv="99">All</button></div><input class="fi dk" id="fd" type="search" placeholder="Find a part" aria-label="Find a part"></header>`
    + `<main id="main" tabindex="-1"><div class="dv"><div class="tree" id="tree" role="tree" aria-label="Aquinas’s division of De anima" tabindex="0"></div><aside class="pv" id="pv" aria-label="The part chosen"></aside></div><div class="dr" id="dr"></div></main>`;
  body('div'); drawTree(); drawPart(); drill();
  const on = $('.sel1'); if (on) { const t = $('#tree'); t.scrollTop = on.offsetTop - t.clientHeight / 2; }
}
function visible(){ const o = [], go = n => n.kids.forEach(k => { o.push(k); if (OPENS.has(k.id)) go(k); }); go(N.W); return o; }
const find = q => { const t = q.trim().toLowerCase(); return t.length < 2 ? null : DA.division.filter(n => n.id !== 'W' && n.en.toLowerCase().replace(/_/g, '').includes(t)); };
let Q = '';
function drawTree(){
  const f = find(Q), list = f || visible();
  $('#tree').innerHTML = `<div class="tr th"><span style="padding-left:28px">Part</span><span>Chapter</span><span>Aristotle</span><span>Lecture</span></div>` + (list.length ? list.map(n => { const l = lecOf(n.n0);
    return `<div class="tr d${f ? 9 : lvl(n)}${n === CUR ? ' sel1' : ''}" role="treeitem" aria-level="${n.d}" ${n.kids.length ? `aria-expanded="${OPENS.has(n.id)}"` : ''} aria-selected="${n === CUR}" data-row="${n.id}"><div class="a" style="--i:${f ? 0 : lvl(n)}"><button class="tw" tabindex="-1" data-tw="${n.id}" aria-expanded="${OPENS.has(n.id)}" aria-label="Its parts"${n.kids.length && !f ? '' : ' disabled'}></button><button class="t" data-pick="${n.id}">${f && n.up.id !== 'W' ? `<span class="pa">${T(n.up.en)}</span>` : ''}${T(n.en)}</button></div><span class="bk">${chs(n)}</span><span class="bk">${rng(n.from, n.to)}</span><a class="lk" href="${L.lec(l, n.n0)}">${lecs(n)}</a></div>`; }).join('') : `<p class="empty">No part has “${esc(Q)}”.</p>`);
}
const facts = n => `<p class="bk" style="white-space:normal">${chs(n)} · ${rng(n.from, n.to)}<br>${lecs(n)} · ${nn(n.n0, n.n1)}</p>`;
const reads = n => { const l = lecOf(n.n0), c = chapOf(n.from); return `<div class="bs"><a class="btn go" href="${L.lec(l, n.n0)}">Read lecture ${l.l}</a><a class="btn" href="${L.chapter(c)}">Chapter ${rom(c)}</a></div>`; };
const quote = n => `<p class="lab">Aquinas, n. ${n.said}</p><p class="la" lang="la">${esc(n.la)}</p><p class="lab">Aristotle begins</p><p class="gr" lang="grc">${esc(n.gr)} …</p>`;
function drawPart(){
  const n = CUR, p = $('#pv'); if (!n || n.id === 'W') { p.innerHTML = `<h2>De anima</h2><p class="bk">I, lect. 1 – III, lect. 18</p><div class="kids" style="margin-top:18px">${N.W.kids.map(k => `<a href="${L.div(k.id)}">${T(k.en)}</a>`).join('')}</div>`; return; }
  p.innerHTML = `<h2>${T(n.en)}</h2>${facts(n)}${reads(n)}${quote(n)}${n.kids.length ? `<p class="lab">${n.kids.length} ${n.kids[0].a ? 'in number' : n.kids.length > 1 ? 'parts' : 'part'}</p><div class="kids">${n.kids.map(k => `<a href="${L.div(k.id)}">${T(k.en)}</a>`).join('')}</div>` : ''}`; p.scrollTop = 0;
}
let CR = false;
const drow = k => `<a href="${L.div(k.id)}"><span>${T(k.en)}</span><span class="k">${chs(k)} · ${lecs(k)}</span><span class="q">${k.kids.length || ''}</span><span class="g">${k.kids.length ? '›' : ''}</span></a>`;
function drill(){
  const n = CUR || N.W, d = $('#dr'), top = n.id === 'W'; let h = '';
  if (top) { const f = find(Q); h = `<input class="fi" id="fp" type="search" placeholder="Find a part" aria-label="Find a part" value="${esc(Q)}"><h2>De anima</h2><div class="rows" id="dro">${(f || N.W.kids).map(drow).join('') || `<p class="empty">No part has “${esc(Q)}”.</p>`}</div>`; }
  else {
    const c = chain(n), show = CR || c.length < 3 ? c : c.slice(-1), hid = c.length - show.length, sb = n.up.kids, i = sb.indexOf(n);
    h = `<nav class="crumb" aria-label="Above this part"><a href="#division">De anima</a>${hid ? `<button data-cr>${hid} more above</button>` : ''}${show.map(x => `<a href="${L.div(x.id)}">${T(x.en)}</a>`).join('')}</nav><h2>${T(n.en)}</h2>${facts(n)}${reads(n)}`
      + (n.kids.length ? `<div class="rows">${n.kids.map(drow).join('')}</div>` : '') + quote(n)
      + (sb.length > 1 ? `<div class="sbs">${i ? `<a class="ib" href="${L.div(sb[i-1].id)}" aria-label="The part before">‹</a>` : '<span></span>'}<span>${i + 1} of ${sb.length}</span>${sb[i+1] ? `<a class="ib" href="${L.div(sb[i+1].id)}" aria-label="The part after">›</a>` : '<span></span>'}</div>` : '');
  }
  d.innerHTML = h;
}

/* ---------- by book and chapter: the index ---------- */
const lecsIn = c => DA.lectures.filter(l => l.ch.some(x => x[0] === c));
const span = (l, c) => l.ch.find(x => x[0] === c);
const count = w => NOTES.filter(n => n.by === w).length;
const subjIn = (l, c) => { const s = span(l, c), f = frame(l); if (l.ch.length === 1) return l.subj; const x = f.mine.filter(n => n.n0 >= s[1] && n.n1 <= s[2]).sort((a, b) => a.d - b.d)[0] || f.mine.find(n => !n.kids.length && n.n0 <= s[1] && n.n1 >= s[1]); return x ? x.en : l.subj; };
function vIndex(){
  const w = S.who, books = [1, 2, 3];
  const table = `<table class="it dk"><thead><tr><th>Chapter</th><th>Aquinas<small>all of De anima</small></th>${GREEKS.map(g => `<th class="g">${BY[g].name}<small>402a1–403a2</small></th>`).join('')}</tr></thead><tbody>${books.map(b => `<tr><th colspan="6" scope="rowgroup">Book ${ROM[b]}</th></tr>` + DA.chapters.filter(c => c.b === b).map(c =>
    `<tr><td class="c1"><a href="${L.chapter(c.id)}"><b>${c.c}</b><span class="bk">${rng(c.from, c.to)}</span></a></td><td class="lz">${lecsIn(c.id).map(l => `<a href="${L.lec(l, l.ch.length > 1 ? span(l, c.id)[1] : 0)}"><span class="k">Lect. ${l.l}</span><span>${T(subjIn(l, c.id))}</span></a>`).join('')}</td>${GREEKS.map(g => `<td class="g">${held(c.id) ? `<a href="${L.one(g, 0)}">${count(g)} ${g === 'philoponus' || g === 'simplicius' ? 'notes' : 'parts'}</a>` : '<span class="no" title="Not here yet">–</span>'}</td>`).join('')}</tr>`).join('')).join('')}</tbody></table>`;
  const opt = ['all', ...ORDER].map(k => `<option value="${k}"${w === k ? ' selected' : ''}>${k === 'all' ? 'Every commentator' : BY[k].name}</option>`).join('');
  const li = c => { const aq = lecsIn(c.id), gr = held(c.id);
    if (w !== 'all' && w !== 'aquinas' && !gr) return `<div class="ng"><b>${c.c}</b><span>Not here yet</span></div>`;
    const t = w === 'all' || w === 'aquinas' ? aq.map(l => `<span class="d">Lect. ${l.l}&ensp;${T(subjIn(l, c.id))}</span>`).join('') : `<span class="d">${count(w)} ${w === 'philoponus' || w === 'simplicius' ? 'notes' : 'parts'}, 402a1–403a2</span>`;
    return `<a href="${L.chapter(c.id)}"><b>${c.c}</b><span class="bk">${rng(c.from, c.to)}</span><span class="go">›</span>${t}${w === 'all' && gr ? `<span class="d">Themistius, Philoponus, Simplicius, Sophonias, to 403a2</span>` : ''}</a>`; };
  const list = `<div class="ph"><select class="sel" id="wh" aria-label="Commentator" style="padding-left:0;margin-top:6px">${opt}</select>${w === 'all' ? '<p class="cite">Greek commentators: I.1 only, to 403a2</p>' : ''}<div class="il">${books.map(b => `<h2 class="bh">Book ${ROM[b]}</h2><div class="ix">${DA.chapters.filter(c => c.b === b).map(li).join('')}</div>`).join('')}</div></div>`;
  app.innerHTML = `<header class="hd"><a class="w dk" href="#index">De anima</a>${nav('index')}</header><main class="pg1" id="main" tabindex="-1"><h1>Commentary by chapter</h1>${table}${list}</main>`; body('idx');
}

/* ---------- one chapter ---------- */
function vChapter(id){
  const c = CH[id]; S.ch = id; const p = DA.chapters[c.k-1], x = DA.chapters[c.k+1];
  const gr = gkBetween(c.from, c.to);
  const text = `<div class="tabs" role="group" aria-label="Aristotle" style="margin:0 0 12px -12px">${[['gr', 'Greek'], ['en', 'Wallace (1882)']].map(([k, t]) => `<button data-ar="${k}" aria-pressed="${S.ar === k}">${t}</button>`).join('')}</div>${S.ar === 'gr' ? `<div lang="grc">${lines(gr)}</div>` : `<div class="wa">${paras(DA.wallace[id].t)}</div>`}`;
  let w = `<div class="ct"><h1 class="big">${rom(id)}</h1><span class="bk">${rng(c.from, c.to)}</span><span class="sp"></span>${p ? `<a class="ib" href="${L.chapter(p.id)}" aria-label="Chapter ${rom(p.id)}">‹</a>` : ''}${x ? `<a class="ib" href="${L.chapter(x.id)}" aria-label="Chapter ${rom(x.id)}">›</a>` : ''}</div>`;
  w += `<details class="a1 ph"><summary><span class="bk">Aristotle</span><span class="s">${esc(gr[0][1])}</span></summary><div class="in">${text}</div></details>`;
  const aq = `<section class="sec"><div class="hb"><h2>Aquinas</h2><span class="cite">${nn(span(lecsIn(id)[0], id)[1], span(lecsIn(id).pop(), id)[2])}</span></div>${lecsIn(id).map(l => lecBlock(l, id)).join('')}</section>`;
  if (held(id)) {
    const sec = g => { const ns = NOTES.filter(n => n.by === g).sort((a, b) => a.p - b.p); return `<section class="sec"><details${g === (S.openWho || 'themistius') ? ' open' : ''}><summary><h2>${BY[g].name}</h2><span class="cite">${ns.length} ${ns[0].lemma ? 'notes' : 'parts'}, to 403a2</span></summary>${ns.map(n => `<a class="nr" href="${L.one(g, n.p, n.id)}"><span class="bk">${rng(n.from, n.to)}</span><span class="t${n.lemma ? ' gk' : ''}">${n.lemma ? esc(n.lemma.split(' ').slice(0, 9).join(' ') + (n.lemma.split(' ').length > 9 ? ' …' : '')) : esc(first(n.en, 90))}</span><span class="cite">${n.cite}</span></a>`).join('')}<p class="mis">403a3–b19<span>Not here yet</span></p></details></section>`; };
    w += GREEKS.slice(0, 3).map(sec).join('') + aq + sec('sophonias');
  } else w += aq + `<section class="sec" aria-label="Not here yet">${GREEKS.map(g => `<p class="mis"><span class="u" style="font-weight:600">${BY[g].name}</span><span>Not here yet</span></p>`).join('')}</section>`;
  app.innerHTML = `<header class="hd"><a class="w dk" href="#index">De anima</a>${nav('index')}</header><main class="c2" id="main" tabindex="-1"><div class="tx1 dk">${text}</div><div class="w1">${w}</div></main>`; body('chp');
}
const first = (t, k) => { if (t.length <= k) return t.replace(/\s+/g, ' '); const s = t.replace(/\s+/g, ' ').slice(0, k); return s.slice(0, s.lastIndexOf(' ')) + '\u00a0…'; };
function lecBlock(l, id){
  const [, a, z] = span(l, id), part = l.ch.length > 1, f = frame(l);
  let rows = f.mine.filter(n => n.n0 <= z && n.n1 >= a && !(f.tops.length === 1 && n === f.tops[0]));
  if (!rows.length) rows = f.mine.filter(n => hits(n, l)).slice(-1);
  let h = `<div class="lc"><div class="l1"><h3>Lect. ${l.l}&ensp;${T(l.subj)}</h3><a class="btn go" href="${L.lec(l, part ? a : 0)}">Read</a></div>`;
  if (part) {
    h += `<div class="strip" role="img" aria-label="${nn(a, z)} of ${nn(l.n0, l.n1)}">`; for (let n = l.n0; n <= l.n1; n++) h += `<i class="${n >= a && n <= z ? (l.ch.filter(y => y[1] <= n && n <= y[2]).length > 1 ? 'b' : 'y') : ''}"></i>`;
    const mine = `<span>${nn(a, z)} on ${rom(id)}</span>`, o = l.ch.find(y => y[0] !== id), oth = `<a href="${L.chapter(o[0])}">${nn(o[1], o[2])} on ${rom(o[0])}</a>`;
    h += `</div><div class="stl">${o[1] < a ? oth + mine : mine + oth}</div>`;
  }
  h += rows.map(n => { const r = Math.max(0, rel(n, l) - 1), n0 = Math.max(n.n0, a), n1 = Math.min(n.n1, z);
    return `<a class="pt" style="--i:${Math.min(r, phone() ? 3 : 8)}" href="${L.lec(l, n0)}"><span class="m">${mark(n, l)}</span><span class="t">${T(n.en)}</span><span class="bk">${rng(n.from, n.to)}</span><span class="nn">${n0}${n1 > n0 ? '–' + n1 : ''}</span></a>`; }).join('');
  return h + '</div>';
}

/* ---------- comparison: one at a time ---------- */
const inPass = (w, i) => DA.pass[i].notes.map(x => NO[x]).filter(n => n.by === w);
const cmp = (a, b) => IX[a] - IX[b];
const reach = (w, i) => { const p = DA.pass[i]; return NOTES.filter(n => n.by === w && n.p < i && cmp(n.to, p.from) > 0).pop(); };   // an earlier note that runs on into this passage
const noteHead = n => n.by === 'aquinas' ? `<p class="cite">${rng(n.from, n.to)} · ${n.cite}</p>` : `<p class="cite">${rng(n.from, n.to)} · ${n.cite}</p>${n.lemma ? `<h2 lang="grc">${esc(n.lemma)}</h2>` : ''}`;
const noteBody = n => n.by === 'aquinas' ? n.ps.map(p => aqP(p)).join('') : (() => { const a = n.orig.split(/\n+/).filter(Boolean), b = n.en.split(/\n+/).filter(Boolean);
  return a.length === b.length ? a.map((t, i) => `<div class="pr">${two(`<div lang="grc" class="gk" style="font-size:1.07em">${paras(t)}</div>`, `<div>${paras(b[i])}</div>`)}</div>`).join('') : `<div class="pr">${two(`<div lang="grc" class="gk" style="font-size:1.07em">${paras(n.orig)}</div>`, `<div>${paras(n.en)}</div>`)}</div>`; })();
const heads = w => `<div class="hdr">${two(`<span class="cite">${esc(ed(BY[w]))}</span>`, `<span class="cite">${w === 'aquinas' ? 'Foster–Humphries (1951)' : 'AI translation (Draft)'}</span>`)}</div>`;
function vOne(w, loc, nid){
  S.cmp = L.one(w, passAt(loc));
  const i = passAt(loc), p = DA.pass[i], ns = inPass(w, i), r = !ns.length && reach(w, i), prev = NOTES.filter(n => n.by === w && n.p < i).pop(), next = NOTES.find(n => n.by === w && n.p > i);
  const who = () => ORDER.map(k => `<button data-who="${k}" aria-pressed="${k === w}" class="${inPass(k, i).length || reach(k, i) ? '' : 'no'}"${inPass(k, i).length || reach(k, i) ? '' : ` aria-label="${BY[k].name}, no note here"`}>${BY[k].name}</button>`).join('');
  let m = `<section class="band" aria-label="Aristotle"><button class="fold" data-fold aria-expanded="false"><span class="bk">${rng(p.from, p.to)}</span><span class="s">${esc(p.gr.map(x => x[1]).join(' '))}</span></button><div class="ba">${two(`<div lang="grc">${lines(p.gr)}</div>`, `<div class="wa"><p>${esc(p.en)}</p></div>`)}</div></section><div id="notes">`;
  m += heads(w);
  if (ns.length) m += ns.map(n => `<article class="nt" id="${n.id}">${noteHead(n)}${noteBody(n)}</article>`).join('');
  else if (r) m += `<p class="none-m">On these lines in his ${w === 'aquinas' ? r.cite.split(', ').pop() : 'note'} on <a href="${L.one(w, r.p, r.id)}">${rng(r.from, r.to)}</a></p>`;
  else m += `<p class="none-m">${BY[w].name} has no note on these lines.<br>${prev ? `<a href="${L.one(w, prev.p, prev.id)}">‹ ${rng(prev.from, prev.to)}</a>&emsp;` : ''}${next ? `<a href="${L.one(w, next.p, next.id)}">${rng(next.from, next.to)} ›</a>` : ''}</p>`;
  const a = DA.pass[i-1], z = DA.pass[i+1];
  m += `</div><nav class="nx" aria-label="Passages">${a ? `<a href="${L.one(w, i - 1)}">‹ ${rng(a.from, a.to)}<span class="gk">${esc(first(a.gr.map(x => x[1]).join(' '), 34))}</span></a>` : ''}${z ? `<a class="r" href="${L.one(w, i + 1)}">${rng(z.from, z.to)} ›<span class="gk">${esc(first(z.gr.map(x => x[1]).join(' '), 34))}</span></a>` : ''}</nav>`;
  app.innerHTML = `<header class="hd"><button class="ib" data-side="${S.side ? 0 : 1}" aria-label="Passages" aria-expanded="${S.side}">${menuI}</button><div class="tabs dk" role="group" aria-label="Commentator">${who()}</div><a class="on ph" href="${L.chapter('1.1')}">I.1</a><span class="bk ph">${rng(p.from, p.to)}</span><span class="sp"></span><a class="on dk" href="${L.chapter('1.1')}">I.1</a>${lang(w === 'aquinas' ? 'Latin' : 'Greek')}</header>`
    + `<div class="wrap one"><aside class="side" aria-label="Passages"><div class="top"><span class="lab">I.1, to 403a2</span><button class="ib" data-side="0" aria-label="Close the passages">${xI}</button></div>${DA.pass.map((q, k) => `<a class="ps${inPass(w, k).length || reach(w, k) ? '' : ' none'}" href="${L.one(w, k)}"${k === i ? ' aria-current="true" id="cur"' : ''}><span class="bk">${q.from}</span><span>${esc(first(q.gr.map(x => x[1]).join(' '), 40))}</span></a>`).join('')}</aside><main class="main" id="main" tabindex="-1">${m}</main></div><div class="foot ph" role="group" aria-label="Commentator">${who()}</div>`;
  body('onev'); if (nid) jump(nid);
}

/* ---------- comparison: everyone under the text ---------- */
function vUnder(loc){
  S.cmp = '#under';
  const pg = DA.pass.map((p, i) => {
    let r = '', none = [];
    ORDER.forEach(w => { const ns = inPass(w, i), e = !ns.length && reach(w, i);
      ns.forEach((n, k) => { const open = S.open && S.open.has(n.id), t = S.lang === 'orig' ? (w === 'aquinas' ? AQ[n.ps[0]][0] : n.orig) : (w === 'aquinas' ? AQ[n.ps[0]][1] : n.en);
        r += `<div class="ro" ${open ? 'data-open' : ''} id="u-${n.id}"><button data-ro="${n.id}" aria-expanded="${!!open}"><span class="who${k ? ' again' : ''}">${BY[w].name}</span><span class="op${S.lang === 'orig' && w !== 'aquinas' ? ' gk' : ''}">${esc(first(t, 260))}</span><span class="cite">${n.cite}</span><span class="plus" aria-hidden="true">${open ? '–' : '+'}</span></button>${open ? `<div class="full">${n.lemma ? `<div class="nt" style="padding:12px 0 0"><h2 lang="grc">${esc(n.lemma)}</h2></div>` : ''}${heads(w)}${noteBody(n)}</div>` : ''}</div>`; });
      if (e) r += `<div class="ro also"><a href="#u-${e.id}" data-near="${e.id}"><span class="who">${BY[w].name}</span><span>${w === 'aquinas' ? e.cite.split(', ').pop() + ', on ' : 'On '}${rng(e.from, e.to)}, above</span></a></div>`;
      if (!ns.length && !e) none.push(BY[w].name); });
    return `<section class="pg" id="p-${p.from}" data-from="${p.from}"><div class="q two${S.lang === 'both' ? '' : ' one1'}"><div lang="grc">${lines(p.gr)}</div>${S.lang === 'orig' ? '' : `<div class="wa"><p>${esc(p.en)}</p></div>`}</div>${r}${none.length ? `<p class="ro mis">No note<span>${none.join(', ')}</span></p>` : ''}</section>`; }).join('');
  app.innerHTML = `<header class="hd"><a class="w dk" href="${L.chapter('1.1')}">De anima I.1</a>${nav('one')}<span class="sp"></span>${lang('Greek')}</header><main class="un" id="main" tabindex="-1">${pg}</main>`; body('und');
  if (loc && document.getElementById('p-' + loc)) scrollTo(0, document.getElementById('p-' + loc).offsetTop - $('.hd').offsetHeight);
}

/* ---------- the reader, with a way in ---------- */
function starts(b){                                               // every line of the book where a comment begins
  const m = {}; const add = (loc, o) => (m[loc] = m[loc] || []).push(o);
  if (b === 1) NOTES.filter(n => n.by !== 'aquinas').forEach(n => add(n.from, { t: BY[n.by].name, r: rng(n.from, n.to), s: n.lemma ? first(n.lemma, 60) : first(n.en, 80), g: !!n.lemma, h: L.one(n.by, n.p, n.id) }));
  DA.division.filter(n => n.b === b && !n.kids.length).forEach(n => { const l = lecOf(n.n0); add(n.from, { t: 'Aquinas', r: nn(n.n0, n.n1), s: n.en, h: L.lec(l, n.n0) }); });
  return m;
}
let ST = {};
function vReader(id){
  const c = CH[id], b = c.b; S.ch = id; ST = starts(b);
  const cs = DA.chapters.filter(x => x.b === b), mk = S.way === 'mark';
  const h = cs.map(x => { const g = gkBetween(x.from, x.to);
    const gl = g.map((y, i) => { const n = +y[0].match(/\d+$/)[0], show = i === 0 || n % 5 === 0 || n === 1, lab = i === 0 || n === 1 ? y[0].slice(3) : n; const m = mk && ST[y[0]];
      return `<p class="gl" data-l="${y[0]}">${m ? `<span class="n" data-mk="${y[0]}">${y[0].slice(3)}</span>` : show ? `<span class="n">${lab}</span>` : ''}${esc(y[1])}</p>`; }).join('');
    return `<section class="ch" id="ch-${x.id}" data-c="${x.id}"><div class="h"><h2 class="big">${x.c}</h2><span class="bk">Chapter ${x.c} · ${rng(x.from, x.to)}</span>${mk ? '' : `<a class="cm" href="${L.chapter(x.id)}">Commentary</a>`}</div>${two(`<div lang="grc">${gl}</div>`, `<div class="wa">${paras(DA.wallace[x.id].t)}</div>`)}</section>`; }).join('');
  app.innerHTML = `<header class="hd"><a class="w dk" href="#index">De anima</a><select class="sel" id="cs" aria-label="Chapter">${[1, 2, 3].map(k => `<optgroup label="Book ${ROM[k]}">${DA.chapters.filter(x => x.b === k).map(x => `<option value="${x.id}"${x.id === id ? ' selected' : ''}>${rom(x.id)}</option>`).join('')}</optgroup>`).join('')}</select><span class="sp"></span>${mk ? `<a class="on" href="${L.chapter(id)}" id="allc">Commentary</a>` : ''}${lang('Greek')}</header><main class="rdm" id="main" tabindex="-1">${h}</main>`; body('rdr');
  if (mk) marks();
  const e = document.getElementById('ch-' + id); scrollTo(0, e.offsetTop - $('.hd').offsetHeight + (phone() ? 14 : 0));
}
/* the marks: a line number in red where a comment begins; those closer than a fingertip share the first one's button */
function marks(){
  let last = -Infinity, at = null; const tops = $$('[data-mk]').map(s => [s, s.parentElement.getBoundingClientRect().top]);
  tops.forEach(([s, y]) => { const loc = s.dataset.mk;
    if (y - last < 45) { at.dataset.locs += ' ' + loc; s.remove(); return; }
    const b = document.createElement('button'); b.className = 'mk'; b.dataset.locs = loc; b.textContent = s.textContent; b.setAttribute('aria-label', 'Commentary at ' + loc); s.replaceWith(b); at = b; last = y; });
}
function openPop(btn){
  shut(); const locs = btn.dataset.locs.split(' '), items = locs.flatMap(l => ST[l].map(o => ({ ...o, l }))), c = chapOf(locs[0]);
  items.sort((a, b) => ORDER.indexOf(a.t.toLowerCase()) - ORDER.indexOf(b.t.toLowerCase()));
  const p = document.createElement('div'); p.className = 'pop'; p.setAttribute('role', 'dialog'); p.setAttribute('aria-label', 'Commentary at ' + locs[0]);
  p.innerHTML = `<div class="t"><span class="bk">${rng(locs[0], locs[locs.length - 1])}</span><button class="ib" data-shut aria-label="Close">${xI}</button></div>${items.map(o => `<a href="${o.h}">${o.t}<span style="grid-column:2;grid-row:1">${o.r}</span><span class="${o.g ? 'gk' : ''}">${T(o.s)}</span></a>`).join('')}<a class="all" href="${L.chapter(c)}">All on ${rom(c)}</a>`;
  document.body.append(p); const s = document.createElement('div'); s.className = 'shade on1'; s.dataset.shut = ''; document.body.append(s);
  if (!phone()) { const r = btn.getBoundingClientRect(); p.style.left = r.right + 14 + 'px'; p.style.top = r.top + scrollY - 10 + 'px'; const o = p.getBoundingClientRect(); if (o.bottom > innerHeight - 10) p.style.top = Math.max(scrollY + 70, scrollY + innerHeight - o.height - 14) + 'px'; }
  SHUT = btn; p.querySelector('button').focus({ preventScroll: true });
}
function shut(back){ $$('.pop,.shade').forEach(x => x.remove()); if (back && SHUT) SHUT.focus({ preventScroll: true }); SHUT = null; }

/* ---------- routes ---------- */
const V = { reader: a => CH[a[0]] && (vReader(a[0]), 1), index: () => (vIndex(), 1), chapter: a => CH[a[0]] && (vChapter(a[0]), 1),
  division: a => (!a[0] || N[a[0].replace(/-/g, '.')]) && (vDivision(a[0]), 1), lecture: a => LE[a[0]] && (!a[1] || lecOf(+a[1]) === LE[a[0]]) && (vLecture(a[0], +a[1] || 0), 1),
  one: a => BY[a[0]] && DA.pass.some(p => p.from === a[1]) && (!a[2] || NO[a[2]]) && (vOne(...a), 1), under: a => (!a[0] || DA.pass.some(p => p.from === a[0])) && (vUnder(a[0]), 1) };
let last = '', AT = 0;
function go(){
  const h = decodeURIComponent(location.hash.slice(1)) || 'chapter/3.5', [v, ...a] = h.split('/');
  if (v === 'division' && R.v !== 'division') { Q = ''; } CR = false; shut();
  R = { v, a }; scrollTo(0, 0); const ok = V[v] && V[v](a); document.body.dataset.ok = ok ? h : ''; if (!ok) { app.innerHTML = '<p class="empty" data-dead>Nothing here.</p>'; }
  if (v === 'lecture' || v === 'one') centre(); last = h; AT = scrollY; tell();
  if (v === 'division' && Q) $$('.fi').forEach(f => f.value = Q);
}
/* redraw where we stand: the same line of text stays at the same height, so two settings can be compared */
function redraw(){
  const v = R.v; let key = null, y = 0;
  const at = v === 'lecture' ? '.pr,.part' : v === 'reader' ? '.gl[data-l]' : v === 'under' ? '.pg' : null;
  if (at) { const top = $('.hd').offsetHeight + 8, all = $$(at).map(x => x.getBoundingClientRect()), whole = all.findIndex(x => x.top >= top && x.top < innerHeight * .6), e = whole >= 0 ? whole : all.findIndex(x => x.bottom > top);   // the first that begins in sight, or else the one being read
    if (e >= 0) { key = e; y = $$(at)[e].getBoundingClientRect().top; } }
  // the sidebar: the first of this lecture's parts in sight keeps its height; if the lecture's own heading is in sight, start over from it
  const s = $('.side'), st = s ? s.scrollTop : 0, sy = scrollY, own = s && v === 'lecture' && $('#cur') && st > $('#cur').offsetTop - 40 ? $$('#cur .sr:not(.far)').find(x => x.offsetTop > st + 60) : null, oy = own ? own.offsetTop - st : 0, wasOpen = document.body.classList.contains('openside');
  if (v === 'reader') { const a = $$('.ch').filter(x => x.getBoundingClientRect().top < 200).pop(); if (a) R.a = [a.dataset.c]; }
  if (v === 'lecture') vLecture(R.a[0]); else V[v](R.a);
  if (key !== null) { const e = $$(at)[key]; if (e) scrollTo(0, e.getBoundingClientRect().top + scrollY - y); } else scrollTo(0, sy);
  if (v === 'lecture') { track(); } if (own) { const e = $$('#cur .sr').find(x => x.dataset.id === own.dataset.id); $('.side').scrollTop = e.offsetTop - oy; } else if (v === 'lecture') centre(); else if (s) $('.side').scrollTop = st; if (wasOpen) document.body.classList.add('openside');
}
const tell = () => { try { if (parent !== window) parent.postMessage({ from: 'views', route: last, v: R.v, opt: { way: S.way, depth: S.depth, near: S.near } }, '*'); } catch (e) {} };
function track(){ if (R.v !== 'lecture') return; const t = innerHeight * .34; const p = $$('.tx .pr').filter(x => x.getBoundingClientRect().top < t).pop(); if (p) side(+p.dataset.n); else if (LE[R.a[0]]) side(LE[R.a[0]].n0); }
let raf = 0; addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; track(); if (R.v === 'reader') { const a = $$('.ch').filter(x => x.getBoundingClientRect().top < 200).pop(); if (a) { S.ch = a.dataset.c; $('#cs').value = S.ch; const k = $('#allc'); if (k) k.href = L.chapter(S.ch); } } }); }, { passive: true });
addEventListener('hashchange', go);
let wide = innerWidth; addEventListener('resize', () => { if ((wide <= 900) !== (innerWidth <= 900) || (R.v === 'reader' && S.way === 'mark' && wide !== innerWidth)) redraw(); wide = innerWidth; });

addEventListener('click', e => {
  const q = s => e.target.closest(s); let b;
  if ((b = q('[data-shut]'))) return shut(1);
  if ((b = q('.mk'))) return openPop(b);
  if ((b = q('[data-lang]'))) { S.lang = b.dataset.lang; redraw(); $(`[data-lang=${S.lang}]`).focus({ preventScroll: true }); return; }
  if ((b = q('[data-ar]'))) { S.ar = b.dataset.ar; const o = $('.a1'), was = o && o.open; redraw(); if (was) $('.a1').open = true; return; }
  if ((b = q('[data-side]'))) { if (phone()) { const o = document.body.classList.toggle('openside'); document.body.classList.toggle('noside', !o); if (o) { centre(); $('.side .ib').focus({ preventScroll: true }); } else $('.hd .ib').focus({ preventScroll: true }); }
    else { S.side = !S.side; document.body.classList.toggle('noside', !S.side); const k = $('.hd [data-side]'); k.dataset.side = S.side ? 0 : 1; k.setAttribute('aria-expanded', S.side); k.focus({ preventScroll: true }); } return; }
  if ((b = q('.side a')) && phone()) { document.body.classList.remove('openside'); document.body.classList.add('noside'); if (b.getAttribute('href') === '#' + last) { e.preventDefault(); go(); } return; }
  if ((b = q('[data-who]'))) { location.hash = L.one(b.dataset.who, passAt(R.a[1])).slice(1); return; }
  if ((b = q('[data-fold]'))) { const o = $('.band').classList.toggle('open'); b.setAttribute('aria-expanded', o); return; }
  if ((b = q('[data-ro]'))) { const id = b.dataset.ro; S.open = S.open || new Set(); const y = b.getBoundingClientRect().top, was = S.open.has(id); was ? S.open.delete(id) : S.open.add(id); vUnder(); const n = $(`[data-ro="${id}"]`), box = n.parentElement; scrollTo(0, box.getBoundingClientRect().top + scrollY - (was ? Math.max(y, $('.hd').offsetHeight + 8) : y)); n.focus({ preventScroll: true }); return; }
  if ((b = q('[data-near]'))) { e.preventDefault(); const n = document.getElementById('u-' + b.dataset.near); scrollTo(0, n.getBoundingClientRect().top + scrollY - $('.hd').offsetHeight - 8); n.querySelector('button').focus({ preventScroll: true }); return; }
  if ((b = q('[data-tw]'))) { const id = b.dataset.tw; OPENS.has(id) ? OPENS.delete(id) : OPENS.add(id); drawTree(); return; }
  if ((b = q('[data-pick]'))) { pick(b.dataset.pick); return; }
  if ((b = q('[data-lv]')) && b.matches('button')) { const k = +b.dataset.lv; OPENS = new Set(DA.division.filter(n => n.id !== 'W' && lvl(n) < k - 1).map(n => n.id)); if (!OPENS.size) OPENS.add('-'); $$('button[data-lv]').forEach(x => x.setAttribute('aria-pressed', x === b)); Q = ''; $('#fd').value = ''; drawTree(); return; }
  if ((b = q('[data-cr]'))) { CR = true; drill(); }
});
function pick(id){ CUR = N[id]; history.replaceState(null, '', L.div(id)); R.a = [id.replace(/\./g, '-')]; last = 'division/' + R.a[0]; const t = $('#tree'), y = t.scrollTop; drawTree(); t.scrollTop = y; drawPart(); drill(); tell(); }
addEventListener('dblclick', e => { const b = e.target.closest('[data-pick]'); if (b) location.hash = L.lec(lecOf(N[b.dataset.pick].n0), N[b.dataset.pick].n0).slice(1); });
addEventListener('change', e => { const t = e.target; if (t.id === 'lg') { S.lang = t.value; redraw(); } if (t.id === 'cs') location.hash = L.reader(t.value).slice(1); if (t.id === 'wh') { S.who = t.value; const y = scrollY; vIndex(); scrollTo(0, y); $('#wh').focus({ preventScroll: true }); } });
addEventListener('input', e => { if (e.target.id === 'fd') { Q = e.target.value; drawTree(); } if (e.target.id === 'fp') { Q = e.target.value; const f = find(Q); $('#dro').innerHTML = (f || N.W.kids).map(drow).join('') || `<p class="empty">No part has “${esc(Q)}”.</p>`; } });
addEventListener('keydown', e => {
  if (e.key === 'Escape') { if ($('.pop')) return shut(1); if (document.body.classList.contains('openside')) return $('.side .ib').click(); }
  if (R.v !== 'division' || e.target.matches('input') || phone()) return;
  const v = find(Q) || visible(), i = v.indexOf(CUR), n = CUR; let to = null;
  if (e.key === 'ArrowDown') to = v[i + 1]; else if (e.key === 'ArrowUp') to = v[i - 1];
  else if (e.key === 'ArrowRight' && n && n.kids.length) { if (OPENS.has(n.id)) to = n.kids[0]; else { OPENS.add(n.id); to = n; } }
  else if (e.key === 'ArrowLeft' && n) { if (OPENS.has(n.id) && n.kids.length) { OPENS.delete(n.id); to = n; } else to = n.up.id !== 'W' ? n.up : null; }
  else if (e.key === 'Enter' && n && !e.target.closest('a,button')) { location.hash = L.lec(lecOf(n.n0), n.n0).slice(1); return; } else return;
  e.preventDefault(); if (to) { pick(to.id); const s = $('.sel1'), t = $('#tree'); t.focus({ preventScroll: true }); if (s.offsetTop < t.scrollTop + 40) t.scrollTop = s.offsetTop - 40; else if (s.offsetTop + 40 > t.scrollTop + t.clientHeight) t.scrollTop = s.offsetTop + 44 - t.clientHeight; }
});
/* the page of buttons around this one sets the options and the theme */
addEventListener('message', e => { const d = e.data; if (!d || d.to !== 'views') return;
  if ('theme' in d) theme(d.theme);
  let ch = false; ['way', 'depth', 'near'].forEach(k => { if (d.opt && d.opt[k] && d.opt[k] !== S[k]) { S[k] = d.opt[k]; ch = true; } });
  if (d.route && d.route !== last) { location.hash = d.route; if (d.sheet) setTimeout(() => sheet(true), 60); return; }
  if (ch) redraw(); if ('sheet' in d) sheet(d.sheet); });
function sheet(o){ if (!phone() || !$('.side')) return; document.body.classList.toggle('openside', o); document.body.classList.toggle('noside', !o); if (o) centre(); }
function theme(t){ document.documentElement.dataset.theme = t || (matchMedia('(prefers-color-scheme:dark)').matches ? 'dark' : 'light'); }
theme(new URLSearchParams(location.search).get('theme'));
new URLSearchParams(location.search).forEach((v, k) => { if (['way', 'depth', 'near', 'lang'].includes(k)) S[k] = v; });
window.VIEWS = { S, DA, NOTES, L, go: h => { location.hash = h; }, N };
/* the web fonts change every height: if nobody has scrolled since a page opened, go back to the place asked for */
if (document.fonts) document.fonts.addEventListener('loadingdone', () => { if (Math.abs(scrollY - AT) < 2 && R.v !== 'division') { const o = document.body.classList.contains('openside'); go(); if (o) sheet(true); } });
go();
}
