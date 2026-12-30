{
const $ = (s, r = document) => r.querySelector(s), esc = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const NAMES = { a: 'Small sheet', b: 'Beside', today: 'Today' };
const SIZES = { s: 'Small type', m: 'Medium type', l: 'Large type' };
const sizes = () => `<span class="wc-sizes" role="group" aria-label="Type size">${Object.entries(SIZES).map(([k, n]) => `<button type="button" data-size="${k}" aria-label="${n}" aria-pressed="${document.documentElement.dataset.size === k}">A</button>`).join('')}</span>`;
const root = document.documentElement;
const dark = matchMedia('(prefers-color-scheme: dark)');
const theme = () => { if (!root.dataset.theme || root.dataset.auto) { root.dataset.auto = 1; root.dataset.theme = dark.matches ? 'dark' : 'light'; } };
theme(); dark.addEventListener('change', theme);
const framed = window.FRAMED, frameMode = location.hash.slice(1);
const app = $('#app');
root.dataset.size = 's';

if (!framed && innerWidth > 700) {
  $('#reader').remove();
  $('#wide').hidden = false;
  const each = (m) => { for (const f of document.querySelectorAll('iframe')) f.contentWindow.postMessage(m, '*'); };
  document.addEventListener('click', (e) => {
    const c = e.target.closest('[data-try]'), z = e.target.closest('[data-size]');
    if (c) each({ tryWord: c.dataset.try });
    if (z && z !== root) { root.dataset.size = z.dataset.size; $('#wide .wc-sizes').outerHTML = sizes(); $(`#wide [data-size=${z.dataset.size}]`).focus(); each({ size: z.dataset.size }); }
  });
  $('#wide .wc-in').insertAdjacentHTML('beforeend', sizes());
  $('#wide .row').innerHTML = Object.entries(NAMES).map(([k, n]) => `<figure><iframe src="phone.html#${k}" title="${n}"></iframe></figure>`).join('');
} else start();

function start() {
  $('#wide')?.remove();
  $('#reader').hidden = false;
  const W = window.WORDS;
  let mode = NAMES[frameMode] ? frameMode : 'a', tok = null, tall = false, open = '', card = null, before = null;
  const less = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const barFoot = () => $('.wc-bar').getBoundingClientRect().bottom;
  const X = '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 3.5l9 9M12.5 3.5l-9 9" stroke="currentColor" stroke-width="1.5" fill="none"/></svg>';
  const chev = (d) => `<svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="${d}" stroke="currentColor" stroke-width="1.6" fill="none"/></svg>`;
  const LEFT = chev('M11.5 3.5L6 9l5.5 5.5'), RIGHT = chev('M6.5 3.5L12 9l-5.5 5.5'), UP = chev('M3.5 11.5L9 6l5.5 5.5');

  // ── the same cards the reader builds (WordPopup.svelte), with readings limited to a dialect put last
  const DIA = ['attic', 'epic', 'doric', 'ionic', 'aeolic', 'homeric'];
  function split(parse) {
    const m = /\(([^)]*)\)\s*$/.exec(parse), named = m ? m[1].split(/\s+/).filter((w) => DIA.includes(w)) : [];
    if (!named.length) return { text: parse.trim(), dialect: '' };
    return { text: parse.slice(0, m.index).trim(), dialect: named.includes('attic') ? '' : named.length === 1 ? `${named[0]} only` : named.join(' ') };
  }
  const BETA = { a: 'α', b: 'β', g: 'γ', d: 'δ', e: 'ε', z: 'ζ', h: 'η', q: 'θ', i: 'ι', k: 'κ', l: 'λ', m: 'μ', n: 'ν', c: 'ξ', o: 'ο', p: 'π', r: 'ρ', s: 'σ', t: 'τ', u: 'υ', f: 'φ', x: 'χ', y: 'ψ', w: 'ω' };
  const MARK = { ')': '\u0313', '(': '\u0314', '/': '\u0301', '\\': '\u0300', '=': '\u0342', '|': '\u0345', '+': '\u0308' };
  function greek(b) {
    let up = false;
    const s = [...b.replace(/\d+$/, '')].map((c) => { if (c === '*') { up = true; return ''; } if (MARK[c]) return MARK[c]; const g = BETA[c] ?? c; if (up && BETA[c]) { up = false; return g.toUpperCase(); } return g; }).join('');
    return s.replace(/σ$/, 'ς').normalize('NFC');
  }
  function cardsFor(k) {
    const out = [], by = new Map();
    for (const a of (mode === 'today' ? W.A : W.B)[k] || []) {
      const keys = a.lsj.length ? a.lsj : [''], exact = keys.length === 1;
      for (const q of keys) {
        const id = a.page ? `page:${a.page}` : q || `lemma:${a.lemma}`;
        let c = by.get(id);
        if (!c) { c = { id, key: q, head: a.page ? W.L[a.page]?.head || greek(a.page) : W.H[q]?.head || greek(a.lemma), hom: a.page ? '' : W.H[q]?.hom || '', gloss: a.gloss, exact, rows: [], ref: W.L[a.page || q] || null }; by.set(id, c); out.push(c); }
        if (exact) { if (a.gloss) c.gloss = a.gloss; else if (!c.exact) c.gloss = ''; c.exact = true; } else if (!c.exact && !c.gloss) c.gloss = a.gloss;
        const r = split(a.parse);
        if (!c.rows.some((x) => x.text === r.text && x.dialect === r.dialect)) c.rows.push(r);
      }
    }
    return out;
  }
  const sorted = (rows) => [...rows].sort((x, y) => !!x.dialect - !!y.dialect);
  const said = (rows) => sorted(rows).map((r, i, l) => `<span>${esc(r.text)}${r.dialect ? ` (${r.dialect})` : ''}${i < l.length - 1 ? ' ·' : ''}</span>`).join(' ');
  // One row a headword: νέω A, B and C are one row, so that νόος is in sight beside them.
  function grouped(cs) {
    const by = new Map();
    for (const c of cs) { const g = by.get(c.head); if (!g) by.set(c.head, { ...c, hom: '', glosses: [c.gloss], rows: [...c.rows] }); else { if (!g.glosses.includes(c.gloss)) g.glosses.push(c.gloss); for (const x of c.rows) if (!g.rows.some((y) => y.text === x.text && y.dialect === x.dialect)) g.rows.push(x); } }
    return [...by.values()].map((g) => ({ ...g, gloss: g.glosses.filter(Boolean).join(' / ') }));
  }
  const lemma = (c) => `<p class="wc-l"><b lang="grc">${esc(c.head)}</b>${c.hom ? `<sup>${c.hom}</sup>` : ''}<i>${esc(c.gloss)}</i></p>`;
  const place = (t) => { const l = t.closest('.b-gl')?.id.match(/^L(\w+)-(.+)$/), ch = t.closest('[data-chapter]')?.dataset.chapter; return `Book VI, chapter ${ch}${l ? ` · ${l[1]}${l[2]}` : ''}`; };

  const full = (cs) => cs.map((c) => `<section class="b-card"><p class="b-lem" lang="grc">${esc(c.head)}${c.hom ? `<small lang="en">${c.hom}</small>` : ''}</p>${c.gloss ? `<p class="b-gls">${esc(c.gloss)}</p>` : ''}
    <ul class="b-prs">${(mode === 'today' ? c.rows : sorted(c.rows)).map((r) => `<li>${esc(r.text)}${r.dialect ? ` <em>${r.dialect}</em>` : ''}</li>`).join('')}</ul>
    <p class="b-card-f">${c.key ? `<button type="button" data-entry="${esc(c.id)}" aria-expanded="${open === c.id}">${open === c.id ? 'Hide' : 'Show'} the LSJ entry</button>` : ''}${times(c)}</p>
    ${open === c.id ? `<div class="card-entry"><div class="grammata-mount" data-key="${esc(c.key)}">Looking up…</div></div>` : ''}</section>`).join('');
  const times = (c) => c.ref ? `<a href="https://aristotle.johnhboyer.com/lemma/${c.ref.slug}/">${c.ref.count.toLocaleString('en-US')} times in Aristotle</a>` : '';
  const step = `<span class="wc-n"><button type="button" data-step="-1" aria-label="Previous word">${LEFT}</button><button type="button" data-step="1" aria-label="Next word">${RIGHT}</button></span>`;
  const shut = `<button type="button" class="wc-x" data-close aria-label="Close">${X}</button>`;
  const grab = () => `<div class="wc-top"><button type="button" class="wc-grab" data-grab aria-expanded="${tall}" aria-label="${tall ? 'Show less' : 'Show more'}"></button></div>`;

  function body(cs) {
    if (!cs.length) return `<div class="wc-b fits"><div class="wc-one"><p class="wc-l"><b lang="grc" style="color:inherit">${esc(tok.textContent)}</b></p><p class="wc-p">${place(tok)}</p></div></div><div class="wc-f">${step}</div>`;
    if (cs.length === 1) return `<div class="wc-b"><div class="wc-one">${lemma(cs[0])}<p class="wc-p">${said(cs[0].rows)}</p></div></div><div class="wc-f">${cs[0].key ? `<button type="button" class="lsj" data-entry="${esc(cs[0].id)}">LSJ entry</button>` : ''}${mode === 'b' ? times(cs[0]).replace(' times in Aristotle', ' uses') : times(cs[0])}${step}</div>`;
    return `<div class="wc-b wc-many">${grouped(cs).map((c) => `<button type="button" class="wc-row" data-entry="${esc(c.id)}">${lemma(c)}<p class="wc-p">${said(c.rows)}</p></button>`).join('')}</div><div class="wc-f"><button type="button" class="lsj" data-grab>LSJ entries</button>${step}</div>`;
  }

  function draw(fresh) {
    const cs = cardsFor(tok.dataset.k), was = card?.isConnected ? card.offsetHeight : 0, asSheet = mode === 'a' || mode === 'c' || tall;
    const el = document.createElement('aside');
    el.setAttribute('role', 'dialog'); el.setAttribute('aria-label', `Word: ${tok.textContent}`); el.tabIndex = -1;
    if (mode === 'today') {
      el.className = 'b-side';
      el.innerHTML = `<div class="b-side-h"><p class="b-w" lang="grc">${esc(tok.textContent)}</p><p class="b-loc">${place(tok)}</p><button type="button" class="b-x" data-close aria-label="Close">${X}</button></div><div class="b-side-b">${full(cs)}<p class="b-keys"><button type="button" data-step="-1">← Previous word</button><button type="button" data-step="1">Next word →</button></p></div>`;
    } else if (asSheet && tall) {
      el.className = 'wc wc-sheet tall';
      el.innerHTML = `${grab()}${shut}<div class="wc-b"><p class="wc-place"><span lang="grc">${esc(tok.textContent)}</span> · ${place(tok)}</p>${full(cs)}</div><div class="wc-f">${step}</div>`;
    } else if (mode === 'a') {
      el.className = 'wc wc-sheet';
      el.innerHTML = `${grab()}${shut}${body(cs)}`;
    } else if (mode === 'c') {
      el.className = 'wc wc-sheet wc-line';
      const top = cs.length > 1 ? `<p class="wc-l">${grouped(cs).map((c) => `<b lang="grc">${esc(c.head)}</b><i>${esc(c.gloss)}</i>`).join(' &nbsp; ')}</p>` : cs.length ? lemma(cs[0]) : `<p class="wc-l"><b lang="grc" style="color:inherit">${esc(tok.textContent)}</b></p>`;
      const foot = cs.length > 1 ? `${grouped(cs).length} dictionary words` : cs.length ? said(cs[0].rows) : place(tok);
      el.innerHTML = `<button type="button" class="wc-open" data-grab aria-expanded="false"><span style="min-width:0">${top}<p class="wc-p">${foot}</p></span>${UP}</button>${shut}`;
    } else {
      el.className = 'wc wc-pop';
      el.innerHTML = `<span class="wc-tip"></span>${shut}${body(cs)}`;
    }
    const focusIn = card?.contains(document.activeElement), label = document.activeElement?.getAttribute?.('aria-label');
    const kept = !fresh && card ? $('.wc-b, .b-side-b', card)?.scrollTop : 0;
    card?.remove(); app.append(el); card = el;
    if (fresh) el.classList.add('new');
    const b = $('.wc-b', el); b?.classList.toggle('fits', b.scrollHeight <= b.clientHeight + 1);
    if (el.classList.contains('wc-pop')) putBeside();
    else if (was && mode !== 'today' && !less()) { const h = el.offsetHeight; if (Math.abs(h - was) > 2) el.animate([{ transform: `translateY(${h - was}px)` }, { transform: 'none' }], { duration: 180, easing: 'ease-out' }); }
    if (fresh) el.focus({ preventScroll: true });
    else if (focusIn) ([...el.querySelectorAll('[aria-label]')].find((x) => x.getAttribute('aria-label') === label) || el).focus({ preventScroll: true });
    const hold = $('.wc-b, .b-side-b', el); if (kept && hold) hold.scrollTop = kept;
    const m = $('.grammata-mount', el); if (m) entry(m);
    clear();
  }
  const shards = new Map();
  async function entry(m) {
    const n = W.S[m.dataset.key];
    try {
      if (!shards.has(n)) shards.set(n, fetch(`lsj/${n}.json`).then((r) => r.json()));
      const html = (await shards.get(n))[m.dataset.key];
      if (!m.isConnected) return;
      m.innerHTML = html || 'Word data is not available here.';
      const holder = m.closest('.wc-b, .b-side-b'), sec = m.closest('.b-card');
      if (holder && mode !== 'today') holder.scrollTop = Math.max(0, sec.offsetTop - holder.offsetTop + 6);
    } catch { shards.delete(n); m.textContent = 'Word data is not available here.'; }
  }
  function putBeside() {
    const r = tok.getClientRects()[0], h = card.offsetHeight, w = card.offsetWidth, gap = 11;
    const up = r.bottom + gap + h > innerHeight - 10 && r.top - gap - h > barFoot() + 6;
    const left = Math.min(Math.max(12, r.left + r.width / 2 - w / 2), innerWidth - w - 12);
    card.classList.toggle('up', up);
    card.style.left = `${left}px`; card.style.top = `${scrollY + (up ? r.top - gap - h : r.bottom + gap)}px`;
    $('.wc-tip', card).style.left = `${Math.min(Math.max(14, r.left + r.width / 2 - left), w - 14)}px`;
  }
  // ── the word stays clear of the card (John, 25 Dec 2026): one movement, and none when it is in sight already
  let glide = 0;
  function clear() {
    cancelAnimationFrame(glide);
    const r = tok.getClientRects()[0], c = card.getBoundingClientRect(), top = barFoot(), pop = card.classList.contains('wc-pop');
    const foot = pop ? innerHeight : innerHeight - card.offsetHeight, last = pop && !card.classList.contains('up') ? c.bottom - 0 : r.bottom;
    if (r.top >= top && last <= foot) return;
    const room = Math.max(0, Math.min(31, (foot - top - (last - r.top)) / 2));
    const by = r.top < top ? r.top - top - room : last - foot + (pop ? 10 : room), from = scrollY;
    if (less()) return scrollTo(0, from + by);
    const t0 = performance.now();
    const go = () => { const t = Math.min(1, (performance.now() - t0) / 320), e = t * t * (3 - 2 * t); scrollTo(0, from + by * e); if (t < 1) glide = requestAnimationFrame(go); };
    glide = requestAnimationFrame(go);
  }

  function show(t) {
    const fresh = !card, back = card && tall && mode !== 'today';
    tok?.classList.remove('active'); tok = t; t.classList.add('active'); open = '';
    if (fresh) { before = t; tall = false; } else if (back && mode === 'b') tall = false;
    draw(fresh);
  }
  function close() {
    if (!card) return;
    const t = tok; card.remove(); card = null; tall = false; open = ''; t.classList.remove('active'); tok = null;
    t.focus({ preventScroll: true });
  }
  const size = (t) => { tall = t; if (!t) open = ''; draw(false); };
  const toks = [...document.querySelectorAll('.tok')];
  let dragged = false;
  function act(e) {
    if (dragged) { dragged = false; e.preventDefault(); return; }
    const t = e.target.closest?.('button, .tok');
    if (!t) return;
    if (t.classList.contains('tok')) { if (!getSelection().toString()) show(t); }
    else if ('close' in t.dataset) close();
    else if (t.dataset.step) { const n = toks[toks.indexOf(tok) + +t.dataset.step]; if (n) show(n); }
    else if ('grab' in t.dataset) size(!tall);
    else if (t.dataset.entry) { open = open === t.dataset.entry ? '' : t.dataset.entry; if (mode !== 'today') tall = true; draw(false); }
    else if (t.dataset.size) setSize(t.dataset.size);
    else if (t.dataset.mode) { mode = t.dataset.mode; tall = false; open = ''; bar(); if (tok) draw(false); }
    else if (t.dataset.try) tryWord(t.dataset.try);
  }
  document.addEventListener('click', act);
  const setSize = (z) => { root.dataset.size = z; bar(); if (tok) draw(false); };
  const tryWord = (w) => { const t = toks.find((x) => x.textContent === w); if (!t) return; scrollTo(0, scrollY + t.getBoundingClientRect().top - innerHeight * .45); show(t); };
  addEventListener('message', (e) => { if (e.data?.tryWord) tryWord(e.data.tryWord); if (SIZES[e.data?.size]) { root.dataset.size = e.data.size; if (tok) draw(false); } });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') close();
    if ((e.key === 'Enter' || e.key === ' ') && e.target.classList?.contains('tok')) { e.preventDefault(); show(e.target); }
  });
  // A tap on the text closes. By pointer, because an iPhone sends no click for plain text.
  let down = null;
  document.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY, s: scrollY, t: performance.now() }; dragged = false; });
  document.addEventListener('pointerup', (e) => {
    const d = down; down = null;
    if (!d || !card || Math.hypot(e.clientX - d.x, e.clientY - d.y) > 10 || Math.abs(scrollY - d.s) > 2 || performance.now() - d.t > 500) return;
    if (e.target.closest?.('.tok, .wc, .b-side, .wc-bar, .wc-chips')) return;
    close();
  });
  // ── dragging the sheet: up for more, down for less, down again to close. The buttons do the same.
  let g = null;
  document.addEventListener('pointerdown', (e) => {
    if (!card?.classList.contains('wc-sheet') || !card.contains(e.target) || e.button) return;
    if (!e.target.closest('.wc-top, .wc-open, .wc-b.fits') && !(e.target.closest('.wc-f') && !tall)) return;
    if (tall && !e.target.closest('.wc-top')) return;
    g = { y: e.clientY, id: e.pointerId, t: performance.now(), on: false };
  });
  document.addEventListener('pointermove', (e) => {
    if (!g || e.pointerId !== g.id) return;
    const dy = e.clientY - g.y;
    if (!g.on && Math.abs(dy) < 7) return;
    g.on = true; dragged = true;
    card.style.transform = dy > 0 ? `translateY(${dy}px)` : `translateY(${Math.max(-18, dy / 5)}px)`;
  });
  const drop = (e) => {
    if (!g || e.pointerId !== g.id) return;
    const dy = e.clientY - g.y, v = dy / (performance.now() - g.t), on = g.on; g = null;
    if (!on) return;
    setTimeout(() => { dragged = false; }, 60);
    card.style.transform = '';
    if (e.type === 'pointercancel') return;
    if (dy > 40 || (dy > 14 && v > .4)) { if (tall && mode !== 'b') size(false); else close(); }
    else if (!tall && (dy < -24 || (dy < -10 && v < -.3))) size(true);
  };
  document.addEventListener('pointerup', drop); document.addEventListener('pointercancel', drop);
  addEventListener('resize', () => { if (card?.classList.contains('wc-pop')) putBeside(); });

  function bar() { $('.wc-bar').innerHTML = Object.entries(NAMES).map(([k, n]) => `<button type="button" data-mode="${k}" aria-pressed="${k === mode}">${n}</button>`).join('') + sizes(); }
  bar();
  if (framed) { $('.wc-bar').remove(); const s = document.createElement('div'); s.className = 'wc-bar'; s.innerHTML = `<button aria-pressed="true" type="button">${NAMES[mode]}</button>`; app.append(s); $('#intro').remove(); $('.b-text').style.paddingTop = '66px'; }
}
}
