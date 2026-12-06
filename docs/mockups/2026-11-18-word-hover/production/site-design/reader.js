// Word links on the live Book I reader page, one design option per hash (mock-up, 2026-12-05).
// ctl-none | ctl-head | ctl-aa   where the switch is (none: always on)
// lab-menu                       the label in the translation menu, not the book head
// eng-lit | eng-all              which English lights
// tap-over | tap-left | tap-two  phone: what a tap on a Greek word does
// round 2 (switch in Aa, off by default, label in the menu only):
// nm-links | nm-w2w | nm-wbw | nm-linked   the name, in the Aa row
// an-none | an-dot | an-aa | an-title     telling returning readers
// edge-none | edge-mark                   an arrow at the column's edge when the lit words are off screen
// lv-none | lv-prop-{g,e,click} | lv-link-{g,e,click}   level columns with word links off (their own page): as now,
//                                          in plain proportion within each chapter, or by the links; Greek, English, or the clicked language leads
// sync-g | sync-e                         the columns kept level: one leads, the other slides so partners face each other
// dk-hover | dk-two                       desktop: pointing lights; a click opens the dictionary (and holds the light),
//                                          or the first click holds the light and a second opens the dictionary (as the phone)
{
const V = location.hash.slice(1) || 'ctl-none';
const SHOT = V.startsWith('shot');      // the explainer's screenshots: on, no rings, no label in the heading
if (SHOT) document.documentElement.classList.add('wl-shot');
const R2 = /^(nm|an|edge|dk|sync|lv)-/.test(V) || SHOT;
const ctl = V.startsWith('ctl-') ? V.slice(4) : R2 ? 'aa' : 'none';
const eng = V === 'eng-lit' ? 'lit' : 'all';
const tap = V.startsWith('tap-') ? V.slice(4) : null;
const rb = document.querySelector('.reader-body');
const rd = document.querySelector('.b-rd');
let on = true, pinned = null, D = null, LEX = [];
const NAMES = { links: 'Word links', w2w: 'Word to word', wbw: 'Word by word', linked: 'Linked words', ge: 'Greek–English links', gew: 'Greek–English word links' };
const NAME = NAMES[V.startsWith('nm-') ? V.slice(3) : 'links'];
if (R2) on = V.startsWith('edge-') || V.startsWith('dk-') || V.startsWith('sync-') || SHOT;
const edge = V === 'edge-mark' || V === 'shot-edge' || V.startsWith('dk-') || V.startsWith('sync-');
const clickOnly = false;                 // 'a click does both' was struck by John, 2026-12-05 20:04
const two = tap === 'two' || V === 'dk-two' || V.startsWith('sync-');
// Level columns: which language leads. sync-click and the desktop-click options: the language last clicked leads (John 20:40).
const LV = V.startsWith('lv-') && V !== 'lv-none', PROP = V.startsWith('lv-prop');
let SYNC = V === 'sync-g' || V === 'sync-click' || V.startsWith('dk-') || (LV && !V.endsWith('-e')) ? 'g' : V === 'sync-e' || (LV && V.endsWith('-e')) ? 'e' : null;
const LEAD_CLICK = V === 'sync-click' || V.startsWith('dk-') || (LV && V.endsWith('-click'));

// --- chrome for the option ------------------------------------------------------------------
const head = document.querySelector('.b-bk-s');
if (!R2 && V !== 'lab-menu' && head) head.insertAdjacentHTML('beforeend', ` · <small class="wl-lab${V === 'lab-head' ? ' wl-spot' : ''}">Words linked (experimental)</small>`);
const picker = document.querySelector('[data-reader-picker]');
if (ctl === 'head') {
  picker.insertAdjacentHTML('afterend', '<span class="b-seg hide-s wl-seg" role="group" aria-label="Word links"><button type="button" aria-pressed="true" data-wl>Links</button></span>');
  picker.nextElementSibling.classList.add('wl-spot');
  const b = document.querySelector('[data-wl]');
  b.addEventListener('click', () => { on = !on; b.setAttribute('aria-pressed', on); if (!on) { pinned = null; clear(); } });
}
if (ctl === 'aa') {
  const open = V === 'ctl-aa' || V.startsWith('nm-') || V === 'shot-aa', spot = open ? ' wl-spot' : '';
  const aaBtn = document.querySelector('[data-aa]'); aaBtn.setAttribute('aria-expanded', open);
  rd.insertAdjacentHTML('beforeend', `<div class="b-menu b-aa" role="group" aria-label="Text and view settings" style="top:68px;right:74px"${open ? '' : ' hidden'}>
<div class="b-seg wide" role="group" aria-label="Reading view"><button type="button" aria-pressed="false">Greek</button><button type="button" aria-pressed="true">Both</button><button type="button" aria-pressed="false">English</button></div>
<div class="${spot}"><p class="b-mk">${NAME}${R2 ? ' <span class="wl-x">experimental</span>' : ''}</p><div class="b-seg wide b-gf" role="group" aria-label="${NAME}"><button type="button" aria-pressed="${on}" data-wl="1">On</button><button type="button" aria-pressed="${!on}" data-wl="0">Off</button></div></div>
<p class="b-mk">Greek font</p><div class="b-seg wide b-gf" role="group" aria-label="Greek font"><button type="button" aria-pressed="false" style="font-family:Literata">Literata <span lang="grc">αβγ</span></button><button type="button" aria-pressed="true" style="font-family:'Gentium Book Plus'">Gentium <span lang="grc">αβγ</span></button><button type="button" aria-pressed="false" style="font-family:Cardo">Cardo <span lang="grc">αβγ</span></button></div>
<p class="b-mk">English font</p><div class="b-seg wide b-gf" role="group" aria-label="English font"><button type="button" aria-pressed="true" style="font-family:'Gentium Book Plus'">Gentium <span lang="en">Abc</span></button><button type="button" aria-pressed="false" style="font-family:Literata">Literata <span lang="en">Abc</span></button><button type="button" aria-pressed="false" style="font-family:'EB Garamond'">EB Garamond <span lang="en">Abc</span></button></div>
<label class="b-sl"><span>Text size</span><output>100%</output><input type="range" min="0.75" max="1.4" step="0.05" value="1"></label>
</div>`);
  const menu = rd.lastElementChild;
  menu.querySelectorAll('[data-wl]').forEach(b => b.addEventListener('click', () => {
    on = b.dataset.wl === '1'; menu.querySelectorAll('[data-wl]').forEach(x => x.setAttribute('aria-pressed', x === b));
    if (!on) { pinned = null; clear(); }
  }));
  aaBtn.addEventListener('click', () => {
    menu.hidden = !menu.hidden; aaBtn.setAttribute('aria-expanded', !menu.hidden);
    aaBtn.classList.remove('wl-dot'); document.querySelector('.wl-call')?.remove();
  });
}
// telling returning readers: a dot on Aa, or a one-time note at Aa or under the book title
if (V === 'an-dot') document.querySelector('[data-aa]').classList.add('wl-dot');
if (V === 'an-aa' || V === 'an-title') {
  const call = `<div class="wl-call${V === 'an-aa' ? ' wl-call-aa' : ''}" role="status"><p><b>New:</b> word links, experimental. ${V === 'an-aa' ? 'Turn them on here.' : 'Turn them on in Aa.'} <a href="about.html" target="_top">About</a></p><button type="button" class="wl-call-x" aria-label="Close"><svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 3.5l9 9M12.5 3.5l-9 9" stroke="currentColor" stroke-width="1.5" fill="none"></path></svg></button></div>`;
  if (V === 'an-aa') {
    document.body.insertAdjacentHTML('beforeend', call);
    const r = document.querySelector('[data-aa]').getBoundingClientRect(), el = document.body.lastElementChild;
    el.style.top = (r.bottom + 10) + 'px'; el.style.right = Math.max(12, innerWidth - r.right - 24) + 'px';
    el.style.setProperty('--caret', (24 + r.width / 2 - 7) + 'px');   // caret under the middle of Aa
  } else document.querySelector('.b-bookh').insertAdjacentHTML('beforeend', call);
  const el = document.querySelector('.wl-call'); el.classList.add('wl-spot');
  el.querySelector('.wl-call-x').addEventListener('click', () => el.remove());
}
if (V === 'lab-menu') {
  picker.setAttribute('aria-expanded', 'true');
  const row = (n, s, p, x = '') => `<li><button type="button" aria-pressed="${p}"><span>${n}</span><small>${s}</small>${x}</button></li>`;
  rd.insertAdjacentHTML('beforeend', `<div class="b-menu b-pk" role="group" aria-label="Translation" style="top:68px;right:174px"><p class="b-mk">Translation</p>
<ul class="b-pick">${row('H. Rackham', 'Loeb, 1926', false)}${row('W. D. Ross', 'Oxford, 1925', false)}${row('Martin Ostwald', 'Bobbs-Merrill, 1962', true, '<small class="wl-n wl-spot">Words linked (experimental)</small>')}${row('F. H. Peters', 'Kegan Paul, rev. ed. 1893', false)}</ul>
<p class="b-mk">Beside it</p><p class="b-cmps"><button type="button" aria-pressed="false">Rackham</button><button type="button" aria-pressed="false">Ross</button><button type="button" aria-pressed="false">Peters</button><button type="button" aria-pressed="true">None</button></p></div>`);
  const menu = rd.lastElementChild;
  picker.addEventListener('click', () => { menu.hidden = !menu.hidden; picker.setAttribute('aria-expanded', !menu.hidden); });
}

// --- words: Greek tokens and English words onto the alignment numbering -----------------------
const toks = [...rb.querySelectorAll('.tok')];
const tokAt = {}, wordAt = {}, unitOfTok = {}, unitsOfWord = {};
const marked = new Set();
function mark(el, cls) { if (!el) return; el.classList.add(...cls); marked.add(el); }
let edgeTargets = [], edgeEl = null, litSrc = null;
function clear() { for (const el of marked) el.classList.remove('mk-lit', 'mk-loose', 'mk-sup', 'mk-src', 'mk-ctx'); marked.clear(); rb.classList.remove('mk-on'); edgeTargets = []; edgeUpdate(); }
function edgeUpdate() {                  // the arrow at a column's edge, when every lit partner is off screen
  edgeEl?.remove(); edgeEl = null;
  if (!edge || !edgeTargets.length) return;
  const top = document.querySelector('.b-rh').getBoundingClientRect().bottom, vh = innerHeight;
  const rs = edgeTargets.map(e => e.getBoundingClientRect());
  if (rs.some(r => r.bottom > top && r.top < vh)) return;
  const below = rs[0].top >= vh, col = edgeTargets[0].closest('.english-col, .greek-col').getBoundingClientRect();
  edgeEl = document.createElement('button'); edgeEl.type = 'button'; edgeEl.className = 'wl-edge wl-spot';
  edgeEl.textContent = (below ? '↓ ' : '↑ ') + edgeTargets.slice(0, 3).map(e => e.textContent).join(' ');
  edgeEl.style.left = (col.left + 24) + 'px';
  if (below) edgeEl.style.bottom = '16px'; else edgeEl.style.top = (top + 12) + 'px';
  edgeEl.addEventListener('pointerenter', () => clearTimeout(hoverTimer));
  edgeEl.addEventListener('click', ev => {      // go there; the light stays until the mouse moves
    clearTimeout(hoverTimer); still = { x: ev.clientX, y: ev.clientY };
    edgeTargets[0].scrollIntoView({ block: 'center', behavior: 'smooth' });
  });
  document.body.append(edgeEl);
}
addEventListener('scroll', edgeUpdate, { passive: true }); addEventListener('resize', edgeUpdate);
function show(u, srcEl) {
  clear(); if (!u || !on) return;
  const c = u.c, gs = new Set(u.t.map(t => D.gsent[c][t])), es = new Set();
  for (const t of u.t) mark(tokAt[c + ':' + t], ['mk-lit']);
  for (const k of (eng === 'lit' ? ['lit'] : ['lit', 'loose', 'sup'])) for (const w of u[k]) { mark(wordAt[c + ':' + w], ['mk-' + k]); es.add(D.esent[c][w]); }
  D.gsent[c].forEach((s, t) => { if (gs.has(s)) mark(tokAt[c + ':' + t], ['mk-ctx']); });
  if (!es.size && srcEl && srcEl.dataset.w) es.add(D.esent[c][+srcEl.dataset.w]);
  D.esent[c].forEach((s, w) => { if (es.has(s)) mark(wordAt[c + ':' + w], ['mk-ctx']); });
  rb.classList.add('mk-on');
  if (srcEl) mark(srcEl, ['mk-src', 'mk-ctx']);
  litSrc = srcEl || null;
  const greekSrc = !srcEl || srcEl.classList.contains('tok');
  edgeTargets = greekSrc ? ['lit', 'loose', 'sup'].flatMap(k => u[k].map(w => wordAt[c + ':' + w])).filter(Boolean)
                         : u.t.map(t => tokAt[c + ':' + t]).filter(Boolean);
  edgeTargets.sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top);
  edgeUpdate();
}
function unitFor(el) {
  if (!el || !el.dataset.c) return null;
  if (el.classList.contains('tok')) return unitOfTok[el.dataset.c + ':' + el.dataset.t];
  const us = unitsOfWord[el.dataset.c + ':' + el.dataset.w] || [];
  return us.find(u => u.lit.includes(+el.dataset.w)) || us[0] || null;
}

