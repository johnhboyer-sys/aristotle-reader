/* Folding for the contents list. fold(cur, options) works on one lecture's block (.cur) of the contents: its rows are a.sr with
   data-id and data-lv, the level. The same function draws the pictures (build.cjs) and runs on the page.
   start 'few': a list of more than `fit` rows starts with as many whole levels open as fit in that many; 'all': every part open.
   The branch of the part being read is open too. What the reader opens or closes wins over both, and is kept in localStorage under `key`. */
function fold(cur, { start = 'few', fit = 10, key = '' } = {}) {
  const rows = [...cur.querySelectorAll('a.sr')], lv = r => +r.dataset.lv, id = r => r.dataset.id, up = new Map(), kids = new Map(rows.map(r => [r, []])), line = [];
  for (const r of rows) { while (line.length && lv(line.at(-1)) >= lv(r)) line.pop(); const p = line.at(-1) || null; up.set(r, p); if (p) kids.get(p).push(r); line.push(r); }
  let top = Math.min(...rows.map(lv)); const last = Math.max(...rows.map(lv)); let limit = top;
  for (let k = top; k <= last; k++) if (rows.filter(r => lv(r) <= k).length <= fit) limit = k;
  const folds = limit < last;
  let mine = { all: null, open: {} }, here = rows.find(r => r.getAttribute('aria-current') === 'true') || rows[0];
  if (key) try { mine = { ...mine, ...JSON.parse(localStorage.getItem(key) || '{}') }; } catch (e) {}
  const keep = () => { if (key) try { localStorage.setItem(key, JSON.stringify(mine)); } catch (e) {} };
  const above = r => { const o = []; for (let x = up.get(r); x; x = up.get(x)) o.push(x); return o; };
  const open = r => id(r) in mine.open ? mine.open[id(r)] : (mine.all ?? start === 'all') || lv(r) < limit || r === here || above(here).includes(r);
  const seen = r => above(r).every(open);
  const all = document.createElement('button'); all.type = 'button'; all.className = 'fall';
  if (folds) cur.querySelector('.lx').after(all);
  const arrow = new Map();
  for (const r of rows) { const w = document.createElement('div'); w.className = 'rw'; r.replaceWith(w); w.append(r);
    if (kids.get(r).length) { const b = document.createElement('button'); b.type = 'button'; b.className = 'far1'; b.setAttribute('aria-label', 'Parts of “' + r.querySelector('.t').textContent + '”');
      b.innerHTML = '<svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>';
      b.addEventListener('click', () => { mine.open[id(r)] = !open(r); keep(); draw(); }); w.append(b); arrow.set(r, b); } }
  function draw() {
    for (const r of rows) { r.parentElement.hidden = !seen(r); if (arrow.has(r)) arrow.get(r).setAttribute('aria-expanded', open(r)); }
    /* a closed branch shows the reader's place on the nearest heading in sight */
    const at = seen(here) ? here : above(here).find(seen);
    for (const r of rows) if (r === at) r.setAttribute('aria-current', 'true'); else r.removeAttribute('aria-current');
    all.textContent = rows.every(open) ? 'Show fewer' : `Show all ${rows.length} parts`;
  }
  all.addEventListener('click', () => { mine = { all: !rows.every(open), open: {} }; keep(); draw(); });
  draw();
  return { rows, folds, limit, shown: () => rows.filter(seen).map(id), read: i => { here = rows.find(r => id(r) === i) || here; draw(); }, reset: () => { mine = { all: null, open: {} }; if (key) try { localStorage.removeItem(key); } catch (e) {} here = rows[0]; draw(); } };
}
