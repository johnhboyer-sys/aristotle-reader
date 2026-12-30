{
const $ = (s, r = document) => r.querySelector(s), esc = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const root = document.documentElement, dark = matchMedia('(prefers-color-scheme: dark)');
const theme = () => { if (!root.dataset.theme || root.dataset.auto) { root.dataset.auto = 1; root.dataset.theme = dark.matches ? 'dark' : 'light'; } };
theme(); dark.addEventListener('change', theme);
const DESIGNS = {
  corner: ['Corner (my pick)', 'The card keeps one place at the lower right, over the English or in the margin. It goes to the top right when it would hide the English of the word. <b>Gives up:</b> your eye travels to it.'],
  level: ['Level with the word', 'The card opens across from the word, in the margin where there is room. <b>Gives up:</b> it moves with every word, and covers the English just below.'],
  bar: ['Heading bar', 'The answer goes in the empty part of the heading and covers nothing. A form with several words hangs a card under the heading, over the English. <b>Gives up:</b> it is the farthest from the text.'],
};
const VIEWS = { greek: 'Greek', both: 'Both', compare: 'Compare' }, SIZES = { s: 'Small type', m: 'Medium type', l: 'Large type' };
root.dataset.size = 's';
  const W = window.WORDS, app = $('#app'), slot = $('#slot');
  let mode = DESIGNS[location.hash.slice(1)] ? location.hash.slice(1) : 'corner', view = 'both', tok = null, card = null, shown = -1, atTop = false;
  const less = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const X = '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 3.5l9 9M12.5 3.5l-9 9" stroke="currentColor" stroke-width="1.5" fill="none"/></svg>';
  const chev = (d) => `<svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="${d}" stroke="currentColor" stroke-width="1.6" fill="none"/></svg>`;
  const LEFT = chev('M11.5 3.5L6 9l5.5 5.5'), RIGHT = chev('M6.5 3.5L12 9l-5.5 5.5');
/*CORE*/
/*TIMES*/
  const text = () => $(view === 'compare' ? '#T-compare .b-text' : '#T-both .b-text');
  const headFoot = () => $('.dk-head').getBoundingClientRect().bottom;
  const place = (t) => { const l = t.closest('.b-gl')?.id.match(/^L(\w+)-(.+)$/); return `Book VI${l ? ` · ${l[1]}${l[2]}` : ''}`; };
  const groups = () => { const cs = cardsFor(tok.dataset.k); return cs.length === 1 ? [{ ...cs[0], ids: [cs[0].id] }] : grouped(cs); };
  const step = `<span class="wc-n"><button type="button" data-step="-1" aria-label="Previous word">${LEFT}</button><button type="button" data-step="1" aria-label="Next word">${RIGHT}</button></span>`;
  const shut = `<button type="button" class="wc-x" data-close aria-label="Close">${X}</button>`;

  // ── where the last column of English stands, and the lines that answer the tapped word
  function column() {
    const t = text(), row = tok.closest('.b-row'), cols = view === 'greek' ? [] : [...row.querySelectorAll('.b-ec')], col = cols.at(-1);
    const cs = getComputedStyle(t), g = row.querySelector('.b-gc').getBoundingClientRect(), e = col?.getBoundingClientRect();
    return { col, left: e ? e.left - 40 : g.right + 12, right: (e || g).right, margin: root.clientWidth - (e || g).right };
  }
  function partner(col) {
    if (!col) return null;
    const m = tok.closest('.b-gl').id.match(/^L(\d+)([ab])-(\d+)/), n = (c, l) => (parseInt(c) * 2 + (c.endsWith('b') ? 1 : 0)) * 100 + +l, here = n(m[1] + m[2], m[3]);
    let hit = null;
    for (const s of col.querySelectorAll('.bk-seg')) { const k = s.querySelector('.bk-num[data-bekker-line]'); if (k) { const at = n(k.dataset.bekkerColumn, k.dataset.bekkerLine); if (at <= here) hit = [s, at]; else break; } }
    if (!hit) return null;
    const r = hit[0].getBoundingClientRect(), lh = 34, y = r.top + Math.min(r.height - lh, (here - hit[1]) / 5 * r.height);
    return { top: Math.max(r.top, y - lh * .5), bottom: Math.min(r.bottom, y + lh * 1.5) };
  }
  const width = (c) => c.margin >= 290 ? Math.min(340, c.margin - 24) : !c.col ? 256 : Math.min(340, c.right - c.left + c.margin - 20);

  function body(gs) {
    if (!gs.length) return `<div class="wc-b"><div class="wc-one"><p class="wc-l"><b lang="grc" style="color:inherit">${esc(tok.textContent)}</b></p><p class="wc-p">${place(tok)}</p></div></div><div class="wc-f">${step}</div>`;
    const lsjb = `<button type="button" class="lsj" data-lsj="0" aria-expanded="false">LSJ entry</button>`;
    if (gs.length === 1) return `<div class="wc-b"><div class="wc-one">${lemma(gs[0])}<p class="wc-p">${said(gs[0].rows)}</p></div></div><div class="wc-f">${gs[0].key ? lsjb : ''}${times(gs[0]).replace(' times in Aristotle', ' uses')}${step}</div>`;
    return `<div class="wc-b wc-many">${gs.map((c, i) => `<button type="button" class="wc-row" data-lsj="${i}" aria-expanded="false">${lemma(c)}<p class="wc-p">${said(c.rows)}</p></button>`).join('')}</div><div class="wc-f">${lsjb}${step}</div>`;
  }
  function draw(fresh) {
    const gs = groups(), c = column();
    card?.remove(); slot.innerHTML = ''; shown = -1;
    card = document.createElement('aside'); card.setAttribute('role', 'region'); card.setAttribute('aria-label', `Word: ${tok.textContent}`); card.setAttribute('aria-live', 'polite');
    if (mode === 'bar' && gs.length <= 1) {
      card.className = 'dk-bar'; slot.append(card);
      card.innerHTML = gs.length ? `<div class="dk-say">${lemma(gs[0])}<p class="wc-p">${said(gs[0].rows)}</p></div><div class="wc-f">${gs[0].key ? '<button type="button" class="lsj" data-lsj="0" aria-expanded="false">LSJ entry</button>' : ''}${step}</div>${shut}` : `<div class="dk-say"><p class="wc-l"><b lang="grc" style="color:inherit">${esc(tok.textContent)}</b></p><p class="wc-p">${place(tok)}</p></div><div class="wc-f">${step}</div>${shut}`;
      const s = $('.dk-say', card);
      if (s.scrollHeight <= 58 && s.scrollWidth <= s.clientWidth + 1) return finish(fresh);
      card.remove(); slot.innerHTML = ''; card = card.cloneNode(false);
    }
    card.className = 'wc dk-card'; card.innerHTML = shut + body(gs); app.append(card);
    card.style.width = `${width(c)}px`;
    const h = card.offsetHeight, top = headFoot(), foot = innerHeight, w = tok.getClientRects()[0], p = partner(c.col), hits = (y) => p && c.margin < 290 && y < p.bottom && y + h > p.top;
    if (mode === 'corner') {
      const low = foot - 20 - h, high = top + 12;
      if (fresh) atTop = false;
      if (hits(atTop ? high : low) && !hits(atTop ? low : high)) atTop = !atTop;
      card.style.top = `${atTop ? high : low}px`; card.dataset.up = atTop ? '' : '1';
    } else if (mode === 'bar') { card.style.top = `${top}px`; card.dataset.up = ''; card.classList.add('hang'); }
    else {
      let y;
      if (c.margin >= 290) y = w.top - 8;
      else { const under = Math.max(w.bottom, p && p.top < foot && p.bottom > top && Math.abs(p.top - w.top) < 200 ? p.bottom : 0) + 8, over = Math.min(w.top, p && p.bottom > top && p.top < foot && Math.abs(p.top - w.top) < 200 ? p.top : 1e6) - 8 - h; y = under + h <= foot - 12 ? under : over >= top + 8 ? over : foot - 12 - h; }
      y = Math.min(Math.max(top + 10, y), foot - 12 - h);
      card.style.top = `${y}px`; card.dataset.up = y - top > foot - y - h ? '1' : '';
    }
    finish(fresh);
  }
  function finish(fresh) { if (fresh) card.classList.add('new'); }
  // ── the entry: against the card's edge, over the English. Its height is settled before it is fetched.
  function lsj(i) {
    $('.wc-entry')?.remove();
    shown = i === shown ? -1 : i;
    const cs = cardsFor(tok.dataset.k), g = groups()[shown];
    if (g) {
      const c = column(), r = card.getBoundingClientRect(), top = headFoot(), el = document.createElement('section'), bar = card.classList.contains('dk-bar');
      const up = !bar && card.dataset.up === '1', room = up ? r.top - top - 8 : innerHeight - (bar ? top : r.bottom) - 12, all = cs.filter((q) => g.ids.includes(q.id) && q.key);
      el.className = `wc-entry dk-entry ${up ? 'up' : 'down'}`; el.tabIndex = 0; el.setAttribute('aria-label', `LSJ entry: ${g.head}`);
      el.style.height = `${Math.min(room, 560)}px`; el.style.width = `${c.margin >= 290 || !c.col ? width(c) : Math.min(440, c.right - c.left + c.margin - 20)}px`;
      if (up) el.style.bottom = `${innerHeight - r.top - 1}px`; else el.style.top = `${(bar ? top : r.bottom) - 1}px`;
      el.innerHTML = `<p class="wc-place"><span lang="grc">${esc(tok.textContent)}</span> · ${place(tok)}</p>${all.map((q) => `<div class="wc-e">${(cs.length > 1 || bar) && times(q) ? `<p class="wc-eh">${times(q)}</p>` : ''}<div class="grammata-mount" data-key="${esc(q.key)}">Looking up…</div></div>`).join('') || '<p>No LSJ entry for this word.</p>'}`;
      app.append(el); el.querySelectorAll('.grammata-mount').forEach(entry);
    }
    for (const b of card.querySelectorAll('[data-lsj]')) { const on = shown >= 0 && (b.classList.contains('lsj') || +b.dataset.lsj === shown); b.setAttribute('aria-expanded', on); if (b.classList.contains('lsj')) b.textContent = on ? 'Hide entry' : 'LSJ entry'; }
  }
/*ENTRY*/
  function show(t, focus) {
    const fresh = !card; $('.wc-entry')?.remove();
    tok?.classList.remove('active'); tok = t; t.classList.add('active'); draw(fresh);
    if (focus) t.focus({ preventScroll: true });
  }
  function close() { if (!card) return; const t = tok; $('.wc-entry')?.remove(); card.remove(); slot.innerHTML = ''; card = null; tok = null; shown = -1; t.classList.remove('active'); t.focus({ preventScroll: true }); }
  const toks = () => [...text().querySelectorAll('.tok')];
  function move(d) {
    const l = toks(), n = l[l.indexOf(tok || document.activeElement) + d]; if (!n) return;
    const r = n.getClientRects()[0]; if (r.top < headFoot() + 6 || r.bottom > innerHeight - 20) scrollBy(0, r.top - innerHeight * .45);
    if (card) show(n, true); else n.focus({ preventScroll: true });
  }
  function controls() {
    $('#designs').innerHTML = Object.entries(DESIGNS).map(([k, [n]]) => `<button type="button" data-mode="${k}" aria-pressed="${k === mode}">${n}</button>`).join('');
    $('#note').innerHTML = `${DESIGNS[mode][1]}<br>In all three the text never moves and the Aa choice “Word panel” is no longer needed. In Greek alone, a window under 1,170px has too thin a margin: the card covers some line ends.`;
    $('#views').innerHTML = Object.entries(VIEWS).map(([k, n]) => `<button type="button" data-view-to="${k}" aria-pressed="${k === view}">${n}</button>`).join('');
    $('#sizes').innerHTML = Object.entries(SIZES).map(([k, n]) => `<button type="button" data-size="${k}" aria-label="${n}" aria-pressed="${root.dataset.size === k}">A</button>`).join('');
  }
  function setView(v) {
    const y = tok && tok.getBoundingClientRect().top, i = tok ? toks().indexOf(tok) : -1; const was = card; if (was) close();
    view = v; $('#T-both').hidden = v === 'compare'; $('#T-compare').hidden = v !== 'compare';
    const t = $('#T-both .b-text'); t.dataset.view = v === 'greek' ? 'greek' : 'both'; t.classList.toggle('view-greek', v === 'greek'); t.classList.toggle('view-both', v !== 'greek');
    if (i >= 0) { const n = toks()[i]; scrollBy(0, n.getBoundingClientRect().top - y); if (was) show(n); }
  }
  let down = null;
  document.addEventListener('pointerdown', (e) => { down = [e.clientX, e.clientY]; });
  document.addEventListener('click', (e) => {
    const t = e.target.closest('button, .tok, a');
    if (!t) { if (card && !e.target.closest('.wc, .wc-entry, .dk-bar, .dk-top, .dk-head') && !getSelection().toString() && down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 5) close(); return; }
    const d = t.dataset;
    if (t.classList.contains('tok')) { if (!getSelection().toString()) { if (t === tok) close(); else show(t); } }
    else if ('close' in d) close();
    else if (d.step) move(+d.step);
    else if (d.lsj) lsj(t.classList.contains('lsj') && shown >= 0 ? shown : +d.lsj);
    else if (d.mode) { mode = d.mode; atTop = false; controls(); if (tok) { $('.wc-entry')?.remove(); draw(false); } }
    else if (d.viewTo) { setView(d.viewTo); controls(); }
    else if (d.size) { root.dataset.size = d.size; controls(); if (tok) { $('.wc-entry')?.remove(); draw(false); } }
    else if (d.try) { const n = toks().find((x) => x.textContent === d.try); scrollBy(0, n.getBoundingClientRect().top - innerHeight * .45); show(n); }
  });
  document.addEventListener('keydown', (e) => {
    const on = e.target.classList?.contains('tok');
    if (e.key === 'Escape') { if (shown >= 0) lsj(shown); else close(); }
    else if (on && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); show(e.target); }
    else if (on && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) { e.preventDefault(); move(e.key === 'ArrowRight' ? 1 : -1); }
    else if (on && card && e.key === 'l' && !e.metaKey && !e.ctrlKey) lsj(shown >= 0 ? shown : 0);
  });
  addEventListener('resize', () => { if (tok) { $('.wc-entry')?.remove(); draw(false); } });
  controls();
  scrollTo(0, 0);
}