// --- the dictionary panel, as the live one (aside.b-side) ------------------------------------
const esc = s => String(s).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[ch]);
const ROMAN = ['', 'I'];
function loc(el) {
  const line = el.closest('.greek-line'), ch = el.closest('.seg-row')?.dataset.chapter;
  const m = line && line.id.match(/^L(\d+[ab])-(\d+)/);
  return `Book ${ROMAN[1]}, chapter ${ch}${m ? ' · ' + m[1] + m[2] : ''}`;
}
let panel = null, panelTok = null;
// The dictionary narrows the text; the live site keeps the clicked word where it was on the screen, and so does this.
function keepPlace(el, fn, glide = false) {
  if (!el) return fn();
  // glide (a lead switch): each column starts where it was and eases to its new place, as the reader's glideShifts
  const before = new Map(glide ? [...rb.querySelectorAll('.wl-f')].map(f => [f, f.getBoundingClientRect().top]) : []);
  const top = el.getBoundingClientRect().top; fn(); if (SYNC) syncSetup();
  const off = () => el.getBoundingClientRect().top - top;
  if (!SYNC) return scrollBy({ top: off(), behavior: 'instant' });
  // A word in the sliding column moves at its own rate as the page scrolls; step to it by the secant.
  if (SD) { jsDrive = true; for (const s of level) delete s.inner.dataset.lcf; syncUpdate(); }
  let d = off(), rate = 1;
  for (let i = 0; i < 10 && Math.abs(d) > 0.5; i++) {
    const step = d / rate; scrollBy({ top: step, behavior: 'instant' }); syncUpdate();
    const d2 = off(); if (Math.abs(step) > 0.5 && d !== d2) rate = (d - d2) / step; d = d2;
  }
  const moved = matchMedia('(prefers-reduced-motion: reduce)').matches ? [] : [...before].map(([f, t0]) => [f, t0 - f.getBoundingClientRect().top])
    .filter(([f, sh]) => { const r = f.parentElement.getBoundingClientRect(); return Math.abs(sh) > 1 && r.bottom > 0 && r.top < innerHeight; });
  if (SD) { jsDrive = false; buildAnim(); }   // the same slide as a function of scroll, so no jump at the hand-back
  for (const [f, sh] of moved) { f.style.transition = 'none'; f.style.translate = `0 ${sh}px`; }
  if (moved.length) void document.body.offsetHeight;
  for (const [f] of moved) {
    f.style.transition = 'translate 0.32s cubic-bezier(0.2, 0.7, 0.2, 1)'; f.style.translate = '0 0';
    f.addEventListener('transitionend', () => { f.style.transition = ''; f.style.translate = ''; }, { once: true });
  }
}
function closePanel() { keepPlace(panelTok, () => { panel?.remove(); panel = null; panelTok = null; rb.classList.remove('word-open'); }); }
function openPanel(el) { keepPlace(el, () => openPanel0(el)); }
function openPanel0(el) {
  closePanel(); panelTok = el;
  const i = toks.indexOf(el), x = LEX[i], word = el.textContent;
  rd.insertAdjacentHTML('beforeend', `<aside class="b-side${tap === 'left' ? ' wl-left' : ''}" role="dialog" tabindex="-1" aria-label="Word: ${esc(word)}">
<div class="b-side-h"><p class="b-w" lang="grc">${esc(word)}</p> <p class="b-loc">${esc(loc(el))}</p> <button type="button" class="b-x" aria-label="Close"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 3.5l9 9M12.5 3.5l-9 9" stroke="currentColor" stroke-width="1.5" fill="none"></path></svg></button></div>
<div class="b-side-b">${x ? `<section class="b-card"><p class="b-lem" lang="grc">${esc(x[0])}</p> <p class="b-gls">${esc(x[1])}</p> <ul class="b-prs"><li>${esc(x[2])}</li></ul> <p class="b-card-f"><button type="button" aria-expanded="false">Show the LSJ entry</button></p></section>` : ''}
<p class="b-keys"><button type="button" data-step="-1">← Previous word</button><button type="button" data-step="1">Next word →</button></p></div></aside>`);
  panel = rd.lastElementChild; rb.classList.add('word-open');
  panel.querySelector('.b-x').addEventListener('click', () => { closePanel(); pinned = null; clear(); });
  panel.querySelectorAll('[data-step]').forEach(b => b.addEventListener('click', () => {
    const n = toks[i + +b.dataset.step]; if (n) { pinned = n; show(unitFor(n), n); openPanel(n); }
  }));
}

