// Word links on the live Book I reader page, one design option per hash (mock-up, 2026-12-05).
// ctl-none | ctl-head | ctl-aa   where the switch is (none: always on)
// lab-menu                       the label in the translation menu, not the book head
// eng-lit | eng-all              which English lights
// tap-over | tap-left | tap-two  phone: what a tap on a Greek word does
{
const V = location.hash.slice(1) || 'ctl-none';
const ctl = V.startsWith('ctl-') ? V.slice(4) : 'none';
const eng = V === 'eng-lit' ? 'lit' : 'all';
const tap = V.startsWith('tap-') ? V.slice(4) : null;
const rb = document.querySelector('.reader-body');
const rd = document.querySelector('.b-rd');
let on = true, pinned = null, D = null, LEX = [];

// --- chrome for the option ------------------------------------------------------------------
const head = document.querySelector('.b-bk-s');
if (V !== 'lab-menu' && head) head.insertAdjacentHTML('beforeend', ` · <small class="wl-lab${V === 'lab-head' ? ' wl-spot' : ''}">Words linked (experimental)</small>`);
const picker = document.querySelector('[data-reader-picker]');
if (ctl === 'head') {
  picker.insertAdjacentHTML('afterend', '<span class="b-seg hide-s wl-seg" role="group" aria-label="Word links"><button type="button" aria-pressed="true" data-wl>Links</button></span>');
  picker.nextElementSibling.classList.add('wl-spot');
  const b = document.querySelector('[data-wl]');
  b.addEventListener('click', () => { on = !on; b.setAttribute('aria-pressed', on); if (!on) { pinned = null; clear(); } });
}
if (ctl === 'aa') {
  const aaBtn = document.querySelector('[data-aa]'); aaBtn.setAttribute('aria-expanded', 'true');
  rd.insertAdjacentHTML('beforeend', `<div class="b-menu b-aa" role="group" aria-label="Text and view settings" style="top:68px;right:74px">
<div class="b-seg wide" role="group" aria-label="Reading view"><button type="button" aria-pressed="false">Greek</button><button type="button" aria-pressed="true">Both</button><button type="button" aria-pressed="false">English</button></div>
<div class="wl-spot"><p class="b-mk">Word links</p><div class="b-seg wide b-gf" role="group" aria-label="Word links"><button type="button" aria-pressed="true" data-wl="1">On</button><button type="button" aria-pressed="false" data-wl="0">Off</button></div></div>
<p class="b-mk">Greek font</p><div class="b-seg wide b-gf" role="group" aria-label="Greek font"><button type="button" aria-pressed="false" style="font-family:Literata">Literata <span lang="grc">αβγ</span></button><button type="button" aria-pressed="true" style="font-family:'Gentium Book Plus'">Gentium <span lang="grc">αβγ</span></button><button type="button" aria-pressed="false" style="font-family:Cardo">Cardo <span lang="grc">αβγ</span></button></div>
<p class="b-mk">English font</p><div class="b-seg wide b-gf" role="group" aria-label="English font"><button type="button" aria-pressed="true" style="font-family:'Gentium Book Plus'">Gentium <span lang="en">Abc</span></button><button type="button" aria-pressed="false" style="font-family:Literata">Literata <span lang="en">Abc</span></button><button type="button" aria-pressed="false" style="font-family:'EB Garamond'">EB Garamond <span lang="en">Abc</span></button></div>
<label class="b-sl"><span>Text size</span><output>100%</output><input type="range" min="0.75" max="1.4" step="0.05" value="1"></label>
</div>`);
  const menu = rd.lastElementChild;
  menu.querySelectorAll('[data-wl]').forEach(b => b.addEventListener('click', () => {
    on = b.dataset.wl === '1'; menu.querySelectorAll('[data-wl]').forEach(x => x.setAttribute('aria-pressed', x === b));
    if (!on) { pinned = null; clear(); }
  }));
  aaBtn.addEventListener('click', () => { menu.hidden = !menu.hidden; aaBtn.setAttribute('aria-expanded', !menu.hidden); });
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
function clear() { for (const el of marked) el.classList.remove('mk-lit', 'mk-loose', 'mk-sup', 'mk-src', 'mk-ctx'); marked.clear(); rb.classList.remove('mk-on'); }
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
function closePanel() { panel?.remove(); panel = null; panelTok = null; rb.classList.remove('word-open'); }
function openPanel(el) {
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
rb.addEventListener('pointerover', ev => {
  if (tap || pinned || ev.pointerType === 'touch') return;
  const el = target(ev); const u = unitFor(el); if (u) show(u, el);
});
rb.addEventListener('pointerleave', () => { if (!pinned && !tap) clear(); });
rb.addEventListener('click', ev => {
  const el = target(ev);
  if (!el) { if (!panel) { pinned = null; clear(); } return; }
  const greek = el.classList.contains('tok');
  if (tap === 'two' && greek) {                       // first tap lights; the same word again opens the panel
    if (pinned === el && !panel) { openPanel(el); return; }
    pinned = el; show(unitFor(el), el); if (panel) openPanel(el); return;
  }
  if (greek) { pinned = el; show(unitFor(el), el); openPanel(el); return; }
  if (pinned === el) { pinned = null; clear(); return; }
  pinned = el; show(unitFor(el), el);
});
document.addEventListener('keydown', ev => { if (ev.key === 'Escape') { closePanel(); pinned = null; clear(); } });

// --- data, then the opening state: τέχνη pinned ("art", with "or applied science" Loose) --------
Promise.all([fetch('align.json').then(r => r.json()), fetch('lex.json').then(r => r.json())]).then(([d, lex]) => {
  D = d; LEX = lex;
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
  const first = tokAt['1:1'];
  pinned = first; show(unitFor(first), first);
  if (tap === 'over' || tap === 'left') openPanel(first);
});
}
