/* Question 4b: the rail set out by Aristotle's chapters, with two tabs at its top. Drawn over ../app.html for its pictures only.
   By lectures: every chapter of the book, and under each the lectures that treat it (start from ?near=names).
   By division: the group of parts the lecture falls in, with each chapter named where it begins (start from ?near=group). */
const css = `
.side .top.tb{flex-wrap:wrap;gap:0;padding-bottom:0;border-bottom:1px solid var(--ink);margin-bottom:6px}
.side .top.tb .rt{display:flex;flex:1 0 100%;gap:0}
.side .top.tb .rt button{flex:1;min-height:44px;border:0;border-bottom:3px solid transparent;background:none;padding:0 2px;font:600 15px/1 var(--ui);color:var(--mid);cursor:pointer}
.side .top.tb .rt button[aria-selected=true]{color:var(--ink);border-bottom-color:var(--redi)}
.chh{display:flex;align-items:baseline;justify-content:space-between;gap:10px;min-height:44px;padding:13px 0 3px;border-top:1px solid var(--line);color:var(--ink);text-decoration:none;font:700 18px/1.2 var(--ui)}
.chh .bk{font-size:13.5px}
.chh.in{margin:8px 0 0}
.chh.on2>span:first-child{color:var(--redi)}
.side .lx,.side .cur>.lx{border-top:0;min-height:44px;padding:6px 0}
.side .lx b{font-size:15px}.side .lx .c{font-variant-numeric:tabular-nums}
.sib{border-top:0}.sib>.sr:first-child{padding-top:7px}
.up{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px;align-items:baseline}
@media (max-width:900px){.side .top.tb{padding:6px 8px 0 20px}.side .top.tb .rt{flex-basis:calc(100% - 12px);margin-right:12px}.side .top.tb .rt button{font-size:16px}.chh{font-size:19px}.side .lx b{font-size:16px}.side .lx{font-size:15.5px}}
`;
function rail(tab, css) {
  const G = {}, R = ['', 'I', 'II', 'III'], N = {}, side = document.querySelector('.side');
  DA.greek.forEach((g, i) => { if (!(g[0] in G)) G[g[0]] = i; }); DA.division.forEach(n => { N[n.id] = n; });
  const rom = c => R[c.b] + '.' + c.c, at = loc => DA.chapters.find(c => c.i0 <= G[loc] && G[loc] <= c.i1);
  const rng = (a, z) => { if (a === z) return a; const A = a.match(/(\d+)([ab])(\d+)/), Z = z.match(/(\d+)([ab])(\d+)/); return a + '–' + (A[1] !== Z[1] ? z : A[2] !== Z[2] ? Z[2] + Z[3] : Z[3]); };
  const span = (a, z) => a === z ? rom(a) : rom(a) + '–' + (a.b === z.b ? z.c : rom(z));
  const L = DA.lectures.find(l => '#lecture/' + l.id === location.hash.split('/').slice(0, 2).join('/'));
  const here = c => L.ch.some(x => x[0] === c.id);
  const head = (a, z, inner) => { const e = document.createElement('a'); e.className = 'chh' + (inner ? ' in' : '') + (a === z && here(a) ? ' on2' : ''); e.href = '#chapter/' + a.id; e.dataset.ch = a.id; e.innerHTML = `<span>${span(a, z)}</span><span class="bk">${rng(a.from, z.to)}</span>`; return e; };
  const st = document.createElement('style'); st.textContent = css; document.head.append(st);
  const top = side.querySelector('.top'); top.classList.add('tb');
  top.insertAdjacentHTML('beforeend', `<div class="rt" role="tablist" aria-label="Contents">${['By lectures', 'By division'].map((t, i) => `<button role="tab" aria-selected="${(tab === 'div') === !!i}">${t}</button>`).join('')}</div>`);
  if (tab === 'lec') {
    const own = [...side.querySelectorAll('.cur .sr:not(.far)')], lx = {}; side.querySelectorAll('.lx').forEach(a => { lx[a.getAttribute('href')] = a; });
    [...side.children].slice(1).forEach(e => e.remove());
    DA.chapters.filter(c => c.b === L.b).forEach(c => { side.append(head(c, c));
      DA.lectures.filter(l => l.ch.some(x => x[0] === c.id)).forEach(l => { const a = lx['#lecture/' + l.id].cloneNode(true), i0 = Math.max(G[l.from], c.i0), i1 = Math.min(G[l.to], c.i1);
        a.querySelector('.c').textContent = rng(DA.greek[i0][0], DA.greek[i1][0]);
        if (l !== L) return side.append(a);
        const d = document.createElement('div'); d.className = 'cur'; if (l.ch[0][0] === c.id) d.id = 'cur'; d.append(a, ...own.filter(r => at(N[r.dataset.id].from) === c || (at(N[r.dataset.id].from).i0 < DA.chapters.find(x => x.id === l.ch[0][0]).i0 && l.ch[0][0] === c.id))); side.append(d); }); });
  } else {
    let last = null, wide = false; const up = side.querySelector('.up'), sibs = [...side.querySelectorAll('.sib')], rows = [...side.querySelectorAll('.sib .sr')];
    const ids = sibs.map(s => N[s.querySelector('.sr').dataset.id]); if (up) up.insertAdjacentHTML('beforeend', `<span class="bk">${span(at(ids[0].from), at(ids[ids.length - 1].to))}</span>`);
    rows.forEach((r, i) => { const n = N[r.dataset.id], a = at(n.from), shut = !(rows[i + 1] && rows[i + 1].dataset.id.startsWith(n.id + '.')) && !(rows[i + 1] && N[rows[i + 1].dataset.id].p === n.id), z = shut ? at(n.to) : a;
      if (a !== last || (wide && a === last && !(shut && z !== a))) { const sib = r.parentElement, first = sib.firstElementChild === r; (first ? sib : r).before(head(a, z, !first)); last = z; wide = z !== a; }
      else if (z !== last && G[z.from] > G[last.from]) { const e = r.querySelector('.r') || r.appendChild(Object.assign(document.createElement('span'), { className: 'r' })); e.textContent = (e.textContent ? e.textContent + ' · ' : '') + 'to ' + rom(z); } });
  }
  if (innerWidth <= 900) { document.body.classList.add('openside'); document.body.classList.remove('noside'); }
  /* open at the chapter being read, with the one before it in sight if there is room for both */
  const list = [...side.querySelectorAll('.chh')], k = list.findIndex(e => e.classList.contains('on2')), to = tab === 'div' ? side.children[1] : innerWidth > 900 && k > 0 && list[k].offsetTop - list[k - 1].offsetTop < 260 ? list[k - 1] : list[k];
  side.scrollTop = 0; side.scrollTop = Math.max(0, to.getBoundingClientRect().top - top.getBoundingClientRect().bottom - (tab === 'div' ? 6 : -1));
}
module.exports = { rail: tab => `(${rail})(${JSON.stringify(tab)},${JSON.stringify(css)})` };