// --- events --------------------------------------------------------------------------------
const target = ev => ev.target.closest && ev.target.closest('.tok, .w');
// While the arrow shows, the light holds until the cursor rests on another word, so the trip to the arrow
// across other words does not move it (and leaving the text for the arrow does not clear it).
const HOLD = 450;
// `pinned` is held only while the dictionary is open (desktop) or by a tap (phone); after the arrow's jump the
// light stays until the mouse moves (`still`). Nothing else holds it.
let hoverTimer = null, still = null;
document.addEventListener('pointermove', ev => { if (still && Math.hypot(ev.clientX - still.x, ev.clientY - still.y) > 6) still = null; });
rb.addEventListener('pointerover', ev => {
  if (tap || clickOnly || pinned || still || ev.pointerType === 'touch') return;
  clearTimeout(hoverTimer);
  const el = target(ev); const u = unitFor(el); if (!u) return;
  if (edgeEl) hoverTimer = setTimeout(() => show(u, el), HOLD); else show(u, el);
});
rb.addEventListener('pointerleave', ev => {
  clearTimeout(hoverTimer);
  if (pinned || tap || clickOnly || still || (edgeEl && ev.relatedTarget === edgeEl)) return;
  if (edgeEl) hoverTimer = setTimeout(() => { if (!pinned) clear(); }, HOLD); else clear();
});
rb.addEventListener('click', ev => {
  const el = target(ev);
  if (LEAD_CLICK && el) {                             // the clicked language leads; the clicked word stays where it is
    const lead = el.classList.contains('tok') ? 'g' : 'e';
    if (lead !== SYNC) keepPlace(el, () => { SYNC = lead; }, true);
  }
  if (!tap && !two) {                                  // desktop, model A
    if (!el) { if (clickOnly && !panel) { pinned = null; clear(); } return; }
    if (el.classList.contains('tok')) { pinned = el; show(unitFor(el), el); openPanel(el); return; }   // the dictionary, as now; its word stays lit while it is open
    if (!clickOnly) return;                            // pointing already lights an English word's Greek
    if (pinned === el) { pinned = null; clear(); } else { pinned = el; show(unitFor(el), el); }
    return;
  }
  if (!el) { if (!panel) { pinned = null; clear(); } return; }
  const greek = el.classList.contains('tok');
  if (two && greek) {                                 // first tap or click holds the light; the same word again opens the panel
    if (pinned === el && !panel) { openPanel(el); return; }
    pinned = el; show(unitFor(el), el); if (panel) openPanel(el); return;
  }
  if (greek) { pinned = el; show(unitFor(el), el); openPanel(el); return; }
  if (pinned === el) { pinned = null; clear(); return; }
  pinned = el; show(unitFor(el), el);
});
document.addEventListener('keydown', ev => { if (ev.key === 'Escape') { closePanel(); pinned = null; clear(); } });

// --- level columns ------------------------------------------------------------------------
// One column (the lead) scrolls as the page does. The other is clipped to the lead's height and slid so that, at the
// reading line, the words facing each other are partners. Anchors: each unit's first Greek token against its first
// Literal English word, kept where both run forward (longest increasing run), with the chapter's ends pinned.
const READ = 0.36;
let level = [];
// Where the browser supports scroll-driven animations, the slide is a CSS animation on the scroll timeline, so the
// browser moves the follower in step with the scroll itself; driving it from scroll events lags a frame on phones
// and stutters (John, 22:41, "Stuttery"). Elsewhere, and while keepPlace steps the scroll, the script drives it.
// The slide itself is the reader's: lc.js is shared/lib/level-columns.ts (branch claude/level-columns) — a smooth
// curve, so the follower's speed changes gently at any scrolling speed (John, 22:59, "buttery smooth").
const SD = !new URLSearchParams(location.search).has('js') && CSS.supports && CSS.supports('animation-timeline: scroll()');
const vhNow = () => document.documentElement.clientHeight || innerHeight;   // the small viewport: steady as a phone's bars slide
let VH = vhNow(), VW = innerWidth, sdSheet = null, jsDrive = false;
function lis(pts) {                      // longest run increasing in both coordinates (pts sorted by the first)
  const tails = [], prev = new Array(pts.length), idx = [];
  pts.forEach((p, i) => {
    let lo = 0, hi = tails.length;
    while (lo < hi) { const m = (lo + hi) >> 1; if (pts[tails[m]][1] < p[1]) lo = m + 1; else hi = m; }
    prev[i] = lo ? tails[lo - 1] : -1; tails[lo] = i;
  });
  for (let i = tails[tails.length - 1]; i >= 0 && i !== undefined; i = prev[i]) idx.unshift(i);
  return idx.map(i => pts[i]);
}
function syncSetup() {
  if (!SYNC || !D) return;
  level = [];
  rb.classList.add('wl-sync');
  for (const row of rb.querySelectorAll('.seg-row[data-chapter]')) {
    const c = row.dataset.chapter, gc = row.querySelector('.greek-col'), ec = row.querySelector('.english-col');
    if (!D.align[c] || !gc || !ec) continue;
    const [lead, fol] = SYNC === 'g' ? [gc, ec] : [ec, gc];
    for (const col of [gc, ec]) if (!col.querySelector(':scope > .wl-f')) { const w = document.createElement('div'); w.className = 'wl-f'; w.append(...col.childNodes); col.append(w); }
    for (const col of [gc, ec]) { const st = col.firstElementChild.style; st.transform = ''; delete col.firstElementChild.dataset.lcf; col.style.height = ''; }
    lead.classList.remove('wl-fol'); fol.classList.add('wl-fol'); delete lead.dataset.lc;
    const inner = fol.firstElementChild;
    const L = lead.getBoundingClientRect(), F = inner.getBoundingClientRect();
    const pts = [];
    const Q = new URLSearchParams(location.search), every = +(Q.get('every') || 1), noise = +(Q.get('noise') || 0), sent = Q.has('sent');
    let ui = 0;
    for (const u of (sent || PROP ? [] : (ANCH || D.align)[c])) {   // PROP: no anchors inside the chapter, plain proportion     // ?every=n keeps one unit in n; ?noise=p moves a share p of anchors to a random English word
      if (!u.lit.length || !u.t.length) continue;
      if (ui++ % every) continue;
      if (noise && Math.random() < noise) { const ws = Object.keys(wordAt).filter(k => k.startsWith(c + ':')); u.__fake = u.__fake ?? +ws[Math.floor(Math.random() * ws.length)].split(':')[1]; }
      const g = tokAt[c + ':' + u.t[0]], e = wordAt[c + ':' + (noise && u.__fake !== undefined ? u.__fake : u.lit[0])]; if (!g || !e) continue;
      const gr = g.getBoundingClientRect(), er = e.getBoundingClientRect();
      const [l, f] = SYNC === 'g' ? [gr, er] : [er, gr];
      pts.push([l.top + l.height / 2 - L.top, f.top + f.height / 2 - F.top]);
    }
    if (sent) {                                      // ?sent: sentence starts only, as a sentence alignment would give
      const firstT = {}, firstW = {};
      D.gsent[c].forEach((x, t) => { if (!(x in firstT)) firstT[x] = t; }); D.esent[c].forEach((x, w) => { if (!(x in firstW)) firstW[x] = w; });
      for (const x of Object.keys(firstT)) if (x in firstW) {
        const g = tokAt[c + ':' + firstT[x]], e = wordAt[c + ':' + firstW[x]]; if (!g || !e) continue;
        const gr = g.getBoundingClientRect(), er = e.getBoundingClientRect(), [l, f] = SYNC === 'g' ? [gr, er] : [er, gr];
        pts.push([l.top + l.height / 2 - L.top, f.top + f.height / 2 - F.top]);
      }
    }
    pts.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const H = L.height, FH = F.height;
    const run = lis(pts.filter(p => p[0] > 0 && p[0] < H && p[1] > 0 && p[1] < FH));
    const anchors = [[0, 0]];
    for (const p of run) if (p[0] > anchors[anchors.length - 1][0] && p[1] > anchors[anchors.length - 1][1]) anchors.push(p);
    anchors.push([H, FH]);
    fol.style.height = H + 'px';
    level.push({ lead, inner, anchors, H, FH });
  }
  // Clipping the followers changes the page's length: measure the tops and the scroll range afterwards.
  VH = vhNow(); VW = innerWidth;
  const view = { viewport: VH, maxScroll: Math.max(0, document.documentElement.scrollHeight - VH) };
  for (const s of level) {
    s.T = s.lead.getBoundingClientRect().top + scrollY;
    s.curve = LC.levelCurve({ top: s.T, height: s.H, followerHeight: s.FH, anchors: s.anchors }, view);
  }
  if (SD) buildAnim(); else syncUpdate();
}
function tAt(s, S) { return LC.curveAt(s.curve, S); }   // the follower's slide at scroll position S
function buildAnim() {
  const css = [];
  level.forEach((s, k) => {
    const { lo, hi, frames } = LC.levelKeyframes(s.curve);
    const kf = frames.map(f => `${f.offset.toFixed(6)}%{transform:translateY(${f.translate}px)}`);
    css.push(`@keyframes lc${k}{${kf.join('')}}`);
    // the script's place stays underneath for the frame before the animation starts (as the reader's animateLevel)
    const st = s.inner.style; st.transform = `translateY(${LC.curveAt(s.curve, scrollY).toFixed(2)}px)`;
    // In the sheet, !important and specific enough to outrank the live site's reduced-motion rule (.dir-b * {animation:
    // none !important}): the slide moves only as the reader scrolls (as the reader's b.css exemption)
    css.push(`.dir-b .wl-sync [data-lcf="${k}"]{animation:lc${k} linear both!important;animation-timeline:scroll(root block)!important;animation-range:${lo}px ${hi}px!important}`);
    s.inner.dataset.lcf = k;
    // the edge fades, on the same timeline (as the reader's animateLevel)
    const fades = LC.fadeKeyframes(s.curve, s.H, s.FH);
    for (const [edge, pseudo] of [['top', '::before'], ['bottom', '::after']]) {
      css.push(`@keyframes lc${k}-${edge}{${fades[edge].map(f => `${f.offset.toFixed(6)}%{opacity:${f.opacity}}`).join('')}}`);
      css.push(`[data-lc="${k}"]${pseudo}{animation:lc${k}-${edge} linear both;animation-timeline:scroll(root block);animation-range:${lo}px ${hi}px}`);
    }
    s.inner.parentElement.dataset.lc = k;
  });
  if (!sdSheet) { sdSheet = document.createElement('style'); document.head.append(sdSheet); }
  sdSheet.textContent = css.join('\n');
}
function syncUpdate() {
  if (SD && !jsDrive) return;
  for (const s of level) {
    const t = tAt(s, scrollY), f = LC.fadeAt(t, s.H, s.FH), fol = s.inner.parentElement;
    s.inner.style.transform = `translateY(${t.toFixed(2)}px)`;
    delete fol.dataset.lc; fol.style.setProperty('--lc-fade-top', f.top); fol.style.setProperty('--lc-fade-bottom', f.bottom);
  }
}
if (SYNC) {
  addEventListener('scroll', syncUpdate, { passive: true });
  let t = null; addEventListener('resize', () => { if (innerWidth === VW && vhNow() === VH) return; clearTimeout(t); t = setTimeout(syncSetup, 120); });
}

// --- data, then the opening state: τέχνη pinned ("art", with "or applied science" Loose) --------
// ?anchors=<file>: level columns take their anchors from another model's links (the file's align), while the
// lights and the measuring scripts keep align.json (2026-12-05, the Haiku test)
const ANCHF = new URLSearchParams(location.search).get('anchors'); let ANCH = null;
Promise.all([fetch('align.json').then(r => r.json()), fetch('lex.json').then(r => r.json()),
  ANCHF ? fetch(ANCHF).then(r => r.json()) : null]).then(([d, lex, an]) => {
  D = d; LEX = lex; if (an) ANCH = an.align;
  let gi = 0;
  D.chapters.forEach((c, ci) => { for (let t = 0; t < D.ntoks[ci]; t++) { const el = toks[gi++]; el.dataset.c = c; el.dataset.t = t; tokAt[c + ':' + t] = el; } });
  const WORD = /[A-Za-z’'-]+/g, live = {};
  for (const row of rb.querySelectorAll('.seg-row[data-chapter]')) {
    const c = row.dataset.chapter, col = row.querySelector('.english-col'); if (!col || !D.wmap[c]) continue;
    const tw = document.createTreeWalker(col, NodeFilter.SHOW_TEXT, { acceptNode: n => n.parentElement.closest('.fn-marker, .bk-num') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
    const nodes = []; while (tw.nextNode()) nodes.push(tw.currentNode);
    for (const n of nodes) {
      const s = n.nodeValue; let last = 0, m; const frag = document.createDocumentFragment(); WORD.lastIndex = 0;
      while ((m = WORD.exec(s))) {
        if (m.index > last) frag.append(s.slice(last, m.index));
        const k = live[c] = (live[c] ?? -1) + 1, w = D.wmap[c][k];
        const sp = document.createElement('span'); sp.className = 'w'; sp.textContent = m[0];
        if (w >= 0) { sp.dataset.c = c; sp.dataset.w = w; wordAt[c + ':' + w] = sp; }
        frag.append(sp); last = m.index + m[0].length;
      }
      if (last < s.length) frag.append(s.slice(last));
      n.replaceWith(frag);
    }
  }
  for (const c of D.chapters) for (const u of D.align[c]) {
    u.c = c;
    for (const t of u.t) unitOfTok[c + ':' + t] = u;
    for (const k of ['lit', 'loose', 'sup']) for (const w of u[k]) (unitsOfWord[c + ':' + w] ||= []).push(u);
  }
  const ink = getComputedStyle(rb.querySelector('.overlay-prose') || rb).color;
  document.documentElement.style.setProperty('--mk-ink', ink);
  document.documentElement.style.setProperty('--mk-faded', `color-mix(in srgb, ${ink} 30%, transparent)`);
  if (SYNC) document.fonts.ready.then(syncSetup);
  window.__D = D; window.__ANCH = ANCH; window.__level = () => level.map(l => l.anchors.length);
  window.__unit = t => { const u = unitFor(t); return u ? u.lit.map(w => wordAt[u.c + ':' + w]).filter(Boolean) : null; };   // for the measuring script
  if (V.startsWith('edge-') || V.startsWith('dk-') || V.startsWith('sync-') || V.startsWith('lv-') || V === 'shot-edge') {   // NE I.6, 1096b: χωρίσαντες, whose English sits most of a screen below
    const el = tokAt['6:386']; if (el && !window.__LV_OTHER) scrollTo(0, el.getBoundingClientRect().top + scrollY - 170);
    show(unitFor(el), el); return;
  }
  if (V === 'shot' || V === 'shot-aa') return;
  const first = tokAt['1:1'];
  if (tap) pinned = first; show(unitFor(first), first);   // shown as if pointed at; only a tap holds it
  if (tap === 'over' || tap === 'left') openPanel(first);
});
}
