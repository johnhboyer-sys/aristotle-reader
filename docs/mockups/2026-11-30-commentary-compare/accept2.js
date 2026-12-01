// Acceptance test for a 10 on every criterion: <round>/D/index.html (one commentary) and <round>/B/index.html (compare).
// Usage (from the hill folder): node accept2.js r7 [filter]
//   prints PASS/FAIL per check with the rubric item it tests (RUBRIC-10.md) and what it examined; exits 1 on any FAIL.
//   [filter] is an optional regular expression on check ids, e.g. "B-F" or "D-R1|D-R2".
// A check that examined nothing is a FAIL. Every check was first run against r6 (see RUBRIC-10.md, Baseline).
// accept.js must still pass as well; check X-1 runs it.
//
// Hooks the pages must carry (data-test attributes), on top of those accept.js requires:
//  D: strip (the Aristotle strip), note (the note article), note-head (the block holding the note's citation line and lemma),
//     note-heading (the h1), note-orig / note-en (each paragraph of the commentator's Greek or Latin / English),
//     quoted-span (inside quoted-line: the words of the quoted line that the note quotes),
//     lemma-match (strip words highlighted as matching the lemma), lemma-variant (lemma words that differ from the text shown),
//     also ("Also on" section), also-row (one per commentator or reported reader, data-by="<id>"), also-note (each note entry, a link),
//     lens (the lens panel or sheet), lens-top (the lens's fixed top), lens-row (one per commentator, data-by="<id>"),
//     lens-open (each word button under the note, data-word="<Greek word>"), lens-words (the block holding those buttons),
//     ar-menu (the control opening the "Aristotle above" choices, if they are behind one), ar-choice (each choice),
//     contents (the contents list), contents-button (phone), text-button (phone text settings), sheet (the phone sheet),
//     skip-link, notice, next-note (link to the next note of the same commentator), more-lines ("2 lines before and after").
//  B: passage (Aristotle's passage panel), passage-line (each line, data-line="402a2", data-hl="true" when highlighted),
//     chart, chart-name (commentator name in a chart row), chart-foot (the list under the chart), chart-key,
//     bar (each chart bar, data-note-id="<unit id>"), ruler (the row of line buttons), line-pick (phone line button, data-line="402a2"),
//     who-list (who comments on the picked line), reading (the reading area), read-col (desktop column, data-by="<id>"),
//     col-head, col-end (the end mark of a column), note-meta, lemma, note-orig / note-en, copy-ref, cm-choice (data-value="orig|both|en"),
//     len (the Long notes control), settings (at every width: the control that opens Settings / Commentators),
//     next-passage (phone, reachable from anywhere), to-chart (phone, back to the chart after a jump),
//     not-shown (notice naming open commentators not shown side by side), lemma-variant, unchecked (optional mark for an unchecked citation).
//     The current note carries data-current="true".
//  Both: the shared code sits between the comments /* core */ and /* /core */, byte-identical in both pages.
// Data contract: a reported reading's source is a field, reports[].via (e.g. "Plutarch" on phil-1's report of Alexander).
//
// Baseline only: when the round is r6, each hook also matches r6's own selector (LEG below), so the r6 run shows each
// defect itself rather than a missing hook. Later rounds must carry the hooks.
const { chromium, devices } = require('playwright');
const path = require('path');
const fs = require('fs');
const { execFileSync } = require('child_process');

const round = process.argv[2] || 'r7';
const filter = process.argv[3] ? new RegExp(process.argv[3]) : null;
const HILL = __dirname;
const LEGACY = round === 'r6';
const data = JSON.parse(fs.readFileSync(path.join(HILL, 'data/commentary.json'), 'utf8'));

const DEV = {
  'iPhone 13': devices['iPhone 13'],
  'iPhone SE': devices['iPhone SE'],
  'Pixel 7': devices['Pixel 7'],
  '1440': { viewport: { width: 1440, height: 900 } },
  '1024': { viewport: { width: 1024, height: 768 } },
};
const PHONES = ['iPhone 13', 'iPhone SE', 'Pixel 7'];

/* ---------- Bekker numbers and units, from the data ---------- */
const num = loc => { const m = /^(\d+)([ab])(\d+)$/.exec(loc); return m ? +m[1] * 2000 + (m[2] === 'b' ? 1000 : 0) + +m[3] : 0; };
const UNITS = [];
data.notes.forEach(n => {
  if (n.parts) n.parts.forEach((pt, k) => UNITS.push({ id: `${n.id}-p${k + 1}`, by: n.by, status: n.status, text: k === 0 ? !!n.orig : !!pt.orig, lemma: n.lemma }));
  else UNITS.push({ id: n.id, by: n.by, status: n.status, text: n.status !== 'lemma-only' && !!(n.orig || n.en), lemma: n.lemma });
});
const STATUS = Object.fromEntries(UNITS.map(u => [u.id, u.status]));
const TEXTUNITS = UNITS.filter(u => u.text);
const NAME = Object.fromEntries(data.commentators.map(c => [c.id, c.name]));

/* ---------- hooks ---------- */
const LEG = {
  D: {
    strip: '#peek', note: '#note', 'note-head': '#note .nh', 'note-heading': '#note h1', 'note-orig': '#note .g', 'note-en': '#note .e',
    'lemma-match': '#peek .hl', also: '.also', 'also-row': '.also li', 'also-note': '.also li a',
    lens: '#lens', 'lens-top': '#lens .lens-top', 'lens-row': '#lens .le', 'lens-open': '#note .wb', 'lens-words': '#note .words',
    'ar-menu': '#arBtn', 'ar-choice': '#pop [data-ar]', contents: '#toc', 'contents-button': '#tocBtn', 'text-button': '#aaBtn',
    sheet: '#sheet', notice: '.notice', 'next-note': '.pn a.nx', 'more-lines': '#moreBtn',
  },
  B: {
    passage: '#psg', chart: '#cen', 'chart-name': '#cen .who .nm', 'chart-foot': '#cen .also', 'chart-key': '#cen .key',
    ruler: '#cen .crow.ruler', reading: '#rd', 'who-list': '.wc', 'read-col': '#rd .col', 'col-head': '.col-h', 'note-meta': '.note .meta',
    lemma: '.note .lem', 'note-orig': '.note .g', 'note-en': '.note .e', 'copy-ref': '[data-copy]', len: '[data-set="len"]',
    settings: '#chBtn', 'next-passage': '#psg .step[data-go="1"]',
  },
};
const T = (pg, name) => `[data-test="${name}"]` + (LEGACY && LEG[pg][name] ? `, ${LEG[pg][name]}` : '');
const lineSel = loc => `[data-test="passage-line"][data-line="${loc}"]` + (LEGACY ? `, #psg .gl[data-line="${num(loc)}"]` : '');
const pickSel = loc => `[data-test="line-pick"][data-line="${loc}"]` + (LEGACY ? `, .rcb[data-line="${num(loc)}"]` : '');
const barSel = id => `[data-test="bar"][data-note-id="${id}"]` + (LEGACY ? `, [data-bar="${id}"]` : '');
const wordSel = w => `[data-test="lens-open"][data-word="${w}"]` + (LEGACY ? `, #note .wb[data-lens="${w}"]` : '');
const cmSel = v => `[data-test="cm-choice"][data-value="${v}"]` + (LEGACY ? `, [data-set="cm"][data-val="${v}"]` : '');
const curSel = '[data-note-id]:not([data-test="bar"])[data-current="true"]:not([data-test="bar"])' + (LEGACY ? ', .note.cur' : '');

/* ---------- in-page helpers ---------- */
function LIB(legacy) {
  const A = {};
  A.legacy = legacy;
  A.col = s => {
    if (!s) return null;
    let m = /rgba?\(([^)]+)\)/.exec(s);
    if (m) { const v = m[1].split(/[\s,\/]+/).filter(Boolean).map(parseFloat); return { r: v[0], g: v[1], b: v[2], a: v.length > 3 ? v[3] : 1 }; }
    m = /color\(srgb ([\d.]+) ([\d.]+) ([\d.]+)(?: \/ ([\d.]+))?\)/.exec(s);
    if (m) return { r: m[1] * 255, g: m[2] * 255, b: m[3] * 255, a: m[4] != null ? +m[4] : 1 };
    return null;
  };
  A.lum = c => { const f = x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  A.ratio = (a, b) => { const x = A.lum(a), y = A.lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  A.bg = el => { for (let e = el; e && e.nodeType === 1; e = e.parentElement) { const c = A.col(getComputedStyle(e).backgroundColor); if (c && c.a >= 0.5) return c; } return { r: 251, g: 251, b: 249, a: 1 }; };
  A.shown = el => {
    if (!el || !el.isConnected) return false;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) return false;
    for (let e = el; e && e.nodeType === 1; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return false; if (e.hidden) return false; }
    return true;
  };
  A.q = (sel, root) => [...(root || document).querySelectorAll(sel)].filter(A.shown);
  A.q1 = (sel, root) => A.q(sel, root)[0] || null;
  A.inView = el => { if (!A.shown(el)) return false; const r = el.getBoundingClientRect(); return r.top >= -1 && r.left >= -1 && r.bottom <= innerHeight + 1 && r.right <= innerWidth + 1; };
  A.top = el => el.getBoundingClientRect().top + scrollY;
  A.text = el => (el ? (el.innerText || el.textContent || '') : '').replace(/\s+/g, ' ').trim();
  A.texts = root => {
    const out = [], w = document.createTreeWalker(root || document.body, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) { if (!n.data.trim()) continue; const e = n.parentElement; if (!e || !A.shown(e)) continue; if (e.closest('script,style')) continue; out.push({ n, e }); }
    return out;
  };
  A.lh = el => { const cs = getComputedStyle(el); const lh = parseFloat(cs.lineHeight); return isNaN(lh) ? parseFloat(cs.fontSize) * 1.2 : lh; };
  A.lines = el => { const cs = getComputedStyle(el); const h = el.getBoundingClientRect().height - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom) - parseFloat(cs.borderTopWidth) - parseFloat(cs.borderBottomWidth); return h / A.lh(el); };
  // characters per full line, by measuring where each character falls
  A.cpl = el => {
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), r = document.createRange(), lines = new Map(); let n, count = 0;
    while ((n = w.nextNode()) && count < 1600) for (let i = 0; i < n.length && count < 1600; i++, count++) {
      r.setStart(n, i); r.setEnd(n, i + 1); const rc = r.getClientRects()[0]; if (!rc || !rc.width) continue;
      const k = Math.round((rc.top + rc.bottom) / 2 / 6); lines.set(k, (lines.get(k) || 0) + 1);
    }
    const v = [...lines.entries()].sort((a, b) => a[0] - b[0]).map(x => x[1]); if (v.length < 2) return null; v.pop(); v.sort((a, b) => a - b); return v[Math.floor(v.length / 2)];
  };
  A.charRect = (el, last) => {
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), r = document.createRange(); let n, best = null;
    while ((n = w.nextNode())) for (let i = 0; i < n.length; i++) { if (!n.data[i].trim()) continue; r.setStart(n, i); r.setEnd(n, i + 1); const rc = r.getClientRects()[0]; if (!rc || !rc.width) continue; if (!last) return rc; best = rc; }
    return best;
  };
  // bottom of sticky or fixed chrome covering the top of the window (side panels excluded)
  A.stickyBottom = () => {
    let b = 0;
    for (const el of document.querySelectorAll('body *')) {
      const cs = getComputedStyle(el); if (cs.position !== 'sticky' && cs.position !== 'fixed') continue;
      if (!A.shown(el)) continue;
      const r = el.getBoundingClientRect();
      if (r.height < 2 || r.bottom <= 0 || r.top > 220 || r.width < 150 || r.height > innerHeight * 0.85) continue;
      b = Math.max(b, r.bottom);
    }
    return Math.round(b);
  };
  A.CTRL = 'a[href], button, select, input, summary, [role=button], [role=tab], [role=menuitem], [role=menuitemradio]';
  A.controls = root => A.q(A.CTRL, root);
  A.name = el => (el.getAttribute('aria-label') || (el.getAttribute('aria-labelledby') ? A.text(document.getElementById(el.getAttribute('aria-labelledby'))) : '') || A.text(el)).trim();
  A.norm = w => w.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/ς/g, 'σ').replace(/[’'ʼ]/g, '');
  A.toks = s => (s.match(/[\p{L}\p{M}’ʼ']+/gu) || []).map(A.norm);
  A.greek = s => /[Ͱ-Ͽἀ-῿]/.test(s);
  window.A2 = A;
}

/* ---------- running ---------- */
let br, fails = 0, ran = 0;
const checks = [];
const check = (id, title, fn) => checks.push({ id, title, fn });
const report = (id, title, ok, detail) => { ran++; if (!ok) fails++; console.log(`${ok ? 'PASS' : 'FAIL'}  [${id}] ${title}${detail ? '  — ' + detail : ''}`); };
const short = (a, k = 5) => a.slice(0, k).join('; ') + (a.length > k ? ` (+${a.length - k} more)` : '');

const url = (pg, hash, root) => 'file://' + path.join(root || HILL, round, pg, 'index.html') + (hash ? '#' + hash : '');
async function open(dev, pg, hash, o = {}) {
  const ctx = await br.newContext({ ...DEV[dev] });
  await ctx.addInitScript(LIB, LEGACY);
  if (o.init) await ctx.addInitScript(o.init);
  if (o.blockFonts) await ctx.route(/fonts\.(gstatic|googleapis)\.com/, r => r.abort());
  const p = await ctx.newPage();
  p._errs = []; p.on('pageerror', e => p._errs.push(e.message));
  p._touch = !!DEV[dev].hasTouch;
  await p.goto(url(pg, hash, o.root), { waitUntil: 'load' });
  if (!o.blockFonts) await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(o.wait || 350);
  p.done = () => ctx.close().catch(() => {});
  return p;
}
// tap on a phone, click on desktop; false if nothing to act on
async function act(p, sel, wait = 400) {
  const loc = p.locator(sel).filter({ visible: true }).first();
  if (!(await loc.count())) return false;
  await loc.scrollIntoViewIfNeeded({ timeout: 3000 }).catch(() => {});
  try { p._touch ? await loc.tap({ timeout: 4000 }) : await loc.click({ timeout: 4000 }); } catch (e) { return false; }
  await p.waitForTimeout(wait);
  return true;
}
const has = async (p, sel) => p.evaluate(s => A2.q(s).length, sel);
const hashOf = p => p.evaluate(() => decodeURIComponent(location.hash));

/* ---------- data variants (temporary copies of the round) ---------- */
const TMP = path.join(HILL, '.accept2-tmp');
function variant(name, mutate) {
  const root = path.join(TMP, name);
  fs.rmSync(root, { recursive: true, force: true });
  fs.mkdirSync(path.join(root, 'data'), { recursive: true });
  fs.cpSync(path.join(HILL, round), path.join(root, round), { recursive: true });
  const d = JSON.parse(JSON.stringify(data)); mutate(d);
  fs.writeFileSync(path.join(root, 'data/commentary.json'), JSON.stringify(d));
  fs.writeFileSync(path.join(root, 'data/commentary.js'), 'window.DATA = ' + JSON.stringify(d) + ';\n');
  return root;
}
// a fifth live commentator, made of copies of Simplicius's notes (test data only, never shown to readers)
const FIVE = d => {
  const c = { id: 'testfive', name: 'Testfive of Ephesus', dates: '12th c.', edition: 'CAG XX, ed. Testeditor 1900', kind: 'lemma commentary', lang: 'grc', color: '#3d6b4f' };
  d.commentators.splice(d.commentators.findIndex(x => x.id === 'aquinas'), 0, c);
  const s1 = d.notes.find(n => n.id === 'simp-1'), s4 = d.notes.find(n => n.id === 'simp-4');
  d.notes.push(Object.assign({}, s1, { id: 'five-1', by: 'testfive', cite: 'In De an. 3,4' }), Object.assign({}, s4, { id: 'five-2', by: 'testfive', cite: 'In De an. 5,6' }));
  d.lens.words.forEach(w => { const e = w.entries.find(x => x.by === 'simplicius'); if (e) w.entries.splice(w.entries.indexOf(e) + 1, 0, Object.assign({}, e, { by: 'testfive' })); });
};
// the reported source as a field, with the English no longer naming it
const VIA = d => {
  const n = d.notes.find(x => x.id === 'phil-1');
  // The note's own text no longer names any source, so a page that reads the source from the
  // English finds nothing; only the data field can supply "Testvia". (Fixed 2026-11-30: the earlier
  // version put "Testsource" into the English, which every page must display, so no page could pass.)
  n.en = n.en.replace('Alexander, as Plutarch says,', 'Alexander');
  n.orig = n.orig.replace('ὥς φησιν ὁ Πλούταρχος', 'ὥς φησιν');
  n.reports.forEach(r => { if (r.of === 'alexander') r.via = 'Testvia'; });
};
const copyInit = () => {
  window.__copied = null;
  try { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: t => { window.__copied = String(t); return Promise.resolve(); } } }); } catch (e) {}
  const ex = document.execCommand.bind(document);
  document.execCommand = (c, ...r) => { if (c === 'copy') { const a = document.activeElement; window.__copied = (a && 'value' in a && a.value) || String(getSelection()); return true; } return ex(c, ...r); };
};

/* =====================================================================
   D: one commentary as a book
   ===================================================================== */

check('D-R1', 'D desktop: sticky header and strip cover at most 30% once scrolled into the note, in every state', async () => {
  const bad = [], seen = [];
  for (const dev of ['1440', '1024']) for (const st of ['plain', 'quote', 'lens', 'more']) {
    const p = await open(dev, 'D', 'by=philoponus&note=phil-1');
    let ok = true;
    if (st === 'quote') ok = await act(p, `[data-test="quote-ref"][data-ref="402a10"]`);
    if (st === 'lens') ok = await act(p, T('D', 'lens-open'));
    if (st === 'more') ok = await act(p, T('D', 'more-lines'));
    if (!ok) { bad.push(`${dev} ${st}: control not found`); await p.done(); continue; }
    await p.evaluate(() => scrollTo(0, 600)); await p.waitForTimeout(450);
    const r = await p.evaluate(() => ({ y: scrollY, c: A2.stickyBottom(), h: innerHeight }));
    if (r.y < 400) bad.push(`${dev} ${st}: page did not scroll`);
    else { seen.push(`${dev} ${st} ${Math.round(100 * r.c / r.h)}%`); if (r.c > 0.30 * r.h) bad.push(`${dev} ${st}: ${r.c}px of ${r.h} (${Math.round(100 * r.c / r.h)}%)`); }
    await p.done();
  }
  return { ok: !bad.length && seen.length === 8, n: seen.length, detail: bad.length ? short(bad, 8) : seen.join(', ') };
});

check('D-R2', 'D desktop: the Greek column holds at least 45 characters a line at 1440 and 1024', async () => {
  const out = [], bad = [];
  for (const dev of ['1440', '1024']) {
    const p = await open(dev, 'D', 'by=philoponus&note=phil-1&cm=both&ar=both');
    const c = await p.evaluate(s => { const g = A2.q1(s); return g ? A2.cpl(g) : null; }, T('D', 'note-orig'));
    out.push(`${dev}: ${c}`); if (c == null || c < 45) bad.push(`${dev}: ${c == null ? 'no Greek paragraph' : c + ' characters'}`);
    await p.done();
  }
  return { ok: !bad.length, n: out.length, detail: bad.length ? bad.join('; ') : out.join(', ') };
});

check('D-R3', 'D: the quoted-line view marks only the words the note quotes (402a10 in phil-1)', async () => {
  const bad = [], seen = [];
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'D', 'by=philoponus&note=phil-1&ar=both');
    if (!(await act(p, `[data-test="quote-ref"][data-ref="402a10"]`, 500))) { bad.push(`${dev}: no 402a10 tag`); await p.done(); continue; }
    const r = await p.evaluate(() => {
      const ql = A2.q1('[data-test="quoted-line"]'); if (!ql) return { err: 'no quoted line shown' };
      const sp = A2.q('[data-test="quoted-span"]', ql); const t = sp.map(A2.text).join(' | ');
      return { n: sp.length, t };
    });
    if (r.err) bad.push(`${dev}: ${r.err}`);
    else { seen.push(dev); if (!r.n) bad.push(`${dev}: nothing marked as quoted`); else if (!/πάντῃ/.test(r.t) || /ἐκείνην/.test(r.t) || /owing to the presence/.test(r.t)) bad.push(`${dev}: marked "${r.t.slice(0, 80)}"`); }
    await p.done();
  }
  return { ok: !bad.length && seen.length === 2, n: seen.length, detail: bad.join('; ') };
});

async function smallType(pg, dev, hash, before, chartMin) {
  const p = await open(dev, pg, hash);
  if (before) await before(p);
  const r = await p.evaluate(([chartSel, chartMin]) => {
    const out = {}; let n = 0;
    for (const { e } of A2.texts()) {
      n++; const fs = parseFloat(getComputedStyle(e).fontSize);
      const min = chartSel && e.closest(chartSel) ? chartMin : 12.5;
      if (fs < min - 0.01) { const k = `${fs}px ${e.tagName.toLowerCase()}.${String(e.className).split(' ')[0]} "${A2.text(e).slice(0, 18)}"`; out[k] = 1; }
    }
    return { n, small: Object.keys(out) };
  }, [chartMin ? T('B', 'chart') : null, chartMin || 12.5]);
  await p.done();
  return r;
}
for (const dev of PHONES) check('D-R4', `D [${dev}]: no text under 12.5px (note, tags, Reports, lens open, word buttons)`, async () => {
  const a = await smallType('D', dev, 'by=philoponus&note=phil-1');
  const b = await smallType('D', dev, 'by=philoponus&note=phil-1', p => act(p, T('D', 'lens-open'), 500));
  const small = [...new Set(a.small.concat(b.small))];
  return { ok: !small.length, n: a.n + b.n, detail: `${a.n + b.n} text nodes; ` + short(small, 6) };
});

for (const dev of ['iPhone 13', 'iPhone SE']) check(dev === 'iPhone 13' ? 'D-R6' : 'D-P3', `D [${dev}]: no Greek block runs more than 13 lines before its English`, async () => {
  const bad = []; let n = 0;
  for (const u of TEXTUNITS) {
    const p = await open(dev, 'D', `by=${u.by}&note=${u.id}&cm=both`);
    const ls = await p.evaluate(s => A2.q(s).map(g => Math.round(A2.lines(g))), T('D', 'note-orig'));
    n += ls.length; const m = Math.max(0, ...ls); if (m > 13) bad.push(`${u.id} ${m} lines`);
    await p.done();
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} Greek/Latin blocks; ` + short(bad, 8) };
});

check('D-R7', 'D: a Bekker number in the note heading is set in the interface face (them-1-p1, "On 402a1–4")', async () => {
  const p = await open('iPhone 13', 'D', 'by=themistius&note=them-1-p1');
  const r = await p.evaluate(s => { const h = A2.q1(s); if (!h) return null; return A2.texts(h).filter(x => /\d/.test(x.n.data)).map(x => getComputedStyle(x.e).fontFamily); }, T('D', 'note-heading'));
  await p.done();
  const ok = !!r && r.length > 0 && r.every(f => /Sofia/i.test(f));
  return { ok, n: r ? r.length : 0, detail: r ? `digits set in: ${[...new Set(r)].join(' | ')}` : 'no note heading' };
});

check('D-C1', 'D: "Also on" gives one row per commentator, each note named by citation and what it is on', async () => {
  const bad = []; let n = 0;
  for (const [id, by] of [['them-1-p1', 'themistius'], ['phil-1', 'philoponus']]) {
    const p = await open('1440', 'D', `by=${by}&note=${id}`);
    const r = await p.evaluate(([rowS, noteS]) => {
      const rows = A2.q(rowS).map(li => ({ by: li.dataset.by || A2.text(li).split(/[\s,]/)[0].toLowerCase(), t: A2.text(li), notes: A2.q(noteS, li).map(a => ({ t: A2.text(a), la: !!a.querySelector('[lang=la]') || a.getAttribute('lang') === 'la' })) }));
      return rows;
    }, [T('D', 'also-row'), T('D', 'also-note')]);
    n += r.length;
    const keys = r.map(x => x.by), dup = keys.filter((k, i) => keys.indexOf(k) !== i);
    if (!r.length) bad.push(`${id}: no rows`);
    if (dup.length) bad.push(`${id}: ${[...new Set(dup)].join(', ')} on more than one row (${r.length} rows)`);
    r.forEach(row => row.notes.forEach(x => { if (!/\d/.test(x.t) || !(A2greek(x.t) || /paraphrase|lemma only/i.test(x.t) || x.la)) bad.push(`${id}: entry "${x.t.slice(0, 40)}" does not say what the note is on`); }));
    if (id === 'phil-1') { const s = r.find(x => /simplicius/.test(x.by)); if (!s || !/6,18/.test(s.t) || !/τῶν καλῶν/.test(s.t)) bad.push(`phil-1: Simplicius row reads "${s ? s.t.slice(0, 60) : '(none)'}"`); }
    await p.done();
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} rows; ` + short(bad, 5) };
});
const A2greek = s => /[Ͱ-Ͽἀ-῿]/.test(s);

check('D-C2', 'D: "Also on" lists the commentator\'s own overlapping notes (phil-1 lists Philoponus 22,17)', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
  const r = await p.evaluate(s => { const a = A2.q1(s); return a ? [...a.querySelectorAll('a[href]')].map(x => x.getAttribute('href')) : null; }, T('D', 'also'));
  await p.done();
  return { ok: !!r && r.some(h => /note=phil-2\b/.test(h)), n: r ? r.length : 0, detail: r ? `${r.length} links; phil-2 ${r.some(h => /note=phil-2\b/.test(h)) ? '' : 'not '}among them` : 'no Also on section' };
});

async function lensRow(p, by) {
  return p.evaluate(([rowS, by, name]) => {
    const rows = A2.q(rowS);
    const row = rows.find(r => r.dataset.by === by) || rows.find(r => A2.text(r).toLowerCase().startsWith(name.toLowerCase()));
    return row ? A2.text(row) : null;
  }, [T('D', 'lens-row'), by, NAME[by]]);
}
check('D-C3', 'D lens: a row with nothing to show says so plainly (ἱστορία, Philoponus)', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
  const ok1 = await act(p, wordSel('ἱστορία'), 500);
  const t = ok1 ? await lensRow(p, 'philoponus') : null;
  await p.done();
  const ok = !!t && /excerpt/i.test(t) && !/No passage on this word in the text held here/i.test(t);
  return { ok, n: t ? 1 : 0, detail: t ? `row reads "${t.slice(0, 110)}"` : 'lens or row not found' };
});

check('D-C4', 'D: changing commentator opens his note on the current note\'s first line', async () => {
  const cases = [['themistius', 'them-1-p1', 'simplicius', 'simp-1'], ['simplicius', 'simp-3', 'philoponus', 'phil-2'], ['themistius', 'them-1-p2', 'simplicius', 'simp-4'], ['aquinas', 'aq-1', 'philoponus', 'phil-1']];
  const bad = [], seen = [];
  for (const [by, id, to, want] of cases) {
    const p = await open('iPhone 13', 'D', `by=${by}&note=${id}`);
    let h = '';
    if (await act(p, '[data-test="commentators"]') && await act(p, `[data-test="switch-${to}"]`, 500)) h = await hashOf(p);
    const got = (/note=([\w-]+)/.exec(h) || [])[1] || '(nothing)';
    seen.push(`${id}→${to}: ${got}`); if (got !== want) bad.push(`${id}→${to} opened ${got}, want ${want}`);
    await p.done();
  }
  return { ok: !bad.length, n: seen.length, detail: bad.length ? bad.join('; ') : seen.join(', ') };
});

check('D-F1', 'D desktop: choosing "Aristotle above" by keyboard keeps focus on the control and the page still', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
  await p.evaluate(() => scrollTo(0, 300)); await p.waitForTimeout(200);
  const y0 = await p.evaluate(() => scrollY);
  const menu = p.locator(T('D', 'ar-menu')).filter({ visible: true }).first();
  if (await menu.count()) { await menu.focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(250); }
  const before = await p.evaluate(s => A2.text(A2.q1(s)), T('D', 'strip'));
  const picked = await p.evaluate(s => { const c = A2.q(s).find(b => b.getAttribute('aria-pressed') !== 'true' && b.getAttribute('aria-checked') !== 'true'); if (!c) return false; c.setAttribute('data-a2pick', '1'); c.focus(); return true; }, T('D', 'ar-choice'));
  if (!picked) { await p.done(); return { ok: false, n: 0, detail: 'no Aristotle-above choice found' }; }
  await p.keyboard.press(' '); await p.waitForTimeout(400);
  const r = await p.evaluate(([m, c, s]) => { const a = document.activeElement; return { y: scrollY, onCtl: !!a && a !== document.body && (a.matches(m) || a.matches(c)), act: a ? a.tagName + '#' + a.id : 'none', changed: A2.text(A2.q1(s)) }; }, [T('D', 'ar-menu'), T('D', 'ar-choice'), T('D', 'strip')]);
  await p.done();
  const ok = r.onCtl && Math.abs(r.y - y0) <= 2 && r.changed !== before;
  return { ok, n: 1, detail: `focus on ${r.act}${r.onCtl ? ' (the control)' : ''}; scroll moved ${r.y - y0}px; choice ${r.changed !== before ? 'applied' : 'not applied'}` };
});

check('D-F2', 'D desktop: no menu roles without menu keys (role=menu and ArrowDown, or plain buttons)', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
  const bad = []; let n = 0;
  for (const s of [T('D', 'ar-menu'), '[data-test="commentators"]']) {
    const m = p.locator(s).filter({ visible: true }).first();
    if (!(await m.count())) continue;
    await m.focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(250);
    const r = await p.evaluate(() => { const items = A2.q('[role^="menuitem"]'); return { items: items.length, inMenu: items.every(i => i.closest('[role="menu"]')), act: document.activeElement && document.activeElement.getAttribute('role') }; });
    n++;
    if (r.items) {
      const a0 = await p.evaluate(() => document.activeElement && document.activeElement.outerHTML.slice(0, 60));
      await p.keyboard.press('ArrowDown'); await p.waitForTimeout(100);
      const a1 = await p.evaluate(() => document.activeElement && document.activeElement.outerHTML.slice(0, 60));
      if (!r.inMenu) bad.push(`${s.split(',')[0]}: ${r.items} menuitem roles outside role=menu`);
      if (a0 === a1) bad.push(`${s.split(',')[0]}: ArrowDown does not move focus`);
    }
    await p.keyboard.press('Escape'); await p.waitForTimeout(150);
  }
  await p.done();
  return { ok: n > 0 && !bad.length, n, detail: `${n} menus opened; ` + bad.join('; ') };
});

check('D-F3', 'D desktop: Enter on a word button puts focus in the lens; Escape closes it and returns focus to the button', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
  const b = p.locator(T('D', 'lens-open')).filter({ visible: true }).first();
  if (!(await b.count())) { await p.done(); return { ok: false, n: 0, detail: 'no word button' }; }
  await b.evaluate(e => e.setAttribute('data-a2word', '1'));
  await b.focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(400);
  const inLens = await p.evaluate(s => { const l = A2.q1(s); return !!l && l.contains(document.activeElement); }, T('D', 'lens'));
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  const r = await p.evaluate(s => ({ open: !!A2.q1(s), back: !!document.activeElement && document.activeElement.hasAttribute('data-a2word') }), T('D', 'lens'));
  await p.done();
  return { ok: inLens && !r.open && r.back, n: 1, detail: `focus in lens after Enter: ${inLens}; lens closed by Escape: ${!r.open}; focus back on the word: ${r.back}` };
});

check('D-F4', 'D phone: contents, commentator, text and lens sheets keep focus inside while open (14 Tabs)', async () => {
  const bad = [], seen = [];
  for (const [name, opener, box] of [['contents', T('D', 'contents-button'), T('D', 'sheet')], ['commentators', '[data-test="commentators"]', T('D', 'sheet')], ['text', T('D', 'text-button'), T('D', 'sheet')], ['lens', T('D', 'lens-open'), T('D', 'lens')]]) {
    const p = await open('iPhone 13', 'D', 'by=philoponus&note=phil-1');
    if (!(await act(p, opener, 450))) { bad.push(`${name}: opener not found`); await p.done(); continue; }
    if (!(await has(p, box))) { bad.push(`${name}: no open sheet`); await p.done(); continue; }
    let out = 0;
    for (let i = 0; i < 14; i++) { await p.keyboard.press('Tab'); if (!(await p.evaluate(s => { const b = A2.q1(s); return !!b && b.contains(document.activeElement); }, box))) out++; }
    seen.push(name); if (out) bad.push(`${name}: focus left the sheet on ${out} of 14 Tabs`);
    await p.done();
  }
  return { ok: !bad.length && seen.length === 4, n: seen.length, detail: bad.join('; ') };
});

check('D-F5', 'D desktop: Escape hides the quoted line', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
  const ok1 = await act(p, `[data-test="quote-ref"][data-ref="402a10"]`, 400);
  const shown = ok1 && await has(p, '[data-test="quoted-line"]');
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  const after = await has(p, '[data-test="quoted-line"]');
  await p.done();
  return { ok: shown && !after, n: shown ? 1 : 0, detail: shown ? `quoted line ${after ? 'still shown' : 'hidden'} after Escape` : 'quoted line never shown' };
});

// choose English notes in B, then follow a link to D in the same browser (so a stored preference counts too)
async function langRoundTrip(dev) {
  const res = [];
  for (const link of ['[data-test="back"]', '[data-note-id]:not([data-test="bar"]) a[href*="D/index.html"]']) {
    const p = await open(dev, 'B', 'by=philoponus&note=phil-1&cm=both&ar=both');
    if (p._touch) await act(p, '[data-test="settings"]');
    const ok = await act(p, cmSel('en'), 400);
    if (p._touch) await act(p, '[data-test="settings-close"]');
    if (!ok) { await p.done(); return { ok: false, res }; }
    if (!(await act(p, link, 900))) { res.push(null); await p.done(); continue; }
    await p.evaluate(() => document.fonts.ready).catch(() => {}); await p.waitForTimeout(300);
    const r = await p.evaluate(([o, e]) => /\/D\/index\.html/.test(location.pathname) ? { o: A2.q(o).length, e: A2.q(e).length } : null, [T('D', 'note-orig'), T('D', 'note-en')]);
    res.push(r); await p.done();
  }
  return { ok: true, res };
}
check('D-F6', 'B to D: choosing English notes in B, then Back or "Open in the book view", shows English only in D', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const r = await langRoundTrip(dev);
    if (!r.ok) { bad.push(`${dev}: English choice not found in B`); continue; }
    r.res.forEach((x, i) => { const w = i ? 'book link' : 'Back'; if (!x) { bad.push(`${dev} ${w}: link not found or did not open D`); return; } n++; if (x.o > 0 || x.e === 0) bad.push(`${dev} ${w}: D shows ${x.o} original and ${x.e} English paragraphs`); });
  }
  return { ok: n > 0 && !bad.length, n, detail: bad.join('; ') };
});

check('D-F7', 'D desktop: the first Tab reaches a visible "Skip to the note" link, which moves focus to the note', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
  await p.keyboard.press('Tab'); await p.waitForTimeout(150);
  const a = await p.evaluate(s => { const e = document.activeElement; return { skip: !!e && e.matches(s), vis: !!e && A2.inView(e), t: e ? A2.text(e) : '' }; }, T('D', 'skip-link'));
  let inNote = false;
  if (a.skip) { await p.keyboard.press('Enter'); await p.waitForTimeout(300); inNote = await p.evaluate(([n, h]) => { const e = document.activeElement; return !!e && (e.matches(h) || !!e.closest(n)); }, [T('D', 'note'), T('D', 'note-heading')]); }
  await p.done();
  return { ok: a.skip && a.vis && inNote, n: 1, detail: `first Tab on "${a.t.slice(0, 30)}"; skip link ${a.skip ? '' : 'not '}focused${a.skip ? `, ${a.vis ? 'visible' : 'not visible'}, focus ${inNote ? 'moved to the note' : 'did not reach the note'}` : ''}` };
});

check('D-F8', 'D desktop: one h1, and an h2 for the strip, "Also on", the contents and the lens', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
  const r1 = await p.evaluate(([s, a, c]) => ({ h1: A2.q('h1').length, strip: A2.q(`:is(${s}) h2`).length, also: A2.q(`:is(${a}) h2`).length, toc: A2.q(`:is(${c}) h2`).length }), [T('D', 'strip'), T('D', 'also'), T('D', 'contents')]);
  await act(p, T('D', 'lens-open'), 400);
  const lens = await p.evaluate(l => A2.q(`:is(${l}) h2`).length, T('D', 'lens'));
  await p.done();
  const ok = r1.h1 === 1 && r1.strip >= 1 && r1.also >= 1 && r1.toc >= 1 && lens >= 1;
  return { ok, n: 5, detail: `h1 ${r1.h1}; h2 in strip ${r1.strip}, Also on ${r1.also}, contents ${r1.toc}, lens ${lens}` };
});

check('D-F9', 'D: the lens word is kept in the hash and reopens on reload', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
  const ok1 = await act(p, wordSel('εἴδησις'), 400);
  const h = await hashOf(p);
  await p.reload(); await p.waitForTimeout(600);
  const r = ok1 ? await p.evaluate(s => { const l = A2.q1(s); return l ? A2.text(l).slice(0, 60) : null; }, T('D', 'lens')) : null;
  await p.done();
  return { ok: ok1 && /lens=/.test(h) && !!r && /εἴδησις/.test(r), n: ok1 ? 1 : 0, detail: `hash after opening: ${h.slice(0, 80)}; after reload the lens is ${r ? 'open' : 'closed'}` };
});

async function greyOfDokei(p) {
  return p.evaluate(s => { const st = A2.q1(s); if (!st) return null; const t = A2.texts(st).find(x => /δοκεῖ/.test(x.n.data)); if (!t) return null; return A2.lum(A2.col(getComputedStyle(t.e).color)); }, T('D', 'strip'));
}
check('D-F10', 'D: "2 lines before and after" keeps words outside the note\'s sentence grey (δοκεῖ δὲ καὶ at 402a4, them-1-p1)', async () => {
  const p = await open('1440', 'D', 'by=themistius&note=them-1-p1');
  const before = await greyOfDokei(p);
  const ok1 = await act(p, T('D', 'more-lines'), 400);
  const after = ok1 ? await greyOfDokei(p) : null;
  await p.done();
  const grey = l => l != null && l > 0.05;
  return { ok: grey(before) && grey(after), n: before == null ? 0 : 1, detail: `δοκεῖ before: ${before == null ? 'not found' : grey(before) ? 'grey' : 'black'}; after adding lines: ${after == null ? 'not found' : grey(after) ? 'grey' : 'black'}` };
});

check('D-F11', 'D: choosing Alexander from the commentator list gives the same notice as #by=alexander', async () => {
  const a = await open('iPhone 13', 'D', 'by=alexander');
  const ta = await a.evaluate(s => A2.q(s).map(A2.text).join(' '), T('D', 'notice')); await a.done();
  const b = await open('iPhone 13', 'D', 'by=philoponus&note=phil-2');
  let tb = '';
  if (await act(b, '[data-test="commentators"]') && await act(b, '[data-test="switch-alexander"]', 600)) tb = await b.evaluate(s => A2.q(s).map(A2.text).join(' '), T('D', 'notice'));
  await b.done();
  return { ok: !!ta && ta === tb, n: ta ? 1 : 0, detail: `#by=alexander: "${ta.slice(0, 70)}" | from the list: "${tb.slice(0, 70)}"` };
});

check('D-F12', 'D: the note head prints the full reference, edition included', async () => {
  const bad = []; let n = 0;
  for (const [by, id, re] of [['philoponus', 'phil-1', [/21,8/, /CAG XV/]], ['themistius', 'them-1-p1', [/CAG V\.3/, /to be checked/]]]) {
    const p = await open('1440', 'D', `by=${by}&note=${id}`);
    const t = await p.evaluate(s => A2.text(A2.q1(s)), T('D', 'note-head')); await p.done();
    if (t) n++;
    re.forEach(r => { if (!r.test(t)) bad.push(`${id}: head lacks ${r.source}`); });
  }
  return { ok: n === 2 && !bad.length, n, detail: bad.join('; ') };
});

for (const dev of ['iPhone 13', 'iPhone SE']) check('D-U1', `D [${dev}]: "Also on" rows are laid out alike (first range at the same place in every row; phil-1, them-1-p1)`, async () => {
  const bad = []; let n = 0, all = [];
  for (const [by, id] of [['philoponus', 'phil-1'], ['themistius', 'them-1-p1']]) {
  const p = await open(dev, 'D', `by=${by}&note=${id}`);
  const r = await p.evaluate(s => A2.q(s).map(row => {
    const t = A2.texts(row).find(x => /\b402a\d|\ba\d+\b/.test(x.n.data)); if (!t) return null;
    const rr = row.getBoundingClientRect(), tr = t.e.getBoundingClientRect();
    return { off: Math.round(tr.top - rr.top), t: A2.text(row).slice(0, 30) };
  }).filter(Boolean), T('D', 'also-row'));
  await p.done();
  const offs = r.map(x => x.off), spread = r.length ? Math.max(...offs) - Math.min(...offs) : 0;
  n += r.length; all.push(`${id}: ${offs.join(', ')}`);
  if (r.length < 2) bad.push(`${id}: ${r.length} rows with a range`); else if (spread > 3) bad.push(`${id}: range offsets ${offs.join(', ')}px`);
  }
  return { ok: n > 0 && !bad.length, n, detail: bad.length ? bad.join('; ') : all.join(' | ') };
});

check('D-U2', 'D phone: the contents sheet has one heading', async () => {
  const p = await open('iPhone 13', 'D', 'by=philoponus&note=phil-1');
  const ok1 = await act(p, T('D', 'contents-button'), 400);
  const r = ok1 ? await p.evaluate(s => { const sh = A2.q1(s); if (!sh) return null; const hs = new Set(A2.q('h1,h2,h3,h4,[role=heading]', sh)); A2.q('*', sh).forEach(e => { if (getComputedStyle(e).textTransform === 'uppercase' && A2.text(e) && !e.closest('a,button')) hs.add(e.closest('h1,h2,h3,h4,[role=heading]') || e); }); return [...hs].map(A2.text); }, T('D', 'sheet')) : null;
  await p.done();
  return { ok: !!r && r.length === 1, n: r ? r.length : 0, detail: r ? `headings: ${r.map(x => '"' + x.slice(0, 30) + '"').join(', ')}` : 'contents sheet not opened' };
});

check('D-U3', 'D lens: "Editor\'s summary" is said once, not before every entry', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
  await act(p, wordSel('εἴδησις'), 400);
  const r = await p.evaluate(s => { const l = A2.q1(s); return l ? (A2.text(l).match(/editor/gi) || []).length : null; }, T('D', 'lens'));
  await p.done();
  return { ok: r != null && r <= 1, n: r == null ? 0 : 1, detail: r == null ? 'lens not open' : `"editor" ${r} times` };
});

async function borders(pg, dev, hash) {
  const p = await open(dev, pg, hash);
  const r = await p.evaluate(() => {
    const bad = []; let n = 0;
    const els = new Set(A2.controls()); A2.q('[role=group]').forEach(e => els.add(e));
    for (const el of els) {
      const cs = getComputedStyle(el);
      const sides = ['Top', 'Right', 'Bottom', 'Left'];
      if (!sides.every(s => parseFloat(cs['border' + s + 'Width']) >= 1 && cs['border' + s + 'Style'] !== 'none')) continue;
      const own = A2.col(cs.backgroundColor), around = A2.bg(el.parentElement);
      if (own && own.a >= 0.5 && A2.ratio(own, around) >= 3) continue;   // a filled control: its fill marks it
      n++;
      const bc = A2.col(cs.borderTopColor), k = A2.ratio(bc, around);
      if (k < 3) bad.push(`"${(A2.name(el) || el.tagName).slice(0, 18)}" ${cs.borderTopColor} ${k.toFixed(2)}:1`);
    }
    return { n, bad };
  });
  await p.done(); return r;
}
for (const pg of ['D', 'B']) check(pg === 'D' ? 'D-U4' : 'B-U8', `${pg}: outlined controls have borders of at least 3:1 against the paper (1440 and iPhone 13)`, async () => {
  const hash = 'by=philoponus&note=phil-1';
  const a = await borders(pg, '1440', hash), b = await borders(pg, 'iPhone 13', hash);
  const bad = [...new Set(a.bad.concat(b.bad))];
  return { ok: a.n + b.n > 0 && !bad.length, n: a.n + b.n, detail: `${a.n + b.n} outlined controls; ` + short(bad, 5) };
});

async function underlines(pg, dev, hash, before) {
  const p = await open(dev, pg, hash); if (before) await before(p);
  const r = await p.evaluate(() => {
    const bad = []; let n = 0;
    const els = A2.controls().flatMap(c => [c, ...c.querySelectorAll('*')]);
    for (const el of els) {
      const cs = getComputedStyle(el); if (!/underline/.test(cs.textDecorationLine) || !A2.shown(el)) continue;
      n++; const k = A2.ratio(A2.col(cs.textDecorationColor), A2.bg(el));
      if (k < 3) bad.push(`"${A2.text(el).slice(0, 20)}" ${cs.textDecorationColor} ${k.toFixed(2)}:1`);
    }
    return { n, bad };
  });
  await p.done(); return r;
}
for (const pg of ['D', 'B']) check(pg === 'D' ? 'D-U5' : 'B-U10', `${pg}: underlines on text buttons reach 3:1`, async () => {
  const a = await underlines(pg, '1440', 'by=philoponus&note=phil-1', pg === 'B' ? (p => act(p, T('B', 'settings'), 300)) : null);
  const b = await underlines(pg, 'iPhone 13', 'by=philoponus&note=phil-1', pg === 'B' ? (p => act(p, '[data-test="settings"]', 300)) : null);
  const bad = [...new Set(a.bad.concat(b.bad))];
  return { ok: a.n + b.n > 0 && !bad.length, n: a.n + b.n, detail: `${a.n + b.n} underlined elements; ` + short(bad, 5) };
});

check('D-U6', 'D [iPhone SE]: the lens\'s fixed top takes at most 25% of the screen', async () => {
  const p = await open('iPhone SE', 'D', 'by=philoponus&note=phil-1');
  const ok1 = await act(p, T('D', 'lens-open'), 450);
  const r = ok1 ? await p.evaluate(s => { const l = A2.q1(s); if (!l) return null; let h = 0; A2.q('*', l).forEach(e => { const cs = getComputedStyle(e); if (cs.position === 'sticky' || cs.position === 'fixed') h = Math.max(h, e.getBoundingClientRect().height); }); return { h: Math.round(h), H: innerHeight }; }, T('D', 'lens')) : null;
  await p.done();
  return { ok: !!r && r.h <= 0.25 * r.H, n: r ? 1 : 0, detail: r ? `${r.h}px of ${r.H}` : 'lens not opened' };
});

for (const pg of ['D', 'B']) check(pg === 'D' ? 'D-U7' : 'B-R3', `${pg}: all text reaches 4.5:1 (3:1 when large) against its background (1440 and iPhone 13)`, async () => {
  const bad = new Set(); let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, pg, pg === 'B' ? 'by=philoponus&note=phil-1&ar=both' : 'by=themistius&note=them-1-p1&ar=both');
    const r = await p.evaluate(() => {
      const bad = []; let n = 0;
      for (const { e } of A2.texts()) {
        if (e.closest(':disabled,[aria-disabled="true"]')) continue;
        n++; const cs = getComputedStyle(e), fs = parseFloat(cs.fontSize), big = fs >= 24 || (fs >= 18.66 && +cs.fontWeight >= 700);
        const k = A2.ratio(A2.col(cs.color), A2.bg(e));
        if (k < (big ? 3 : 4.5)) bad.push(`"${A2.text(e).slice(0, 16)}" ${cs.color} ${k.toFixed(2)}:1`);
      }
      return { n, bad };
    });
    n += r.n; r.bad.forEach(b => bad.add(`${dev} ${b}`)); await p.done();
  }
  return { ok: n > 0 && !bad.size, n, detail: `${n} text nodes; ` + short([...bad], 5) };
});

check('D-P1', 'D [iPhone SE]: each word button keeps its line tag, at 12.5px or more', async () => {
  const p = await open('iPhone SE', 'D', 'by=philoponus&note=phil-1');
  const r = await p.evaluate(s => A2.q(s).map(b => { const t = A2.texts(b).find(x => /\b(402)?a\d+\b/.test(x.n.data)); return t ? parseFloat(getComputedStyle(t.e).fontSize) : 0; }), T('D', 'lens-open'));
  await p.done();
  return { ok: r.length > 0 && r.every(x => x >= 12.5), n: r.length, detail: `${r.length} word buttons; tag sizes ${r.map(x => x ? x + 'px' : 'hidden').join(', ')}` };
});

check('D-P2', 'D [iPhone 13]: the next note is one tap from the end of the text, before "Also on"', async () => {
  const p = await open('iPhone 13', 'D', 'by=philoponus&note=phil-1');
  const r = await p.evaluate(([nx, al, o, e]) => {
    const a = A2.q1(nx), s = A2.q1(al), paras = A2.q(o).concat(A2.q(e)); if (!a || !paras.length) return null;
    const end = Math.max(...paras.map(x => A2.top(x) + x.getBoundingClientRect().height));
    return { before: !s || !!(a.compareDocumentPosition(s) & Node.DOCUMENT_POSITION_FOLLOWING), gap: Math.round(A2.top(a) - end) };
  }, [T('D', 'next-note'), T('D', 'also'), T('D', 'note-orig'), T('D', 'note-en')]);
  await p.done();
  return { ok: !!r && r.before && r.gap <= 300, n: r ? 1 : 0, detail: r ? `next-note link ${r.before ? 'before' : 'after'} "Also on", ${r.gap}px below the end of the text` : 'no next-note link or no text' };
});

check('D-H1', 'D lens: no "does not use the word" where he uses another form (ἀκρίβεια, Aquinas: certior)', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
  await act(p, wordSel('ἀκρίβεια'), 400);
  const t = await lensRow(p, 'aquinas'); await p.done();
  return { ok: !!t && !/does not use/i.test(t), n: t ? 1 : 0, detail: t ? `Aquinas row: "${t.slice(0, 90)}"` : 'row not found' };
});

check('D-H2', 'D lens: "does not use" lines speak of the excerpt, not "here"', async () => {
  const rows = [];
  for (const w of ['εἴδησις', 'ἀκρίβεια', 'ἱστορία']) {
    const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
    await act(p, wordSel(w), 400);
    rows.push(...await p.evaluate(s => A2.q(s).map(A2.text).filter(t => /does not use|not use the word|no form of/i.test(t)), T('D', 'lens-row')));
    await p.done();
  }
  const bad = rows.filter(t => !/excerpt/i.test(t));
  return { ok: rows.length > 0 && !bad.length, n: rows.length, detail: `${rows.length} such rows; ` + short(bad.map(t => '"' + t.slice(0, 60) + '"'), 3) };
});

check('D-H3', 'D: a fifth live commentator fits (test data: list, "Also on", lens; 390 and 1440)', async () => {
  const root = variant('five', FIVE);
  const bad = []; let n = 0;
  for (const dev of ['iPhone 13', '1440']) {
    const p = await open(dev, 'D', 'by=testfive&note=five-1', { root });
    const r = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, w: innerWidth, errs: 0 }));
    if (r.sw > r.w) bad.push(`${dev}: page ${r.sw}px wide`);
    if (p._errs.length) bad.push(`${dev}: script error ${p._errs[0]}`);
    if (await act(p, '[data-test="commentators"]')) {
      const c = await p.evaluate(() => { const o = A2.q('[data-test^="switch-"]'); return { n: o.length, five: o.some(x => x.dataset.test === 'switch-testfive'), clip: o.filter(x => [x, ...x.querySelectorAll('*')].some(e => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX !== 'visible')).map(A2.text) }; });
      n += c.n; if (!c.five) bad.push(`${dev}: Testfive not in the commentator list`); if (c.clip.length) bad.push(`${dev}: clipped ${short(c.clip, 2)}`);
    } else bad.push(`${dev}: commentator list not opened`);
    await p.done();
    const q = await open(dev, 'D', 'by=philoponus&note=phil-1', { root });
    const a = await q.evaluate(s => A2.q(s).some(r => /testfive/i.test(A2.text(r))), T('D', 'also'));
    if (!a) bad.push(`${dev}: Testfive not in "Also on" on phil-1`);
    await act(q, wordSel('εἴδησις'), 400);
    const l = await q.evaluate(s => { const l = A2.q1(s); return l ? { five: /testfive/i.test(A2.text(l)), over: l.scrollWidth > l.clientWidth + 1 } : null; }, T('D', 'lens'));
    if (!l) bad.push(`${dev}: lens not opened`); else { n++; if (!l.five) bad.push(`${dev}: Testfive not in the lens`); if (l.over) bad.push(`${dev}: lens overflows sideways`); }
    const sw = await q.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    if (sw) bad.push(`${dev}: phil-1 page scrolls sideways`);
    await q.done();
  }
  return { ok: n > 0 && !bad.length, n, detail: short(bad, 6) };
});

check('D-H4', 'D: Themistius parts say the division is the editors\', not his (them-1-p2)', async () => {
  const p = await open('1440', 'D', 'by=themistius&note=them-1-p2');
  const t = await p.evaluate(s => A2.text(A2.q1(s)), T('D', 'note-head')); await p.done();
  const ok = /division/i.test(t) && /\b(ours|editors?['’]?)\b/i.test(t) && !/this reader/i.test(t);
  return { ok, n: t ? 1 : 0, detail: `head reads "${t.slice(0, 140)}"` };
});

check('D-H5', 'D: a reported reader\'s row cannot be read as a citation of his source (phil-2, Alexander)', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-2');
  const t = await p.evaluate(s => A2.q(s).map(A2.text).filter(x => /Alexander/.test(x)), T('D', 'also-row')); await p.done();
  const bad = t.filter(x => !/Philoponus,? 21,8/.test(x) || /Plutarch,? 21,8/.test(x) || !/cites Plutarch/.test(x));
  return { ok: t.length > 0 && !bad.length, n: t.length, detail: t.length ? `row reads "${t[0].slice(0, 90)}"` : 'no Alexander row' };
});

check('D-H6', 'D: lemma words that differ from the text are marked; elision alone is not (phil-6, phil-10, simp-3, phil-8 marked; phil-1, simp-2 not)', async () => {
  const bad = []; let n = 0;
  for (const [id, want] of [['phil-6', 1], ['phil-10', 1], ['simp-3', 1], ['phil-8', 1], ['phil-1', 0], ['simp-2', 0]]) {
    const u = UNITS.find(x => x.id === id);
    const p = await open('1440', 'D', `by=${u.by}&note=${id}`);
    const k = await p.evaluate(([h, v]) => { const e = A2.q1(h); return e ? A2.q(v, e).length : null; }, [T('D', 'note-head'), '[data-test="lemma-variant"]']);
    await p.done();
    if (k == null) { bad.push(`${id}: no note head`); continue; }
    n++; if (want ? k < 1 : k > 0) bad.push(`${id}: ${k} words marked`);
  }
  return { ok: n === 6 && !bad.length, n, detail: bad.join('; ') };
});

check('D-H7', 'D: the strip highlights only words that are in the lemma (phil-8, phil-1)', async () => {
  const bad = []; let n = 0;
  for (const id of ['phil-8', 'phil-1']) {
    const lem = data.notes.find(x => x.id === id).lemma;
    const p = await open('1440', 'D', `by=philoponus&note=${id}`);
    const r = await p.evaluate(([s, lem]) => { const L = new Set(A2.toks(lem)); const w = A2.q(s).flatMap(e => A2.toks(A2.text(e))); return { w: w.length, out: w.filter(x => !L.has(x)) }; }, [T('D', 'lemma-match'), lem]);
    await p.done();
    n += r.w; if (!r.w) bad.push(`${id}: nothing highlighted`); if (r.out.length) bad.push(`${id}: highlighted but not in the lemma: ${r.out.join(' ')}`);
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} highlighted words; ` + bad.join('; ') };
});

check('D-H8', 'D: "… marks a cut" appears only where the text shown has a cut', async () => {
  const bad = []; let n = 0;
  for (const u of TEXTUNITS) {
    const p = await open('1440', 'D', `by=${u.by}&note=${u.id}`);
    const r = await p.evaluate(([n, o, e]) => ({ says: /marks a cut/.test(A2.text(A2.q1(n))), cut: A2.q(o).concat(A2.q(e)).some(x => /…/.test(A2.text(x))) }), [T('D', 'note'), T('D', 'note-orig'), T('D', 'note-en')]);
    await p.done();
    if (r.says) { n++; if (!r.cut) bad.push(u.id); }
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} notes say it; no cut in ${bad.join(', ') || 'none'}` };
});

for (const [pg, id, hashes] of [['D', 'D-H9', ['by=themistius&note=them-1-p1', 'by=philoponus&note=phil-1', 'by=simplicius&note=simp-4']], ['B', 'B-H2', ['by=themistius&note=them-1-p1', 'by=simplicius&note=simp-4']]])
  check(id, `${pg}: every unchecked citation (pp. 1–2, pp. 7–8) carries "line numbers to be checked" (1440 and iPhone 13)`, async () => {
    const bad = new Set(); let n = 0;
    for (const dev of ['1440', 'iPhone 13']) for (const h of hashes) {
      const p = await open(dev, pg, h);
      const r = await p.evaluate(() => {
        const out = []; let n = 0;
        for (const { n: t, e } of A2.texts()) {
          if (!/\bpp?\.\s?\d/.test(t.data)) continue;
          n++;
          const blk = e.closest('li,p,button,a,[data-test="bar-label"],[data-test="bar"],h1,h2,h3,td,dd') || e;
          if (/to be checked|unchecked/i.test(A2.text(blk)) || blk.querySelector('[data-test="unchecked"]')) continue;
          out.push(`"${A2.text(blk).slice(0, 40)}"`);
        }
        return { n, out };
      });
      n += r.n; r.out.forEach(x => bad.add(`${dev} ${x}`)); await p.done();
    }
    return { ok: n > 0 && !bad.size, n, detail: `${n} citations; unmarked: ` + short([...bad], 4) };
  });

for (const pg of ['D', 'B']) check(pg === 'D' ? 'D-B1' : 'B-B1', `${pg}: a reported reader's source comes from the data field reports[].via (test data: via "Testvia", English reworded)`, async () => {
  const root = variant('via', VIA);
  const p = await open('1440', pg, 'by=philoponus&note=phil-1', { root });
  if (pg === 'B') await act(p, T('B', 'settings'), 300);
  const t = await p.evaluate(() => document.body.innerText);
  await p.done();
  const ok = /Testvia/.test(t) && !/Testsource|Plutarch/.test(t);
  return { ok, n: 1, detail: `page names ${['Testvia', 'Testsource', 'Plutarch'].filter(x => t.includes(x)).join(', ') || 'no source'}` };
});

check('D-B2', 'D and B: one shared core (identical /* core */ … /* /core */ block holding rng; no second rng outside it)', async () => {
  const src = pg => fs.readFileSync(path.join(HILL, round, pg, 'index.html'), 'utf8');
  const core = s => { const m = /\/\*\s*core\s*\*\/([\s\S]*?)\/\*\s*\/core\s*\*\//.exec(s); return m ? m[1] : null; };
  const d = src('D'), b = src('B'), cd = core(d), cb = core(b);
  const bad = [];
  if (!cd || !cb) bad.push(`core block in D: ${!!cd}, in B: ${!!cb}`);
  else {
    if (cd !== cb) bad.push('the two core blocks differ');
    if (!/\brng\b/.test(cd)) bad.push('core holds no rng');
    for (const [pg, s, c] of [['D', d, cd], ['B', b, cb]]) if (/function\s+rng\s*\(/.test(s.replace(c, ''))) bad.push(`${pg} defines rng outside the core`);
  }
  return { ok: !bad.length, n: 2, detail: bad.join('; ') || `${cd.length} characters shared` };
});

check('D-X1', 'D: no instruction sentence about red tags and dotted text', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
  const t = await p.evaluate(() => document.body.innerText); await p.done();
  return { ok: !/Red tags/i.test(t) && /\S/.test(t), n: 1, detail: /Red tags/i.test(t) ? 'the sentence is there' : '' };
});

check('D-X2', 'D: the word buttons carry at most a one-word label, and "on one word" is said at most once with the lens open', async () => {
  const p = await open('1440', 'D', 'by=philoponus&note=phil-1');
  const pre = await p.evaluate(s => { const w = A2.q1(s); if (!w) return null; const c = w.cloneNode(true); c.querySelectorAll('button').forEach(b => b.remove()); return A2.text(c); }, T('D', 'lens-words'));
  await act(p, T('D', 'lens-open'), 400);
  const k = (await p.evaluate(() => document.body.innerText)).match(/on one word/gi) || [];
  await p.done();
  return { ok: pre != null && pre.length <= 30 && k.length <= 1, n: pre == null ? 0 : 1, detail: pre == null ? 'no word-button block' : `label "${pre.slice(0, 80)}" (${pre.length} characters); "on one word" ${k.length} times` };
});

check('D-X3', 'D lens: everything in the lens besides the commentator rows, the word buttons and Close is at most 80 characters (εἴδησις; 1440 and iPhone SE) (tightened r8)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone SE']) {
    const p = await open(dev, 'D', 'by=philoponus&note=phil-1');
    await act(p, wordSel('εἴδησις'), 450);
    const t = await p.evaluate(([l, row]) => { const L = A2.q1(l); if (!L) return null; const c = L.cloneNode(true); c.querySelectorAll(`button, :is(${row})`).forEach(b => b.remove()); return A2.text(c); }, [T('D', 'lens'), T('D', 'lens-row')]);
    await p.done();
    if (t == null) { bad.push(`${dev}: lens not open`); continue; }
    n++; if (t.length > 80) bad.push(`${dev}: ${t.length} characters: "${t.slice(0, 120)}"`);
  }
  return { ok: n === 2 && !bad.length, n, detail: bad.join('; ') };
});

/* =====================================================================
   B: commentaries compared
   ===================================================================== */

check('B-R1', 'B desktop: sticky chrome covers at most 25% while reading notes (1440, 1024)', async () => {
  const bad = [], seen = [];
  for (const dev of ['1440', '1024']) {
    const p = await open(dev, 'B', 'by=philoponus&note=phil-1');
    await p.evaluate(() => { const n = A2.q1('[data-note-id]:not([data-test="bar"])'); scrollTo(0, (n ? A2.top(n) : 1200) + 400); }); await p.waitForTimeout(450);
    const r = await p.evaluate(() => ({ c: A2.stickyBottom(), h: innerHeight, y: scrollY }));
    seen.push(`${dev}: ${r.c}px (${Math.round(100 * r.c / r.h)}%)`); if (r.c > 0.25 * r.h || r.y < 200) bad.push(seen[seen.length - 1]);
    await p.done();
  }
  return { ok: !bad.length, n: seen.length, detail: seen.join(', ') };
});

check('B-R2', 'B desktop: with four open, at most 3 columns side by side at 1440 and 2 at 1024, none wrapped, others named, 40+ characters a line', async () => {
  const bad = []; let n = 0;
  for (const [dev, max] of [['1440', 3], ['1024', 2]]) {
    const p = await open(dev, 'B', 'p=1&c=themistius,philoponus,simplicius,aquinas&open=themistius,philoponus,simplicius,aquinas&from=phil-1&len=full&cm=both');
    const r = await p.evaluate(([colS, nsS, o, e]) => {
      const cols = A2.q(colS); const tops = [...new Set(cols.map(c => Math.round(A2.top(c) / 4)))];
      const names = cols.map(c => c.dataset.by || c.getAttribute('aria-label') || '');
      const ns = A2.q1(nsS);
      const cpl = cols.map(c => { const t = A2.q1(o, c) || A2.q1(e, c); return t ? A2.cpl(t) : null; });
      return { n: cols.length, tops: tops.length, names, ns: ns ? A2.text(ns) : '', cpl };
    }, [T('B', 'read-col'), '[data-test="not-shown"]', T('B', 'note-orig'), T('B', 'note-en')]);
    n += r.n;
    if (!r.n) bad.push(`${dev}: no columns`);
    if (r.tops > 1) bad.push(`${dev}: columns wrap onto ${r.tops} rows`);
    if (r.n > max) bad.push(`${dev}: ${r.n} columns side by side`);
    if (r.n < 4) { const miss = ['Themistius', 'Philoponus', 'Simplicius', 'Aquinas'].filter(x => !r.names.some(y => y.toLowerCase().includes(x.toLowerCase()))); miss.forEach(m => { if (!r.ns.includes(m)) bad.push(`${dev}: ${m} open but not shown and not named`); }); }
    const low = r.cpl.filter(c => c != null && c < 40); if (low.length) bad.push(`${dev}: ${low.join(', ')} characters a line`);
    await p.done();
  }
  return { ok: n > 0 && !bad.length, n, detail: short(bad, 6) };
});

check('B-R4', 'B [iPhone 13]: note meta takes at most two lines (Themistius part 2)', async () => {
  const p = await open('iPhone 13', 'B', 'by=themistius&note=them-1-p2');
  const r = await p.evaluate(s => A2.q(s).map(m => ({ l: Math.round(A2.lines(m) * 10) / 10, t: A2.text(m).slice(0, 30) })), T('B', 'note-meta'));
  await p.done();
  const bad = r.filter(x => x.l > 2.2);
  return { ok: r.length > 0 && !bad.length, n: r.length, detail: `${r.length} meta lines; ` + short(bad.map(x => `${x.l} lines "${x.t}"`), 3) };
});

check('B-R5', 'B [iPhone 13]: a shortened note does not end in a "…" of its own (no line-clamp ellipsis)', async () => {
  const p = await open('iPhone 13', 'B', 'by=themistius&note=them-1-p1');
  const r = await p.evaluate(() => {
    const shortN = A2.q('[data-note-id]:not([data-test="bar"])').filter(n => A2.q('button', n).some(b => /read in full/i.test(A2.text(b))));
    const bad = [];
    shortN.forEach(n => A2.q('*', n).forEach(e => { const cs = getComputedStyle(e); if ((cs.webkitLineClamp && cs.webkitLineClamp !== 'none') || cs.textOverflow === 'ellipsis') if (e.scrollHeight > e.clientHeight + 2 || e.scrollWidth > e.clientWidth + 1) bad.push(`${n.dataset.noteId}: "${A2.text(e).slice(0, 24)}"`); }));
    return { n: shortN.length, bad };
  });
  await p.done();
  return { ok: r.n > 0 && !r.bad.length, n: r.n, detail: `${r.n} shortened notes; clamped with an ellipsis: ` + short(r.bad, 4) };
});

check('B-R7', 'B [iPhone 13]: shortened text lines up with its lemma (simp-2)', async () => {
  const p = await open('iPhone 13', 'B', 'by=simplicius&note=simp-2');
  const r = await p.evaluate(([l, o]) => {
    const n = document.querySelector('[data-note-id="simp-2"]:not([data-test="bar"])'); if (!n) return null;
    const lem = A2.q1(l, n), g = A2.q1(o, n); if (!lem || !g) return null;
    return { d: Math.round((A2.charRect(g).left - A2.charRect(lem).left) * 10) / 10 };
  }, [T('B', 'lemma'), T('B', 'note-orig')]);
  await p.done();
  return { ok: !!r && Math.abs(r.d) <= 1, n: r ? 1 : 0, detail: r ? `text starts ${r.d}px from the lemma` : 'note, lemma or text not found' };
});

check('B-C1', 'B [iPhone 13]: two notes on the same line are read against each other on one screen', async () => {
  const bad = []; let n = 0;
  {
    const p = await open('iPhone 13', 'B', 'by=philoponus&note=phil-1&c=philoponus,simplicius');
    const r = await p.evaluate(([o, e, l]) => {
      const a = document.querySelector('[data-note-id="phil-1"]:not([data-test="bar"])'), b = document.querySelector('[data-note-id="simp-1"]:not([data-test="bar"])'); if (!A2.shown(a) || !A2.shown(b)) return null;
      const [up, lo] = A2.top(a) <= A2.top(b) ? [a, b] : [b, a];
      const t = A2.q1(o, lo) || A2.q1(e, lo) || A2.q1(l, lo); const r = t ? A2.charRect(t) : null;
      const first = r ? r.bottom + scrollY : A2.top(lo) + 80;
      scrollTo(0, A2.top(up) - 60); const sb = A2.stickyBottom();
      return { span: Math.round(first - A2.top(up)), room: innerHeight - sb };
    }, [T('B', 'note-orig'), T('B', 'note-en'), T('B', 'lemma')]);
    await p.done();
    if (!r) bad.push('phil-1 / simp-1 not both shown'); else { n++; if (r.span > r.room) bad.push(`phil-1 and the opening of simp-1 need ${r.span}px; the screen has ${r.room}`); }
  }
  {
    const p = await open('iPhone 13', 'B', 'by=philoponus&note=phil-2&c=philoponus,simplicius');
    const r = await p.evaluate(() => { const a = document.querySelector('[data-note-id="phil-2"]:not([data-test="bar"])'), b = document.querySelector('[data-note-id="simp-2"]:not([data-test="bar"])'); return A2.shown(a) && A2.shown(b) ? { d: Math.round(Math.abs(A2.top(a) - A2.top(b))), h: innerHeight } : null; });
    await p.done();
    if (!r) bad.push('phil-2 / simp-2 not both shown'); else { n++; if (r.d > r.h) bad.push(`Philoponus 22,17 and Simplicius 6,35 start ${r.d}px apart`); }
  }
  return { ok: n === 2 && !bad.length, n, detail: bad.join('; ') };
});

check('B-C2', 'B [iPhone 13]: picking a line answers "who comments on it" first, within 300px under the bar', async () => {
  const p = await open('iPhone 13', 'B', 'by=philoponus&note=phil-1');
  const ok1 = await act(p, pickSel('402a2'), 600);
  const chosen = ['Themistius', 'Philoponus', 'Simplicius'];
  const r = ok1 ? await p.evaluate(([s, leg]) => {
    let w = A2.q1(s); if (!w && leg) w = A2.q1(leg);
    if (!w) return null;
    const sb = A2.stickyBottom(), r = w.getBoundingClientRect();
    const firstNote = A2.q('[data-note-id]:not([data-test="bar"])').find(n => A2.top(n) > scrollY + sb);
    return { t: A2.text(w), off: Math.round(r.top - sb), beforeNotes: !firstNote || A2.top(firstNote) >= A2.top(w) };
  }, [T('B', 'who-list'), LEGACY ? `#g-${num('402a2')} .st` : null]) : null;
  await p.done();
  if (!r) return { ok: false, n: 0, detail: ok1 ? 'no who-list shown' : 'no line button for 402a2' };
  const miss = chosen.filter(c => !r.t.includes(c));
  return { ok: !miss.length && r.off >= -2 && r.off <= 300 && r.beforeNotes, n: 1, detail: `list ${r.off}px under the bars, ${r.beforeNotes ? 'before' : 'after'} note text; missing ${miss.join(', ') || 'none'}` };
});

check('B-C3', 'B [iPhone 13]: every chart bar label shows a range or citation, not a bare arrow (passages 1–4)', async () => {
  const bad = []; let n = 0;
  for (const k of [1, 2, 3, 4]) {
    const p = await open('iPhone 13', 'B', `p=${k}&c=themistius,philoponus,simplicius,aquinas&from=phil-1`);
    const r = await p.evaluate(() => A2.q('[data-test="bar-label"]').map(A2.text));
    n += r.length; r.filter(t => !/\d|¶/.test(t)).forEach(t => bad.push(`p${k} "${t}"`));
    await p.done();
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} labels; ` + short(bad, 5) };
});

check('B-C4', 'B desktop: "Who comments on 402a2" names what each note is on (first words of the lemma)', async () => {
  const p = await open('1440', 'B', 'by=philoponus&note=phil-1');
  const ok1 = await act(p, lineSel('402a2'), 500);
  const r = ok1 ? await p.evaluate(s => { const w = A2.q1(s); return w ? [...w.querySelectorAll('li')].map(l => (l.textContent || '').replace(/\s+/g, ' ').trim()) : null; }, T('B', 'who-list')) : null;
  await p.done();
  if (!r) return { ok: false, n: 0, detail: 'who-list not shown' };
  const ent = r.filter(t => /Philoponus|Simplicius/.test(t)), bad = ent.filter(t => !A2greek(t));
  return { ok: ent.length >= 2 && !bad.length, n: ent.length, detail: short(bad.map(t => `"${t.slice(0, 50)}"`), 3) };
});

check('B-C5', 'B desktop: notes in different columns that begin on the same line begin level; later lines sit below (phil-1 / simp-1, simp-2)', async () => {
  const p = await open('1440', 'B', 'by=philoponus&note=phil-1&c=philoponus,simplicius&open=philoponus,simplicius&len=full');
  const r = await p.evaluate(() => {
    const g = id => { const e = document.querySelector(`[data-note-id="${id}"]:not([data-test="bar"])`); return A2.shown(e) ? { t: A2.top(e), b: A2.top(e) + e.getBoundingClientRect().height } : null; };
    return { p1: g('phil-1'), p2: g('phil-2'), s1: g('simp-1'), s2: g('simp-2') };
  });
  await p.done();
  if (!r.p1 || !r.s1 || !r.s2 || !r.p2) return { ok: false, n: 0, detail: 'notes not all shown' };
  const level = Math.abs(r.p1.t - r.s1.t), rowEnd = Math.max(r.p1.b, r.p2.b, r.s1.b);
  return { ok: level <= 2 && r.s2.t >= rowEnd - 2, n: 4, detail: `phil-1 and simp-1 tops ${Math.round(level)}px apart; simp-2 starts ${Math.round(r.s2.t - rowEnd)}px below the end of the 402a1 notes` };
});

for (const dev of PHONES) check('B-F1', `B [${dev}]: no two controls overlap, and a tap on a control's centre reaches it (passages 1–4, Settings)`, async () => {
  const bad = new Set(); let n = 0;
  for (const st of ['p=1', 'p=2', 'p=3', 'p=4', 'settings']) {
    const p = await open(dev, 'B', (st === 'settings' ? '' : st + '&') + 'by=themistius&note=them-1-p1');
    if (st === 'settings') await act(p, '[data-test="settings"]', 400);
    const r = await p.evaluate(() => {
      const dlg = A2.q('[role=dialog], [aria-modal="true"]').pop();   // with a dialog open, only its controls can be tapped
      const cs = A2.controls().filter(c => !dlg || dlg.contains(c)), R = cs.map(c => { const r = c.getBoundingClientRect(); return { l: r.left, t: r.top + scrollY, r: r.right, b: r.bottom + scrollY }; }), out = [], covered = new Set();
      // a tap on the centre of each control: it must reach that control; one under a covering panel is left out of the overlap test
      cs.forEach(c => {
        c.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = c.getBoundingClientRect();
        const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); if (!hit || c.contains(hit)) return;
        const other = hit.closest(A2.CTRL);
        if (other && other !== c && !other.contains(c)) out.push(`tap on "${A2.name(c).slice(0, 14)}" lands on "${A2.name(other).slice(0, 14)}"`);
        else covered.add(c);
      });
      for (let i = 0; i < cs.length; i++) for (let j = i + 1; j < cs.length; j++) {
        if (covered.has(cs[i]) || covered.has(cs[j]) || cs[i].contains(cs[j]) || cs[j].contains(cs[i])) continue;
        const ox = Math.min(R[i].r, R[j].r) - Math.max(R[i].l, R[j].l), oy = Math.min(R[i].b, R[j].b) - Math.max(R[i].t, R[j].t);
        if (ox > 1 && oy > 1) out.push(`"${A2.name(cs[i]).slice(0, 14)}" x "${A2.name(cs[j]).slice(0, 14)}" overlap ${Math.round(ox)}x${Math.round(oy)}`);
      }
      return { n: cs.length, out };
    });
    n += r.n; r.out.forEach(x => bad.add(`${st}: ${x}`)); await p.done();
  }
  return { ok: n > 0 && !bad.size, n, detail: `${n} controls; ` + short([...bad], 4) };
});

check('B-F2', 'B desktop: arrow keys do not change passage while a control has focus', async () => {
  const p = await open('1440', 'B', 'by=philoponus&note=phil-1');
  const b = p.locator(cmSel('both')).filter({ visible: true }).first();
  if (!(await b.count())) { await p.done(); return { ok: false, n: 0, detail: 'no Notes "Both" control' }; }
  const before = await p.locator('[data-test="passage-label"]').first().textContent();
  await b.focus(); await p.keyboard.press('ArrowRight'); await p.waitForTimeout(400);
  const after = await p.locator('[data-test="passage-label"]').first().textContent().catch(() => '');
  await p.done();
  return { ok: before === after, n: 1, detail: `passage "${before.trim()}" → "${(after || '').trim()}"` };
});

check('B-F3', 'B: the Long notes control exists on both layouts or on neither', async () => {
  const d = await open('1440', 'B', 'by=philoponus&note=phil-1');
  let desk = await has(d, T('B', 'len'));
  if (!desk) { await act(d, T('B', 'settings'), 300); desk = await has(d, T('B', 'len')); }
  await d.done();
  const m = await open('iPhone 13', 'B', 'by=philoponus&note=phil-1');
  await act(m, '[data-test="settings"]', 300); const ph = await has(m, T('B', 'len')); await m.done();
  return { ok: (desk > 0) === (ph > 0), n: 2, detail: `desktop ${desk ? 'has' : 'lacks'} it; phone ${ph ? 'has' : 'lacks'} it` };
});

check('B-F4', 'B phone: open= either changes the phone page or is not written to the URL', async () => {
  const t = [], h = [];
  for (const o of ['simplicius', 'philoponus,simplicius,themistius']) {
    const p = await open('iPhone 13', 'B', `by=philoponus&note=phil-1&open=${o}`);
    t.push(await p.evaluate(() => document.body.innerText)); h.push(await hashOf(p)); await p.done();
  }
  const same = t[0] === t[1], written = h.some(x => /(^|[#&])open=/.test(x));
  return { ok: !same || !written, n: 2, detail: `pages ${same ? 'identical' : 'differ'}; open= ${written ? 'kept' : 'not kept'} in the URL` };
});

check('B-F5', 'B desktop: at most 20 Tab stops from the top to the first note', async () => {
  const p = await open('1440', 'B', 'by=philoponus&note=phil-1');
  let k = 0, inNote = false;
  for (; k < 60; k++) { await p.keyboard.press('Tab'); inNote = await p.evaluate(() => !!document.activeElement && !!document.activeElement.closest('[data-note-id]:not([data-test="bar"])')); if (inNote) break; }
  await p.done();
  return { ok: inNote && k + 1 <= 20, n: k + 1, detail: inNote ? `${k + 1} Tabs to reach the first note` : 'never reached a note in 60 Tabs' };
});

check('B-F6', 'B: one control per job (desktop: the ruler is not a second line picker, one toggle per commentator; phone: passage lines are not a second line picker)', async () => {
  const bad = []; let n = 0;
  const d = await open('1440', 'B', 'by=philoponus&note=phil-1');
  const r = await d.evaluate(([ru]) => {
    const rl = A2.q1(ru); const inRuler = rl ? A2.q(A2.CTRL + ', [tabindex]:not([tabindex="-1"])', rl).length : 0;
    const rows = A2.q('[data-test="column"]'); const per = rows.map(row => ({ by: row.dataset.by, k: A2.q('[aria-expanded]', row).length }));
    return { ruler: !!rl, inRuler, per };
  }, [T('B', 'ruler')]);
  await d.done();
  n += r.per.length + 1;
  if (r.inRuler) bad.push(`desktop ruler holds ${r.inRuler} controls`);
  r.per.filter(x => x.k > 1).forEach(x => bad.push(`${x.by}: ${x.k} toggles`));
  const m = await open('iPhone 13', 'B', 'by=philoponus&note=phil-1');
  const lines = await m.evaluate(s => { const ps = A2.q1(s); return ps ? A2.q('[role=button],button,[tabindex]:not([tabindex="-1"])', ps).filter(e => /\b402a\d+\b|^\d+$/.test(A2.name(e)) || e.dataset.line).length : 0; }, T('B', 'passage'));
  await m.done(); n++;
  if (lines) bad.push(`phone: ${lines} passage lines are buttons as well as the line row`);
  return { ok: !bad.length, n, detail: short(bad, 5) };
});

for (const dev of ['1440', 'iPhone 13']) check('B-F7', `B [${dev}]: controls labelled only by numbers have distinct names that say whose they are`, async () => {
  const bad = new Set(); let n = 0;
  for (const st of ['p=1', 'p=3', 'settings']) {
    const p = await open(dev, 'B', (st === 'settings' ? '' : st + '&') + 'by=themistius&note=them-1-p1');
    if (st === 'settings') await act(p, p._touch ? '[data-test="settings"]' : T('B', 'settings'), 300);
    const r = await p.evaluate(() => {
      const cs = A2.controls().filter(c => !/[A-Za-zͰ-Ͽἀ-῿]/.test(A2.text(c)) && /\d/.test(A2.text(c)));
      const names = cs.map(A2.name), out = [];
      cs.forEach((c, i) => { if (!/[A-Za-z]{3,}/.test(names[i])) out.push(`"${names[i]}" has no name`); else if (names.indexOf(names[i]) !== i) out.push(`"${names[i]}" twice`); });
      return { n: cs.length, out };
    });
    n += r.n; r.out.forEach(x => bad.add(`${st}: ${x}`)); await p.done();
  }
  return { ok: n > 0 && !bad.size, n, detail: `${n} number-only controls; ` + short([...bad], 4) };
});

check('B-F8', 'B desktop: one h1 naming the work and passage, and an h2 for the chart and each column', async () => {
  const p = await open('1440', 'B', 'by=philoponus&note=phil-1');
  const r = await p.evaluate(c => ({ h1: A2.q('h1').map(A2.text), h2: A2.q('h2').length, cols: A2.q(c).length, colH2: A2.q(c).filter(x => x.querySelector('h2')).length }), T('B', 'read-col'));
  await p.done();
  const ok = r.h1.length === 1 && /De anima/i.test(r.h1[0]) && /402a\d/.test(r.h1[0]) && r.cols > 0 && r.colH2 === r.cols && r.h2 >= r.cols + 1;
  return { ok, n: 1, detail: `h1: ${r.h1.map(x => '"' + x.slice(0, 40) + '"').join(', ') || 'none'}; h2 ${r.h2}; columns ${r.cols} (${r.colH2} with an h2)` };
});

check('B-F9', 'B: arriving from D, the note you came from starts just under the sticky bars (every note on iPhone 13 and 1440; five on SE, Pixel 7, 1024)', async () => {
  const bad = []; let n = 0;
  const sample = ['phil-1', 'them-1-p2', 'simp-3', 'phil-8', 'aq-2'];
  for (const dev of ['iPhone 13', '1440', 'iPhone SE', 'Pixel 7', '1024']) {
    const ids = ['iPhone 13', '1440'].includes(dev) ? UNITS.map(u => u.id) : sample;
    for (const id of ids) {
      const u = UNITS.find(x => x.id === id);
      const p = await open(dev, 'B', `by=${u.by}&note=${id}&cm=both&ar=both`);
      const r = await p.evaluate(i => { const e = document.querySelector(`[data-note-id="${i}"]:not([data-test="bar"])`); return A2.shown(e) ? { top: Math.round(e.getBoundingClientRect().top), sb: A2.stickyBottom() } : null; }, id);
      await p.done(); n++;
      if (!r) bad.push(`${dev} ${id}: not shown`);
      else if (r.top < r.sb - 4 || r.top > r.sb + 160) bad.push(`${dev} ${id}: top at ${r.top}px, bars end at ${r.sb}px`);
    }
  }
  return { ok: !bad.length, n, detail: `${n} arrivals; ` + short(bad, 5) };
});

check('B-F10', 'B [iPhone 13]: a reload keeps notes opened with "Read in full" and the note in view', async () => {
  const p = await open('iPhone 13', 'B', 'by=philoponus&note=phil-1');
  const id = await p.evaluate(() => { const n = A2.q('[data-note-id]:not([data-test="bar"])').find(x => A2.q('button', x).some(b => /read in full/i.test(A2.text(b)))); return n ? n.dataset.noteId : null; });
  if (!id) { await p.done(); return { ok: false, n: 0, detail: 'no note offers "Read in full"' }; }
  await act(p, `[data-note-id="${id}"]:not([data-test="bar"]) button:has-text("Read in full")`, 500);
  await p.evaluate(i => { const n = document.querySelector(`[data-note-id="${i}"]:not([data-test="bar"])`); scrollTo(0, A2.top(n) + 500); }, id); await p.waitForTimeout(400);
  const at = () => p.evaluate(i => { const sb = A2.stickyBottom(); const e = document.elementFromPoint(innerWidth / 2, sb + 20); const n = e && e.closest('[data-note-id]:not([data-test="bar"])'); const me = document.querySelector(`[data-note-id="${i}"]:not([data-test="bar"])`); return { at: n ? n.dataset.noteId : null, open: !!me && !A2.q('button', me).some(b => /read in full/i.test(A2.text(b))) }; }, id);
  const a = await at();
  await p.reload(); await p.waitForTimeout(800);
  const b = await at();
  await p.done();
  return { ok: a.open && b.open && a.at === b.at && !!a.at, n: 1, detail: `before reload: ${a.at} in view, ${id} ${a.open ? 'open' : 'short'}; after: ${b.at} in view, ${id} ${b.open ? 'open' : 'short'}` };
});

check('B-F11', 'B desktop: a picked line keeps the highlight while the pointer rests on a bar (402a10 picked, pointer on 402a11–12)', async () => {
  const p = await open('1440', 'B', 'by=philoponus&note=phil-8');
  const ok1 = await act(p, lineSel('402a10'), 500);
  await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(200);
  const bar = p.locator(barSel('phil-9')).filter({ visible: true }).first();
  if (!ok1 || !(await bar.count())) { await p.done(); return { ok: false, n: 0, detail: ok1 ? 'no bar for phil-9' : 'line 402a10 not found' }; }
  await bar.hover(); await p.waitForTimeout(400);
  const hl = await p.evaluate(leg => A2.q('[data-test="passage-line"]').filter(l => l.dataset.hl === 'true').map(l => l.dataset.line)
    .concat(leg ? A2.q('#psg .gl.on').map(l => { const n = +l.dataset.n, c = n % 2000 >= 1000 ? 'b' : 'a'; return Math.floor(n / 2000) + c + (n % 1000); }) : []), LEGACY);
  await p.done();
  return { ok: hl.length === 1 && hl[0] === '402a10', n: 1, detail: `with 402a10 picked and the pointer on 402a11–12, highlighted: ${hl.join(', ') || 'none'}` };
});

check('B-F12', 'B: Copy reference keeps every caution and repeats nothing (them-1-p1, simp-4)', async () => {
  const bad = []; let n = 0;
  for (const [by, id, tests] of [['themistius', 'them-1-p1', [[/to be checked/, 'the check flag'], [/402a1–22/, 'his paragraph\'s range'], [/part/i, 'the part'], [s => (s.match(/Heinze/g) || []).length === 1, 'Heinze once']]], ['simplicius', 'simp-4', [[/to be checked/, 'the check flag']]]]) {
    const p = await open('1440', 'B', `by=${by}&note=${id}`, { init: copyInit });
    const ok1 = await act(p, `[data-note-id="${id}"]:not([data-test="bar"]) :is(${T('B', 'copy-ref')})`, 300);
    const t = ok1 ? await p.evaluate(() => window.__copied) : null;
    await p.done();
    if (!t) { bad.push(`${id}: nothing copied`); continue; }
    n++; tests.forEach(([re, what]) => { if (!(typeof re === 'function' ? re(t) : re.test(t))) bad.push(`${id}: lacks ${what} ("${t}")`); });
  }
  return { ok: n === 2 && !bad.length, n, detail: short(bad, 4) };
});

for (const dev of ['iPhone 13', 'Pixel 7']) check('B-P4', `B [${dev}]: the Back button names where it goes`, async () => {
  const p = await open(dev, 'B', 'by=philoponus&note=phil-1');
  const t = await p.evaluate(() => A2.text(A2.q1('[data-test="back"]'))); await p.done();
  return { ok: /Philoponus/.test(t) && /21,8/.test(t), n: t ? 1 : 0, detail: `reads "${t}"` };
});

check('B-P1', 'B [iPhone 13]: the next passage is one tap from the middle of the page', async () => {
  const p = await open('iPhone 13', 'B', 'by=philoponus&note=phil-1');
  const before = await p.locator('[data-test="passage-label"]').first().textContent();
  await p.evaluate(() => scrollTo(0, document.documentElement.scrollHeight * 0.55)); await p.waitForTimeout(400);
  const r = await p.evaluate(s => { const b = A2.q(s).find(A2.inView); if (!b) return null; b.setAttribute('data-a2next', '1'); const rc = b.getBoundingClientRect(); return { w: rc.width, h: rc.height }; }, T('B', 'next-passage'));
  let after = before;
  if (r) { await p.locator('[data-a2next]').tap(); await p.waitForTimeout(500); after = await p.locator('[data-test="passage-label"]').first().textContent(); }
  await p.done();
  return { ok: !!r && r.w >= 44 && r.h >= 44 && after !== before, n: r ? 1 : 0, detail: r ? `control ${Math.round(r.w)}x${Math.round(r.h)}; passage "${before.trim()}" → "${after.trim()}"` : 'no next-passage control on screen mid-page' };
});

check('B-P2', 'B [iPhone 13]: passage 1 with three commentators, long notes shortened, is at most 3,500px tall', async () => {
  const p = await open('iPhone 13', 'B', 'by=philoponus&note=phil-1&len=short');
  const H = await p.evaluate(() => document.documentElement.scrollHeight); await p.done();
  return { ok: H <= 3500, n: 1, detail: `${H}px` };
});

for (const dev of PHONES) check('B-P3', `B [${dev}]: no text under 12.5px, none in the chart under 13px (passage 1, passage 3, Settings)`, async () => {
  const a = await smallType('B', dev, 'by=philoponus&note=phil-1', null, 13);
  const b = await smallType('B', dev, 'p=3&by=themistius&note=them-1-p1', null, 13);
  const c = await smallType('B', dev, 'by=philoponus&note=phil-1', p => act(p, '[data-test="settings"]', 300), 13);
  const small = [...new Set(a.small.concat(b.small, c.small))];
  return { ok: !small.length, n: a.n + b.n + c.n, detail: `${a.n + b.n + c.n} text nodes; ` + short(small, 6) };
});

check('B-P5', 'B [iPhone 13]: after a bar takes you to a note, one tap brings back the chart', async () => {
  const p = await open('iPhone 13', 'B', 'by=philoponus&note=phil-1');
  const ok1 = await act(p, barSel('simp-2'), 600);
  const r = ok1 ? await p.evaluate(s => { const b = A2.q(s).find(A2.inView); if (!b) return false; b.setAttribute('data-a2chart', '1'); return true; }, '[data-test="to-chart"]') : false;
  let top = null;
  if (r) { await p.locator('[data-a2chart]').tap(); await p.waitForTimeout(500); top = await p.evaluate(s => { const c = A2.q1(s); return c ? Math.round(c.getBoundingClientRect().top) : null; }, T('B', 'chart')); }
  await p.done();
  return { ok: r && top != null && top >= 0 && top < 400, n: ok1 ? 1 : 0, detail: !ok1 ? 'no bar for simp-2' : !r ? 'no to-chart control on screen after the jump' : `chart top at ${top}px after one tap` };
});

check('B-U1', 'B desktop: every column ends with an end mark', async () => {
  const p = await open('1440', 'B', 'by=philoponus&note=phil-1&c=themistius,philoponus,simplicius&open=themistius,philoponus,simplicius');
  const r = await p.evaluate(s => A2.q(s).map(c => { const e = A2.q('[data-test="col-end"]', c).pop(); return { by: c.dataset.by || c.getAttribute('aria-label'), ok: !!e && /no more|end/i.test(A2.text(e)) }; }), T('B', 'read-col'));
  await p.done();
  const bad = r.filter(x => !x.ok).map(x => x.by);
  return { ok: r.length > 0 && !bad.length, n: r.length, detail: `${r.length} columns; without an end mark: ${bad.join(', ') || 'none'}` };
});

check('B-U3', 'B [iPhone SE]: lemma-only bars are filled, so the chart\'s column rules do not cross their labels (passage 4)', async () => {
  const p = await open('iPhone SE', 'B', 'p=4&by=philoponus&note=phil-8');
  const r = await p.evaluate(([st, leg]) => {
    const bars = A2.q('[data-test="bar"]').map(b => ({ b, id: b.dataset.noteId })).concat(leg ? A2.q('[data-bar]').map(b => ({ b, id: b.dataset.bar })) : []);
    const lo = bars.filter(x => st[x.id] === 'lemma-only');
    return { n: lo.length, bad: lo.filter(x => { const c = A2.col(getComputedStyle(x.b).backgroundColor); return !c || c.a < 0.99; }).map(x => x.id) };
  }, [STATUS, LEGACY]);
  await p.done();
  return { ok: r.n > 0 && !r.bad.length, n: r.n, detail: `${r.n} lemma-only bars; transparent: ${r.bad.join(', ') || 'none'}` };
});

check('B-U4', 'B [iPhone 13]: chart names do not clip before the fonts load (fonts blocked)', async () => {
  const p = await open('iPhone 13', 'B', 'by=philoponus&note=phil-1', { blockFonts: true, wait: 600 });
  const r = await p.evaluate(s => { const els = A2.q(s); return { n: els.length, bad: els.filter(e => [e, ...e.querySelectorAll('*')].some(x => x.scrollWidth > x.clientWidth + 1) || (e.parentElement && e.parentElement.scrollWidth > e.parentElement.clientWidth + 1)).map(A2.text), sw: document.documentElement.scrollWidth > innerWidth }; }, T('B', 'chart-name'));
  await p.done();
  return { ok: r.n > 0 && !r.bad.length && !r.sw, n: r.n, detail: `${r.n} names; clipped: ${r.bad.join(', ') || 'none'}${r.sw ? '; page scrolls sideways' : ''}` };
});

check('B-U5', 'B: the line under the chart is a list, one entry a line (1440 and iPhone 13)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'B', 'by=philoponus&note=phil-1');
    const r = await p.evaluate(s => { const f = A2.q1(s); if (!f) return null; const li = A2.q('li', f); return { li: li.length, tops: new Set(li.map(x => Math.round(A2.top(x)))).size }; }, T('B', 'chart-foot'));
    await p.done();
    if (!r) { bad.push(`${dev}: nothing under the chart`); continue; }
    n++; if (r.li < 2 || r.tops !== r.li) bad.push(`${dev}: ${r.li} list entries on ${r.tops} lines`);
  }
  return { ok: n === 2 && !bad.length, n, detail: bad.join('; ') };
});

check('B-U6', 'B: punctuation after an inline button sits at normal spacing (passages 1–4, Settings; 1440 and iPhone 13)', async () => {
  const bad = new Set(); let n = 0;
  for (const dev of ['1440', 'iPhone 13']) for (const st of ['p=1', 'p=3', 'settings']) {
    const p = await open(dev, 'B', (st === 'settings' ? '' : st + '&') + 'by=themistius&note=them-1-p1');
    if (st === 'settings') await act(p, p._touch ? '[data-test="settings"]' : T('B', 'settings'), 300);
    const r = await p.evaluate(() => {
      const out = []; let n = 0; const rg = document.createRange();
      for (const c of A2.controls()) {
        const t = c.nextSibling; if (!t || t.nodeType !== 3) continue;
        const m = /^(\s*)([.,;:·])/.exec(t.data); if (!m) continue;
        const last = A2.charRect(c, true); if (!last) continue;
        rg.setStart(t, m[1].length); rg.setEnd(t, m[1].length + 1); const pr = rg.getClientRects()[0]; if (!pr || Math.abs(pr.top - last.top) > last.height) continue;
        let sp = 0; if (m[1].length) { rg.setStart(t, 0); rg.setEnd(t, m[1].length); const s = rg.getClientRects()[0]; sp = s ? s.width : 0; }
        n++; const gap = pr.left - last.right - sp;
        if (gap > 2.5) out.push(`"${A2.text(c).slice(0, 12)}${m[1]}${m[2]}" ${gap.toFixed(1)}px extra`);
      }
      return { n, out };
    });
    n += r.n; r.out.forEach(x => bad.add(`${dev} ${st}: ${x}`)); await p.done();
  }
  return { ok: n > 0 && !bad.size, n, detail: `${n} buttons followed by punctuation; ` + short([...bad], 4) };
});

check('B-U7', 'B: disabled controls reach 3:1, or are hidden (Previous on passage 1, ↑ in Settings)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'B', 'p=1&by=philoponus&note=phil-1');
    await act(p, p._touch ? '[data-test="settings"]' : T('B', 'settings'), 300);
    const r = await p.evaluate(() => A2.controls().filter(c => c.disabled || c.getAttribute('aria-disabled') === 'true').map(c => { const cs = getComputedStyle(c); return { t: A2.name(c).slice(0, 20), k: A2.ratio(A2.col(cs.color), A2.bg(c)) }; }));
    n += r.length; r.filter(x => x.k < 3).forEach(x => bad.push(`${dev} "${x.t}" ${x.k.toFixed(2)}:1`));
    await p.done();
  }
  return { ok: !bad.length, n, detail: `${n} disabled controls shown; ` + short([...new Set(bad)], 4) };
});

check('B-U9', 'B [iPhone 13]: the current-note rule sits inside the 16px gutter, not at the screen edge', async () => {
  const p = await open('iPhone 13', 'B', 'by=philoponus&note=phil-1');
  const r = await p.evaluate(s => { const e = A2.q1(s); return e ? Math.round(e.getBoundingClientRect().left) : null; }, curSel);
  await p.done();
  return { ok: r != null && r >= 6 && r <= 16, n: r == null ? 0 : 1, detail: r == null ? 'no current note marked' : `current note's left edge at ${r}px` };
});

check('B-H1', 'B: the chart tells "nothing held here" from silence (passage 4: Simplicius and Aquinas; key gives held ranges)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'B', 'p=4&c=themistius,philoponus,simplicius,aquinas&by=philoponus&note=phil-8');
    const r = await p.evaluate(() => ['simplicius', 'aquinas'].map(by => { const row = A2.q1(`[data-test="column"][data-by="${by}"]`); return { by, t: row ? A2.text(row) : null }; }));
    r.forEach(x => { if (x.t == null) bad.push(`${dev} ${x.by}: no chart row`); else { n++; if (/none listed|\bnone\b|no note listed/i.test(x.t) || !/not held/i.test(x.t)) bad.push(`${dev} ${x.by}: "${x.t.slice(0, 50)}"`); } });
    if (dev === '1440') { const k = await p.evaluate(s => A2.q(s).map(A2.text).join(' '), T('B', 'chart-key')); if (!/402a1–7/.test(k)) bad.push('key does not give Simplicius\'s held range 402a1–7'); }
    await p.done();
  }
  return { ok: n === 4 && !bad.length, n, detail: short(bad, 5) };
});

check('B-H3', 'B: reported readers are listed under the chart only on the passage where they are reported, and in Settings', async () => {
  const bad = []; let n = 0;
  for (const k of [1, 2, 3, 4]) {
    const p = await open('1440', 'B', `p=${k}&by=philoponus&note=phil-1`);
    const t = await p.evaluate(s => A2.text(A2.q1(s)), T('B', 'chart')); n++;
    if ((k === 1) !== /Alexander/.test(t)) bad.push(`passage ${k}: Alexander ${/Alexander/.test(t) ? 'listed' : 'missing'}`);
    if (k === 4) { await act(p, T('B', 'settings'), 300); if (!/Alexander/.test(await p.evaluate(() => document.body.innerText))) bad.push('not in Settings'); }
    await p.done();
  }
  return { ok: !bad.length, n, detail: bad.join('; ') };
});

check('B-H4', 'B: Themistius\'s parts are called the editors\' division, not "this reader\'s"', async () => {
  const p = await open('1440', 'B', 'by=themistius&note=them-1-p1');
  const t = await p.evaluate(() => document.body.innerText); await p.done();
  const ok = /division/i.test(t) && /(division (into parts )?is ours|editors?['’]? division)/i.test(t) && !/this reader/i.test(t);
  return { ok, n: 1, detail: /this reader/i.test(t) ? 'says "this reader\'s division"' : '' };
});

check('B-H5', 'B: a fifth live commentator fits (test data: chart, Settings, columns at 390, 1024, 1440)', async () => {
  const root = variant('five', FIVE);
  const bad = []; let n = 0;
  for (const dev of ['iPhone 13', '1024', '1440']) {
    const p = await open(dev, 'B', 'p=1&c=themistius,philoponus,simplicius,testfive,aquinas&open=themistius,philoponus,simplicius,testfive,aquinas&from=phil-1', { root });
    const r = await p.evaluate(([nm, col]) => ({ sw: document.documentElement.scrollWidth > innerWidth, row: !!A2.q1('[data-test="column"][data-by="testfive"]') || A2.q(nm).some(e => /Testfive/i.test(A2.text(e))), clip: A2.q(nm).filter(e => e.scrollWidth > e.clientWidth + 1).map(A2.text), tops: new Set(A2.q(col).map(c => Math.round(A2.top(c) / 4))).size }), [T('B', 'chart-name'), T('B', 'read-col')]);
    n++;
    if (p._errs.length) bad.push(`${dev}: script error ${p._errs[0]}`);
    if (r.sw) bad.push(`${dev}: sideways scroll`);
    if (!r.row) bad.push(`${dev}: no chart row for Testfive`);
    if (r.clip.length) bad.push(`${dev}: clipped ${r.clip.join(', ')}`);
    if (r.tops > 1) bad.push(`${dev}: columns wrap onto ${r.tops} rows`);
    await act(p, p._touch ? '[data-test="settings"]' : T('B', 'settings'), 300);
    if (!/testfive/i.test(await p.evaluate(() => document.body.innerText))) bad.push(`${dev}: Testfive not in Settings`);
    await p.done();
  }
  return { ok: n === 3 && !bad.length, n, detail: short(bad, 6) };
});

check('B-H6', 'B: bars of lemma-only notes are dashed, also when they run in from another passage (passage 3)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'B', 'p=3&c=themistius,philoponus,simplicius,aquinas&by=philoponus&note=phil-1');
    const r = await p.evaluate(([st, leg]) => {
      const bars = A2.q('[data-test="bar"]').map(b => ({ b, id: b.dataset.noteId })).concat(leg ? A2.q('[data-bar]').map(b => ({ b, id: b.dataset.bar })) : []);
      return bars.filter(x => st[x.id] === 'lemma-only').map(x => ({ id: x.id, s: getComputedStyle(x.b).borderTopStyle }));
    }, [STATUS, LEGACY]);
    n += r.length; r.filter(x => x.s !== 'dashed').forEach(x => bad.push(`${dev} ${x.id} ${x.s}`));
    await p.done();
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} lemma-only bars; not dashed: ` + short(bad, 4) };
});

check('B-H7', 'B: lemma words that differ from the text are marked; elision alone is not', async () => {
  const bad = []; let n = 0;
  for (const [id, want] of [['phil-6', 1], ['phil-10', 1], ['simp-3', 1], ['phil-8', 1], ['phil-1', 0], ['simp-2', 0]]) {
    const u = UNITS.find(x => x.id === id);
    const p = await open('1440', 'B', `by=${u.by}&note=${id}&len=full`);
    const k = await p.evaluate(i => { const e = document.querySelector(`[data-note-id="${i}"]:not([data-test="bar"])`); return A2.shown(e) ? A2.q('[data-test="lemma-variant"]', e).length : null; }, id);
    await p.done();
    if (k == null) { bad.push(`${id}: note not shown`); continue; }
    n++; if (want ? k < 1 : k > 0) bad.push(`${id}: ${k} words marked`);
  }
  return { ok: n === 6 && !bad.length, n, detail: bad.join('; ') };
});

check('B-H8', 'B: a reported reader is "reported by Philoponus 21,8 … who cites Plutarch" wherever he is listed (chart, Settings)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'B', 'p=1&by=philoponus&note=phil-1');
    await act(p, p._touch ? '[data-test="settings"]' : T('B', 'settings'), 300);
    const r = await p.evaluate(() => { const out = new Set(); A2.texts().forEach(({ e }) => { const b = e.closest('li,p') || e; const t = A2.text(b); if (/Alexander/.test(t) && /Plutarch/.test(t)) out.add(t); }); return [...out]; });
    n += r.length; r.filter(t => !/Philoponus,? 21,8/.test(t) || !/cites Plutarch/.test(t)).forEach(t => bad.push(`${dev} "${t.slice(0, 70)}"`));
    await p.done();
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} entries; ` + short(bad, 3) };
});

check('B-B2', 'B: no dead CSS (every class in the stylesheet is used by the page)', async () => {
  const s = fs.readFileSync(path.join(HILL, round, 'B', 'index.html'), 'utf8');
  const css = (s.match(/<style[^>]*>([\s\S]*?)<\/style>/g) || []).join('\n').replace(/\/\*[\s\S]*?\*\//g, '');
  const rest = s.replace(/<style[^>]*>[\s\S]*?<\/style>/g, '');
  const sels = css.replace(/\{[^{}]*\}/g, '\n').replace(/@media[^{]*\{/g, '');
  const classes = [...new Set((sels.match(/\.[A-Za-z][\w-]*/g) || []).map(c => c.slice(1)))];
  const dead = classes.filter(c => !new RegExp(`[\\s"'\`.]${c.replace(/-/g, '\\-')}(?![\\w-])`).test(rest));
  return { ok: classes.length > 0 && !dead.length, n: classes.length, detail: `${classes.length} classes; unused: ${dead.join(', ') || 'none'}` };
});

check('B-X1', 'B desktop: explanations said once (division at most once, no paraphrase notice in notes, short meta, one-line key)', async () => {
  const p = await open('1440', 'B', 'by=themistius&note=them-1-p1&c=themistius,philoponus,simplicius&open=themistius,philoponus');
  const r = await p.evaluate(([rd, mt, ky]) => {
    const body = document.body.innerText, read = A2.text(A2.q1(rd));
    const keys = A2.q(ky);
    return { div: (body.match(/division/gi) || []).length, para: /no lemma|division/i.test(read), meta: A2.q(mt).some(m => /the full note runs/i.test(A2.text(m))), keys: keys.length, keyLines: keys.map(k => Math.round(A2.lines(k) * 10) / 10) };
  }, [T('B', 'reading'), T('B', 'note-meta'), T('B', 'chart-key')]);
  await p.done();
  const bad = [];
  if (r.div > 1) bad.push(`"division" ${r.div} times`);
  if (r.para) bad.push('the paraphrase notice is repeated in the notes');
  if (r.meta) bad.push('meta says "the full note runs"');
  if (r.keys !== 1 || r.keyLines[0] > 1.3) bad.push(`key: ${r.keys} blocks, ${r.keyLines.join(', ')} lines`);
  return { ok: !bad.length, n: 1, detail: bad.join('; ') };
});

check('B-X2', 'B: the key holds symbols only, no "pick a line" instruction', async () => {
  const p = await open('1440', 'B', 'by=philoponus&note=phil-1');
  const t = await p.evaluate(() => document.body.innerText); await p.done();
  return { ok: !/pick a line/i.test(t) && /\S/.test(t), n: 1, detail: /pick a line/i.test(t) ? 'the instruction is there' : '' };
});

/* =====================================================================
   Added r8: points withheld on r7 (critique-13, critique-14)
   ===================================================================== */
const RANGE = {};
data.notes.forEach(n => { if (n.parts) n.parts.forEach((pt, k) => { RANGE[`${n.id}-p${k + 1}`] = [num(pt.from), num(pt.to)]; }); else RANGE[n.id] = [num(n.from), num(n.to)]; });
const LIVEIDS = data.commentators.filter(c => !c.lost).map(c => c.id);
const LATER = Object.fromEntries(data.commentators.map(c => [c.id, !!c.later]));
const sigOf = cs => `${cs.textDecorationLine}|${cs.textDecorationStyle}|${cs.textDecorationColor}`;

for (const pg of ['D', 'B']) check(pg === 'D' ? 'D-U8' : 'B-U11', `${pg}: Bekker numbers keep a lowercase column letter, also inside uppercase labels (added r8)`, async () => {
  const states = pg === 'D'
    ? [['1440', 'by=philoponus&note=phil-1', null], ['iPhone 13', 'by=philoponus&note=phil-1', null],
       ['iPhone 13', 'by=philoponus&note=phil-1', p => act(p, `[data-test="quote-ref"][data-ref="402a10"]`, 500)],
       ['iPhone 13', 'by=philoponus&note=phil-1', p => act(p, T('D', 'lens-open'), 500)]]
    : [1, 2, 3, 4].flatMap(k => [['1440', `p=${k}&by=philoponus&note=phil-1`, null], ['iPhone 13', `p=${k}&by=philoponus&note=phil-1`, null]])
        .concat([['iPhone 13', 'by=philoponus&note=phil-1', p => act(p, '[data-test="settings"]', 300)]]);
  const bad = new Set(); let n = 0;
  for (const [dev, hash, before] of states) {
    const p = await open(dev, pg, hash); if (before) await before(p);
    const t = await p.evaluate(() => document.body.innerText); await p.done();
    const all = t.match(/\b\d{3}[abAB]\d+/g) || []; n += all.length;
    all.filter(x => /[AB]/.test(x)).forEach(x => { const i = t.indexOf(x); bad.add(`${dev} "${t.slice(Math.max(0, i - 20), i + x.length + 4).replace(/\s+/g, ' ')}"`); });
  }
  return { ok: n > 0 && !bad.size, n, detail: `${n} Bekker numbers; in capitals: ` + short([...bad], 4) };
});

check('D-U9', 'D: the red dotted underline has one meaning (quoted words); no lens button or other strip word wears it (added r8)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', '1024']) {
    const p = await open(dev, 'D', 'by=philoponus&note=phil-1');
    if (!(await act(p, `[data-test="quote-ref"][data-ref="402a10"]`, 500))) { bad.push(`${dev}: no 402a10 tag`); await p.done(); continue; }
    const r = await p.evaluate(([st, ql]) => {
      const sig = e => { const cs = getComputedStyle(e); return /underline/.test(cs.textDecorationLine) ? `${cs.textDecorationStyle}|${cs.textDecorationColor}` : null; };
      const q = A2.q('[data-test="quoted-span"]').flatMap(e => [e, ...e.querySelectorAll('*')]).map(sig).find(Boolean);
      if (!q) return null;
      const strip = A2.q1(st), out = []; let n = 0;
      for (const e of A2.q('*', strip || document.body)) {
        const s = sig(e); if (!s) continue; n++;
        if (s === q && !e.closest(ql) && !e.closest('[data-test="quoted-span"]')) out.push(`"${A2.text(e).slice(0, 16)}" (${e.tagName.toLowerCase()})`);
      }
      A2.controls().forEach(c => { if (sig(c) === q && !c.closest(ql)) out.push(`control "${A2.text(c).slice(0, 16)}"`); });
      return { q, n, out: [...new Set(out)] };
    }, [T('D', 'strip'), '[data-test="quoted-line"]']);
    await p.done();
    if (!r) { bad.push(`${dev}: no marked quoted words`); continue; }
    n += r.n + 1; r.out.forEach(x => bad.push(`${dev}: ${x} wears the quotation mark (${r.q})`));
  }
  return { ok: n > 0 && !bad.length, n, detail: short(bad, 4) };
});

check('D-P5', 'D phone: every control in every sheet and panel state is at least 44x44 (lens on each word, quoted line, contents, commentators, text) (tightened r8)', async () => {
  const bad = new Set(); let n = 0, seen = 0;
  const states = [['lens εἴδησις', wordSel('εἴδησις'), T('D', 'lens')], ['lens ἀκρίβεια', wordSel('ἀκρίβεια'), T('D', 'lens')], ['lens ἱστορία', wordSel('ἱστορία'), T('D', 'lens')],
    ['quoted line', `[data-test="quote-ref"][data-ref="402a10"]`, T('D', 'sheet')], ['contents', T('D', 'contents-button'), T('D', 'sheet')],
    ['commentators', '[data-test="commentators"]', T('D', 'sheet')], ['text', T('D', 'text-button'), T('D', 'sheet')]];
  for (const dev of PHONES) for (const [name, opener, box] of states) {
    const p = await open(dev, 'D', 'by=philoponus&note=phil-1');
    if (!(await act(p, opener, 500))) { bad.add(`${dev} ${name}: opener not found`); await p.done(); continue; }
    const r = await p.evaluate(b => { const c = A2.q1(b); if (!c) return null; const cs = A2.controls(c); return { n: cs.length, small: cs.map(e => { const r = e.getBoundingClientRect(); return r.width < 44 || r.height < 44 ? `"${A2.name(e).slice(0, 18)}" ${Math.round(r.width)}x${Math.round(r.height)}` : null; }).filter(Boolean) }; }, box);
    await p.done();
    if (!r) { bad.add(`${dev} ${name}: nothing open`); continue; }
    seen++; n += r.n; r.small.forEach(s => bad.add(`${dev} ${name}: ${s}`));
  }
  return { ok: seen === 21 && !bad.size, n, detail: `${seen} states, ${n} controls; ` + short([...bad], 4) };
});

check('B-F5', 'B desktop: the chart bars are reachable and usable by keyboard (Tab reaches a bar, an arrow key moves to another, Enter goes to its note) (tightened r8)', async () => {
  const p = await open('1440', 'B', 'by=philoponus&note=phil-1');
  let k = 0, onBar = false;
  for (; k < 40 && !onBar; k++) { await p.keyboard.press('Tab'); onBar = await p.evaluate(() => !!document.activeElement && document.activeElement.matches('[data-test="bar"]')); }
  if (!onBar) { await p.done(); return { ok: false, n: 1, detail: 'no bar reached in 40 Tabs' }; }
  const a = await p.evaluate(() => document.activeElement.dataset.noteId);
  let b = a;
  for (const key of ['ArrowRight', 'ArrowDown']) { if (b !== a) break; await p.keyboard.press(key); await p.waitForTimeout(150); b = await p.evaluate(() => document.activeElement && document.activeElement.matches('[data-test="bar"]') ? document.activeElement.dataset.noteId : null); }
  await p.keyboard.press('Enter'); await p.waitForTimeout(600);
  const c = await p.evaluate(() => { const e = document.activeElement; const n = e && e.closest('[data-note-id]:not([data-test="bar"])'); return n ? n.dataset.noteId : (e ? e.tagName : 'none'); });
  await p.done();
  const ok = !!b && b !== a && c === b;
  return { ok, n: 1, detail: `first bar after ${k} Tabs (${a}); arrow moved to ${b || 'nothing'}; Enter put focus in ${c}` };
});

check('B-R3', 'B: all text reaches 4.5:1 on arrival from a lemma-only note, the current bar included (phil-8; 1440 and iPhone 13) (tightened r8)', async () => {
  const bad = new Set(); let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'B', 'by=philoponus&note=phil-8&cm=both&ar=both');
    const r = await p.evaluate(() => {
      const bad = []; let n = 0;
      for (const { e } of A2.texts()) {
        if (e.closest(':disabled,[aria-disabled="true"]')) continue;
        n++; const cs = getComputedStyle(e), fs = parseFloat(cs.fontSize), big = fs >= 24 || (fs >= 18.66 && +cs.fontWeight >= 700);
        const k = A2.ratio(A2.col(cs.color), A2.bg(e));
        if (k < (big ? 3 : 4.5)) bad.push(`"${A2.text(e).slice(0, 16)}" ${cs.color} ${k.toFixed(2)}:1`);
      }
      return { n, bad };
    });
    n += r.n; r.bad.forEach(b => bad.add(`${dev} ${b}`)); await p.done();
  }
  return { ok: n > 0 && !bad.size, n, detail: `${n} text nodes; ` + short([...bad], 5) };
});

check('B-C3', 'B: every bar label shows its range in readable ink, also the current bar on arrival from a lemma-only note (phil-8, aq-2; 1440 and iPhone 13) (tightened r8)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone 13']) for (const [by, id] of [['philoponus', 'phil-8'], ['aquinas', 'aq-2']]) {
    const p = await open(dev, 'B', `by=${by}&note=${id}&cm=both&ar=both&c=themistius,philoponus,simplicius,aquinas`);
    const r = await p.evaluate(() => A2.q('[data-test="bar-label"]').map(l => {
      const ok = A2.texts(l).some(({ n, e }) => /\d/.test(n.data) && A2.ratio(A2.col(getComputedStyle(e).color), A2.bg(e)) >= 3);
      return { t: A2.text(l), ok, bar: (l.closest('[data-note-id]') || {}).dataset ? l.closest('[data-note-id]').dataset.noteId : '' };
    }));
    n += r.length; r.filter(x => !x.ok).forEach(x => bad.push(`${dev} ${id}: bar ${x.bar} "${x.t}"`));
    await p.done();
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} labels; no readable range: ` + short(bad, 4) };
});

check('B-U12', 'B: on arrival from each lemma-only note the current bar shows its range, all its text at 4.5:1 (1440 and iPhone 13) (added r8)', async () => {
  const bad = []; let n = 0;
  const ids = UNITS.filter(u => u.status === 'lemma-only').map(u => u.id);
  for (const dev of ['1440', 'iPhone 13']) for (const id of ids) {
    const u = UNITS.find(x => x.id === id);
    const p = await open(dev, 'B', `by=${u.by}&note=${id}&cm=both&ar=both`);
    const r = await p.evaluate(i => {
      const b = A2.q(`[data-test="bar"][data-note-id="${i}"]`)[0]; if (!b) return null;
      const t = A2.texts(b); const low = t.filter(({ e }) => A2.ratio(A2.col(getComputedStyle(e).color), A2.bg(e)) < 4.5).map(({ n }) => n.data.trim());
      return { digit: t.some(({ n }) => /\d/.test(n.data)), low };
    }, id);
    await p.done();
    if (!r) { bad.push(`${dev} ${id}: no bar`); continue; }
    n++; if (!r.digit || r.low.length) bad.push(`${dev} ${id}: ${r.digit ? '' : 'no range; '}faint: ${r.low.join(' ') || 'none'}`);
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} current bars; ` + short(bad, 4) };
});

check('B-U13', 'B: "Read in full" does not cut through a line of text (phones; 1440 with First lines) (added r8)', async () => {
  const bad = new Set(); let n = 0;
  for (const dev of [...PHONES, '1440']) {
    const p = await open(dev, 'B', 'by=philoponus&note=phil-1&cm=both&ar=both&len=short');
    const r = await p.evaluate(() => {
      const out = []; let n = 0; const rg = document.createRange();
      // the label "Read in full" may be the whole button or a part of it; measure against the label's own box (r9: the check used to skip all text inside the button)
      for (const b0 of A2.q('button').filter(b => /in full/i.test(A2.text(b) + ' ' + (b.getAttribute('aria-label') || '')))) {
        const note = b0.closest('[data-note-id]'); if (!note) continue;
        const lab = [b0, ...b0.querySelectorAll('*')].filter(e => /^\s*read in full\s*$/i.test(e.textContent || '')).pop() || b0; const b = lab;
        const br = b.getBoundingClientRect();
        const w = document.createTreeWalker(note, NodeFilter.SHOW_TEXT); let t, cut = '';
        while ((t = w.nextNode()) && !cut) {
          if (b.contains(t) || !t.data.trim()) continue; n++;
          for (let i = 0; i < t.length; i++) {
            if (!t.data[i].trim()) continue; rg.setStart(t, i); rg.setEnd(t, i + 1); const c = rg.getClientRects()[0]; if (!c || !c.width) continue;
            if (c.left < br.right && c.right > br.left && c.top < br.top - 0.5 && c.bottom > br.top + 0.5) { cut = t.data.slice(Math.max(0, i - 8), i + 8).trim(); break; }
          }
        }
        if (cut) out.push(`${note.dataset.noteId}: button top cuts "${cut}"`);
      }
      return { n, out };
    });
    n += r.n; r.out.forEach(x => bad.add(`${dev} ${x}`)); await p.done();
  }
  return { ok: n > 0 && !bad.size, n, detail: `${n} text runs beside "Read in full" labels; ` + short([...bad], 4) };
});

check('B-P8', 'B phone: with Notes in English, each shortened note shows at least two whole lines of English (simp-2, phil-1) (added r8)', async () => {
  const bad = new Set(); let n = 0;
  for (const dev of PHONES) for (const [by, id] of [['simplicius', 'simp-2'], ['philoponus', 'phil-1']]) {
    const p = await open(dev, 'B', `by=${by}&note=${id}&cm=en&ar=gr&len=short`);
    const r = await p.evaluate(en => {
      const out = []; let n = 0;
      for (const b of A2.q('button').filter(b => /read in full/i.test(A2.text(b)))) {
        const note = b.closest('[data-note-id]'); if (!note) continue;
        const ps = [...note.querySelectorAll(en)]; if (!ps.length) continue; n++;
        let clip = ps[0].parentElement; while (clip && clip !== note && getComputedStyle(clip).overflow === 'visible') clip = clip.parentElement;
        const cb = (clip || note).getBoundingClientRect(), lines = new Map(), rg = document.createRange();
        ps.forEach(pp => { const w = document.createTreeWalker(pp, NodeFilter.SHOW_TEXT); let t; while ((t = w.nextNode())) for (let i = 0; i < t.length; i++) { if (!t.data[i].trim()) continue; rg.setStart(t, i); rg.setEnd(t, i + 1); const c = rg.getClientRects()[0]; if (!c || !c.width) continue; const k = Math.round(c.top); const L = lines.get(k) || { t: c.top, b: c.bottom }; L.b = Math.max(L.b, c.bottom); lines.set(k, L); } });
        const whole = [...lines.values()].filter(L => L.t >= cb.top - 1 && L.b <= cb.bottom + 0.5).length;
        if (whole < 2) out.push(`${note.dataset.noteId}: ${whole} whole English line${whole === 1 ? '' : 's'}`);
      }
      return { n, out };
    }, T('B', 'note-en'));
    n += r.n; r.out.forEach(x => bad.add(`${dev} ${x}`)); await p.done();
  }
  return { ok: n > 0 && !bad.size, n, detail: `${n} shortened notes; ` + short([...bad], 4) };
});

check('B-P9', 'B phone: no Bekker number in the passage runs into the Greek (passages 1–4) (added r8)', async () => {
  const bad = new Set(); let n = 0;
  for (const dev of PHONES) for (const k of [1, 2, 3, 4]) {
    const p = await open(dev, 'B', `p=${k}&by=philoponus&note=phil-1&ar=gr`);
    const r = await p.evaluate(() => {
      const out = []; let n = 0; const rg = document.createRange();
      for (const l of A2.q('[data-test="passage-line"]')) {
        const ts = A2.texts(l); const nt = ts.find(({ n }) => /\d/.test(n.data)), gt = ts.find(({ n }) => A2.greek(n.data)); if (!nt || !gt) continue;
        rg.selectNodeContents(nt.n); const a = rg.getBoundingClientRect(); const g = A2.charRect(gt.e);
        if (!g) continue; n++;
        if (a.bottom > g.top && a.top < g.bottom && g.left - a.right < 2) out.push(`${l.dataset.line}: gap ${(g.left - a.right).toFixed(1)}px`);
      }
      return { n, out };
    });
    n += r.n; r.out.forEach(x => bad.add(`${dev} p${k} ${x}`)); await p.done();
  }
  return { ok: n > 0 && !bad.size, n, detail: `${n} lines; ` + short([...bad], 5) };
});

check('B-F13', 'B: focus is never left on the page body after Escape in Settings, a line pick or Next passage by keyboard (added r8)', async () => {
  const bad = []; let n = 0;
  const onBody = p => p.evaluate(() => !document.activeElement || document.activeElement === document.body);
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'B', 'by=philoponus&note=phil-1');
    const s = p.locator(T('B', 'settings')).filter({ visible: true }).first();
    if (await s.count()) {
      await s.evaluate(e => e.setAttribute('data-a2set', '1')); await s.focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(400);
      await p.keyboard.press('Escape'); await p.waitForTimeout(400); n++;
      const back = await p.evaluate(() => !!document.activeElement && document.activeElement.hasAttribute('data-a2set'));
      if (!back) bad.push(`${dev} Escape in Settings: focus on ${await p.evaluate(() => document.activeElement ? document.activeElement.tagName : 'none')}`);
    } else bad.push(`${dev}: no Settings control`);
    await p.done();
  }
  {
    const p = await open('1440', 'B', 'by=philoponus&note=phil-1');
    const l = p.locator(lineSel('402a3')).first();
    if (await l.count()) { await l.focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(600); n++; if (await onBody(p)) bad.push('1440 Enter on line 402a3: focus on BODY'); }
    else bad.push('1440: no line 402a3');
    await p.done();
  }
  {
    const p = await open('1440', 'B', 'by=philoponus&note=phil-1');
    const b = p.locator('[aria-label="Next passage"]').filter({ visible: true }).first();
    if (await b.count()) { await b.focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(600); n++; if (await onBody(p)) bad.push('1440 Enter on Next passage: focus on BODY'); }
    else bad.push('1440: no Next passage control');
    await p.done();
  }
  return { ok: n === 4 && !bad.length, n, detail: bad.join('; ') };
});

check('B-C6', 'B desktop: arriving from D opens a second commentator whenever one comments on the same lines (every note, 1440) (added r8)', async () => {
  const bad = []; let n = 0;
  for (const u of UNITS) {
    const [f, t] = RANGE[u.id];
    const chosen = LIVEIDS.filter(c => !LATER[c] || c === u.by);
    const others = chosen.filter(c => c !== u.by && UNITS.some(x => x.by === c && RANGE[x.id][0] <= t && RANGE[x.id][1] >= f));
    if (!others.length) continue;
    const p = await open('1440', 'B', `by=${u.by}&note=${u.id}&cm=both&ar=both`);
    const k = await p.evaluate(s => A2.q(s).filter(c => c.getBoundingClientRect().top < innerHeight).map(c => c.dataset.by || c.getAttribute('aria-label')), T('B', 'read-col'));
    await p.done(); n++;
    if (k.length < 2) bad.push(`${u.id}: ${k.length} column${k.length === 1 ? '' : 's'} (${k.join(', ')}), though ${others.map(c => NAME[c]).join(', ')} comment${others.length > 1 ? '' : 's'} on these lines`);
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} arrivals; ${bad.length} open one column: ` + short(bad, 3) };
});

check('B-H7', 'B: the variant mark looks like D\'s, not like D\'s quotation mark, and its meaning is in visible text (simp-3; 1440 and iPhone 13) (tightened r8)', async () => {
  const bad = []; let n = 0;
  const sig = (p, sel) => p.evaluate(s => { const e = A2.q1(s); if (!e) return null; const x = [e, ...e.querySelectorAll('*')].map(getComputedStyle).find(cs => /underline/.test(cs.textDecorationLine)) || getComputedStyle(e); return `${x.textDecorationLine}|${x.textDecorationStyle}|${x.textDecorationColor}`; }, sel);
  for (const dev of ['1440', 'iPhone 13']) {
    const d = await open(dev, 'D', 'by=simplicius&note=simp-3'); const dv = await sig(d, '[data-test="lemma-variant"]'); await d.done();
    const q = await open(dev, 'D', 'by=philoponus&note=phil-1'); await act(q, `[data-test="quote-ref"][data-ref="402a10"]`, 500); const dq = await sig(q, '[data-test="quoted-span"]'); await q.done();
    const b = await open(dev, 'B', 'by=simplicius&note=simp-3&cm=both&ar=both');
    const bv = await sig(b, '[data-note-id="simp-3"] [data-test="lemma-variant"]');
    const said = await b.evaluate(() => /lemma differs|differs from (the |Aristotle|Ross)|not as in (the |Aristotle)/i.test(document.body.innerText));
    await b.done();
    if (!bv) { bad.push(`${dev}: no variant shown on simp-3`); continue; }
    n++;
    if (dv && bv !== dv) bad.push(`${dev}: B marks variants with ${bv}, D with ${dv}`);
    if (dq && bv === dq) bad.push(`${dev}: B's variant mark is D's quotation mark (${dq})`);
    if (!said) bad.push(`${dev}: no visible text says what the mark means`);
  }
  return { ok: n === 2 && !bad.length, n, detail: short(bad, 4) };
});

/* =====================================================================
   Added r9: points withheld on r8 (critique-15, critique-16)
   ===================================================================== */
DEV['375'] = { ...devices['iPhone SE'], viewport: { width: 375, height: 667 }, screen: { width: 375, height: 667 } };

check('D-F13', 'D desktop: closing the lens opened from a strip word returns focus to that strip word, on screen (1440, 1024) (added r9)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', '1024']) for (const how of ['Escape', 'Close']) {
    const p = await open(dev, 'D', 'by=philoponus&note=phil-1');
    const w = await p.evaluate(s => { const b = A2.q(`:is(${s}) button`).find(b => /lens/i.test(A2.name(b))); if (!b) return null; b.setAttribute('data-a2strip', '1'); return A2.text(b); }, T('D', 'strip'));
    if (!w) { bad.push(`${dev}: no lens word in the strip`); await p.done(); continue; }
    await p.locator('[data-a2strip]').focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(450);
    if (how === 'Escape') await p.keyboard.press('Escape');
    else await p.evaluate(l => { const L = A2.q1(l); const x = L && A2.q('button', L).find(b => /close/i.test(A2.name(b))); if (x) x.click(); }, T('D', 'lens'));
    await p.waitForTimeout(450);
    const r = await p.evaluate(() => { const a = document.activeElement; return { on: !!a && a.hasAttribute('data-a2strip'), vis: !!a && A2.inView(a), act: a ? `${a.tagName.toLowerCase()} "${A2.name(a).slice(0, 24)}"` : 'none' }; });
    await p.done(); n++;
    if (!r.on || !r.vis) bad.push(`${dev} ${how} after ${w}: focus on ${r.act}${r.on && !r.vis ? ' (off screen)' : ''}`);
  }
  return { ok: n === 4 && !bad.length, n, detail: short(bad, 4) };
});

check('D-U10', 'D desktop: the quoted-line panel never covers the header or the strip when the reader scrolls on (1440, 1024) (added r9)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', '1024']) for (const y of [300, 600, 900]) {
    const p = await open(dev, 'D', 'by=philoponus&note=phil-1');
    if (!(await act(p, `[data-test="quote-ref"][data-ref="402a10"]`, 450))) { bad.push(`${dev}: no 402a10 tag`); await p.done(); continue; }
    await p.evaluate(y => scrollTo(0, y), y); await p.waitForTimeout(400);
    const r = await p.evaluate(() => {
      const hdr = document.querySelector('header'); if (!hdr) return null;
      const out = []; let n = 0;
      for (const c of A2.controls(hdr)) { const r = c.getBoundingClientRect(); const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); n++; if (hit && !c.contains(hit) && !hit.contains(c)) out.push(`"${A2.name(c).slice(0, 18)}" covered by ${hit.closest('[data-test]') ? hit.closest('[data-test]').dataset.test : hit.tagName.toLowerCase()}`); }
      const q = A2.q1('[data-test="quoted-line"]'), hb = hdr.getBoundingClientRect().bottom;
      if (q) { const qr = q.getBoundingClientRect(); n++; if (qr.top < hb - 1 && qr.bottom > 0) out.push(`quoted line top at ${Math.round(qr.top)}px, header ends at ${Math.round(hb)}px`); }
      return { n, out };
    });
    await p.done();
    if (!r) { bad.push(`${dev}: no header`); continue; }
    n += r.n; r.out.forEach(x => bad.push(`${dev} y=${y}: ${x}`));
  }
  return { ok: n > 0 && !bad.length, n, detail: short([...new Set(bad)], 4) };
});

check('D-H10', 'D: the quoted-line view marks only words Philoponus writes and shows his variant (χαλεπώτατόν ἐστι), never Aristotle\'s order as his (phil-1, 402a10; 1440 and iPhone 13) (added r9)', async () => {
  const his = data.notes.find(x => x.id === 'phil-1').quotes.find(q => /402a10/.test(q.ref)).orig;
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'D', 'by=philoponus&note=phil-1&ar=both');
    if (!(await act(p, `[data-test="quote-ref"][data-ref="402a10"]`, 500))) { bad.push(`${dev}: no 402a10 tag`); await p.done(); continue; }
    const r = await p.evaluate(his => {
      const ql = A2.q1('[data-test="quoted-line"]'); if (!ql) return null;
      const H = new Set(A2.toks(his)); const w = A2.q('[data-test="quoted-span"]', ql).flatMap(e => A2.toks(A2.text(e).replace(/[A-Za-z]+/g, ' ')));
      return { w: w.length, foreign: [...new Set(w.filter(x => !H.has(x)))], shown: /χαλεπώτατόν ἐστι/.test(A2.text(ql)) || A2.q('[data-test="lemma-variant"], [data-test="quote-variant"]', ql).length > 0 };
    }, his);
    await p.done();
    if (!r) { bad.push(`${dev}: no quoted line`); continue; }
    n += r.w;
    if (!r.w) bad.push(`${dev}: nothing marked`);
    if (r.foreign.length) bad.push(`${dev}: marked as his but not his words: ${r.foreign.join(' ')}`);
    if (!r.shown) bad.push(`${dev}: his χαλεπώτατόν ἐστι is not shown or marked as a variant`);
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} marked Greek words; ` + short(bad, 4) };
});

check('D-U11', 'D lens: no link wraps alone onto its own line (each word; 390, 375, 1024) (added r9)', async () => {
  const bad = new Set(); let n = 0;
  for (const dev of ['iPhone 13', '375', '1024']) for (const w of ['εἴδησις', 'ἀκρίβεια', 'ἱστορία']) {
    const p = await open(dev, 'D', 'by=themistius&note=them-1-p1');
    if (!(await act(p, wordSel(w), 450))) { bad.add(`${dev} ${w}: no word button`); await p.done(); continue; }
    const r = await p.evaluate(rowS => {
      const out = []; let n = 0;
      for (const row of A2.q(rowS)) for (const a of A2.q('a[href]', row)) {
        n++; const ar = a.getBoundingClientRect(); const box = a.parentElement;
        const peers = A2.texts(box.closest('[data-test="lens-row"] > *') || box).filter(({ e }) => !a.contains(e)).map(({ n: t }) => { const rg = document.createRange(); rg.selectNodeContents(t); return [...rg.getClientRects()]; }).flat();
        const sib = [...(a.parentElement ? a.parentElement.children : [])].filter(e => e !== a && A2.shown(e)).map(e => e.getBoundingClientRect());
        const all = peers.concat(sib);
        if (!all.some(r => r.width > 0 && r.bottom > ar.top + 2 && r.top < ar.bottom - 2)) out.push(`${(row.dataset.by || A2.text(row).split(' ')[0])} "${A2.text(a)}"`);
      }
      return { n, out };
    }, T('D', 'lens-row'));
    n += r.n; r.out.forEach(x => bad.add(`${dev} ${w}: ${x} alone`)); await p.done();
  }
  return { ok: n > 0 && !bad.size, n, detail: `${n} links; ` + short([...bad], 4) };
});

check('D-F14', 'D lens: the links in one lens set have distinct accessible names (each word, 1440) (added r9)', async () => {
  const bad = []; let n = 0;
  for (const w of ['εἴδησις', 'ἀκρίβεια', 'ἱστορία']) {
    const p = await open('1440', 'D', 'by=themistius&note=them-1-p1');
    await act(p, wordSel(w), 450);
    const names = await p.evaluate(l => { const L = A2.q1(l); return L ? A2.q('a[href]', L).map(A2.name) : null; }, T('D', 'lens'));
    await p.done();
    if (!names) { bad.push(`${w}: lens not open`); continue; }
    n += names.length; const dup = [...new Set(names.filter((x, i) => names.indexOf(x) !== i))];
    if (dup.length) bad.push(`${w}: ${dup.map(d => `"${d}" ×${names.filter(x => x === d).length}`).join(', ')}`);
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} links; ` + bad.join('; ') };
});

check('B-C6', 'B 1440: arriving from each note, every column opened shows its head and a note or status on the first screen (tightened r9)', async () => {
  const bad = []; let n = 0;
  for (const u of UNITS) {
    const [f, t] = RANGE[u.id];
    const chosen = LIVEIDS.filter(c => !LATER[c] || c === u.by);
    const others = chosen.filter(c => c !== u.by && UNITS.some(x => x.by === c && RANGE[x.id][0] <= t && RANGE[x.id][1] >= f));
    if (!others.length) continue;
    const p = await open('1440', 'B', `by=${u.by}&note=${u.id}&cm=both&ar=both`);
    const r = await p.evaluate(([colS, headS]) => A2.q(colS).map(c => {
      const h = A2.q1(headS, c); const vis = e => { const r = e.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight && r.height > 0; };
      const sb = A2.stickyBottom();
      const body = [...c.querySelectorAll('[data-note-id], [data-test="col-end"], [data-test="col-status"]')].filter(A2.shown).some(e => { const r = e.getBoundingClientRect(); return r.top < innerHeight - 20 && r.bottom > sb + 20; });
      return { by: c.dataset.by || c.getAttribute('aria-label'), head: !!h && vis(h), body };
    }), [T('B', 'read-col'), T('B', 'col-head')]);
    await p.done(); n++;
    if (r.length < 2) bad.push(`${u.id}: ${r.length} column`);
    r.filter(x => !x.head || !x.body).forEach(x => bad.push(`${u.id}: ${x.by} ${!x.head ? 'head off screen' : ''}${!x.head && !x.body ? ', ' : ''}${!x.body ? 'nothing on the first screen' : ''}`));
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} arrivals; ` + short(bad, 4) };
});

check('B-H6', 'B: the current bar of a lemma-only note still shows its lemma-only mark (a dashed edge in visible contrast; arrivals phil-5…phil-10, aq-2; 1440 and iPhone 13) (tightened r9)', async () => {
  const bad = []; let n = 0;
  const ids = UNITS.filter(u => u.status === 'lemma-only').map(u => u.id);
  for (const dev of ['1440', 'iPhone 13']) for (const id of ids) {
    const u = UNITS.find(x => x.id === id);
    const p = await open(dev, 'B', `by=${u.by}&note=${id}&cm=both&ar=both`);
    const r = await p.evaluate(i => {
      const b = A2.q(`[data-test="bar"][data-note-id="${i}"]`)[0]; if (!b) return null;
      const fill = A2.col(getComputedStyle(b).backgroundColor); const bg = fill && fill.a >= 0.5 ? fill : A2.bg(b.parentElement);
      const els = [b, ...b.querySelectorAll('*')]; let best = 0;
      for (const e of els) for (const pe of [null, '::before', '::after']) {
        const cs = getComputedStyle(e, pe);
        for (const s of ['Top', 'Right', 'Bottom', 'Left']) if (cs['border' + s + 'Style'] === 'dashed' && parseFloat(cs['border' + s + 'Width']) >= 1) best = Math.max(best, A2.ratio(A2.col(cs['border' + s + 'Color']), bg));   // a dash is seen against the fill between dashes
        if (/dashed/.test(cs.outlineStyle) && parseFloat(cs.outlineWidth) >= 1) best = Math.max(best, A2.ratio(A2.col(cs.outlineColor), bg));
      }
      return { best: Math.round(best * 100) / 100 };
    }, id);
    await p.done();
    if (!r) { bad.push(`${dev} ${id}: no bar`); continue; }
    n++; if (r.best < 3) bad.push(`${dev} ${id}: dashed mark ${r.best ? r.best + ':1' : 'absent'}`);
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} current lemma-only bars; ` + short(bad, 4) };
});

check('B-F14', 'B: "Read in full" and "Show less" keep focus on the note, the preview is readable, and aria-expanded tells the state (phil-1, 1440 and iPhone 13) (added r9)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'B', 'by=philoponus&note=phil-1&cm=both&ar=both&len=short');
    const s = await p.evaluate(() => {
      const note = document.querySelector('[data-note-id="phil-1"]:not([data-test="bar"])'); if (!note) return null;
      const b = A2.q('button', note).find(x => /in full/i.test(A2.name(x) + ' ' + A2.text(x))); if (!b) return null;
      b.setAttribute('data-a2more', '1');
      const preview = A2.q('[data-test="note-orig"], [data-test="note-en"]', note);
      const silent = b.hasAttribute('aria-label') && preview.some(x => b.contains(x));
      return { exp: b.getAttribute('aria-expanded'), silent };
    });
    if (!s) { bad.push(`${dev}: no "Read in full" on phil-1`); await p.done(); continue; }
    n++;
    if (s.silent) bad.push(`${dev}: the preview text is inside a button named by aria-label, so it is not read`);
    if (s.exp !== 'false') bad.push(`${dev}: Read in full has aria-expanded=${s.exp}`);
    await p.locator('[data-a2more]').focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(600);
    const a = await p.evaluate(() => { const e = document.activeElement, note = document.querySelector('[data-note-id="phil-1"]:not([data-test="bar"])'); const less = note && A2.q('button', note).find(x => /show less|less/i.test(A2.name(x) + ' ' + A2.text(x))); if (less) less.setAttribute('data-a2less', '1'); return { inNote: !!e && !!note && note.contains(e), act: e ? e.tagName : 'none', less: !!less, exp: less ? less.getAttribute('aria-expanded') : null }; });
    if (!a.inNote) bad.push(`${dev}: after Read in full, focus on ${a.act}`);
    if (!a.less) { bad.push(`${dev}: no Show less`); await p.done(); continue; }
    if (a.exp !== 'true') bad.push(`${dev}: Show less has aria-expanded=${a.exp}`);
    await p.locator('[data-a2less]').focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(600);
    const c = await p.evaluate(() => { const e = document.activeElement, note = document.querySelector('[data-note-id="phil-1"]:not([data-test="bar"])'); return { inNote: !!e && !!note && note.contains(e), act: e ? e.tagName : 'none' }; });
    if (!c.inNote) bad.push(`${dev}: after Show less, focus on ${c.act}`);
    await p.done();
  }
  return { ok: n === 2 && !bad.length, n, detail: short(bad, 5) };
});

check('B-U14', 'B chart: no rule or bar border runs through text (passages 1–4 on every phone; iPhone SE passage 4 "not held here") (added r9)', async () => {
  const bad = new Set(); let n = 0;
  for (const dev of PHONES) for (const k of [1, 2, 3, 4]) {
    const p = await open(dev, 'B', `p=${k}&by=philoponus&note=phil-1&c=themistius,philoponus,simplicius,aquinas`);
    const r = await p.evaluate(ch => {
      const C = A2.q1(ch); if (!C) return null;
      const rules = [];
      for (const e of A2.q('*', C)) { const cs = getComputedStyle(e), r = e.getBoundingClientRect();
        if (parseFloat(cs.borderLeftWidth) >= 1 && cs.borderLeftStyle !== 'none') rules.push({ e, x: r.left + parseFloat(cs.borderLeftWidth) / 2, t: r.top, b: r.bottom });
        if (parseFloat(cs.borderRightWidth) >= 1 && cs.borderRightStyle !== 'none') rules.push({ e, x: r.right - parseFloat(cs.borderRightWidth) / 2, t: r.top, b: r.bottom }); }
      const out = []; let n = 0; const rg = document.createRange();
      for (const { n: t, e } of A2.texts(C)) {
        // text on its own opaque fill is drawn over any rule behind it
        let covered = false; for (let x = e; x && x !== C; x = x.parentElement) { const c = A2.col(getComputedStyle(x).backgroundColor); if (c && c.a >= 0.99) { covered = true; break; } }
        if (covered) continue;
        for (let i = 0; i < t.length; i++) {
          if (!t.data[i].trim()) continue; rg.setStart(t, i); rg.setEnd(t, i + 1); const c = rg.getClientRects()[0]; if (!c || !c.width) continue; n++;
          const hit = rules.find(R => !R.e.contains(e) && R.x > c.left + 0.5 && R.x < c.right - 0.5 && R.t < c.bottom - 1 && R.b > c.top + 1);
          if (hit) { out.push(`"${t.data.trim().slice(0, 18)}"`); break; }
        }
      }
      return { n, out };
    }, T('B', 'chart'));
    await p.done();
    if (!r) { bad.add(`${dev} p${k}: no chart`); continue; }
    n += r.n; r.out.forEach(x => bad.add(`${dev} p${k}: rule through ${x}`));
  }
  return { ok: n > 0 && !bad.size, n, detail: `${n} glyphs; ` + short([...bad], 4) };
});

check('B-H9', 'B chart: Themistius is not shown as silent on any line of passage 3, where part 2 ends and part 3 starts at 402a10 (1440 and iPhone 13) (added r9)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'B', 'p=3&c=themistius,philoponus,simplicius&by=philoponus&note=phil-1');
    const t = await p.evaluate(() => { const r = A2.q1('[data-test="column"][data-by="themistius"]'); return r ? A2.text(r) : null; });
    await p.done();
    if (t == null) { bad.push(`${dev}: no Themistius row`); continue; }
    n++; const m = t.match(/no note[^·]*|\bnone\b[^·]*|not held[^·]*/i); if (m) bad.push(`${dev}: row says "${m[0].trim().slice(0, 30)}"`);
  }
  return { ok: n === 2 && !bad.length, n, detail: bad.join('; ') };
});

/* =====================================================================
   Added r10: points withheld on r9 (critique-17, critique-18)
   ===================================================================== */
const plutarchBad = t => /(citing|from) Plutarch/i.test(t) || (/Alexander/.test(t) && /Plutarch/.test(t) && !/who cites Plutarch|as Plutarch (reports|says)|via Plutarch|Plutarch reports/i.test(t));

check('D-H11', 'D: in the 402a10 quoted-line view the English marks only words Philoponus takes over, or none; never "one of the most difficult things" (1440, iPhone 13) (added r10)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'D', 'by=philoponus&note=phil-1&ar=both');
    if (!(await act(p, `[data-test="quote-ref"][data-ref="402a10"]`, 500))) { bad.push(`${dev}: no 402a10 tag`); await p.done(); continue; }
    const r = await p.evaluate(() => { const ql = A2.q1('[data-test="quoted-line"]'); if (!ql) return null; return { en: A2.q('[data-test="quoted-span"]', ql).map(A2.text).filter(t => /[A-Za-z]{3}/.test(t)), text: A2.text(ql) }; });
    await p.done();
    if (!r) { bad.push(`${dev}: no quoted line`); continue; }
    n++; const j = r.en.join(' | ');
    if (/most difficult|one of the|in the world/i.test(j)) bad.push(`${dev}: English marked as his: "${j.slice(0, 120)}"`);
  }
  return { ok: n === 2 && !bad.length, n, detail: bad.join('; ') };
});

check('D-H5', 'D and B: wherever a reported reader\'s source is named, the reporter cites it ("who cites Plutarch", "as Plutarch reports"), never "Alexander … citing Plutarch" (D phil-1, D #by=alexander, B Settings) (tightened r10)', async () => {
  const bad = []; let n = 0;
  for (const [pg, dev, hash, before] of [['D', '1440', 'by=philoponus&note=phil-1', null], ['D', 'iPhone 13', 'by=philoponus&note=phil-1', null], ['D', '1440', 'by=alexander', null], ['B', '1440', 'by=philoponus&note=phil-1', p => act(p, T('B', 'settings'), 300)]]) {
    const p = await open(dev, pg, hash); if (before) await before(p);
    const blocks = await p.evaluate(() => { const s = new Set(); A2.texts().forEach(({ n, e }) => { if (/Plutarch/.test(n.data) || /Plutarch/.test(A2.text(e.closest('li,p') || e))) s.add(A2.text(e.closest('li,p,dd,div') || e)); }); return [...s].filter(t => /Plutarch/.test(t)); });
    await p.done();
    n += blocks.length; blocks.filter(plutarchBad).forEach(t => bad.push(`${pg} ${dev} ${hash.split('&').pop()}: "${t.slice(0, 90)}"`));
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} blocks naming Plutarch; ` + short([...new Set(bad)], 3) };
});

check('D-F15', 'D desktop: choosing a commentator from the header menu by keyboard puts focus on the new note\'s heading (1440, 1024) (added r10; D-F1 met in letter only)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', '1024']) {
    const p = await open(dev, 'D', 'by=philoponus&note=phil-1');
    await p.locator('[data-test="commentators"]').first().focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(350);
    let on = false;
    for (let i = 0; i < 15 && !on; i++) { on = await p.evaluate(() => !!document.activeElement && document.activeElement.matches('[data-test="switch-simplicius"]')); if (!on) await p.keyboard.press('Tab'); }
    if (!on) { bad.push(`${dev}: Simplicius not reached by Tab in the menu`); await p.done(); continue; }
    await p.keyboard.press('Enter'); await p.waitForTimeout(600);
    const r = await p.evaluate(h => { const a = document.activeElement; return { h: !!a && (a.matches(h) || !!a.closest(h)), act: a ? a.tagName : 'none', note: (/note=([\w-]+)/.exec(location.hash) || [])[1] }; }, T('D', 'note-heading'));
    await p.done(); n++;
    if (!r.h) bad.push(`${dev}: ${r.note} opened, focus on ${r.act}`);
  }
  return { ok: n === 2 && !bad.length, n, detail: bad.join('; ') };
});

check('D-U12', 'D: a reference tag keeps the punctuation after it beside it, on the same line (phil-1, English only and both; iPhone SE, Pixel 7, 1440) (added r10)', async () => {
  const bad = new Set(); let n = 0;
  for (const dev of ['iPhone SE', 'Pixel 7', '1440']) for (const cm of ['en', 'both']) {
    const p = await open(dev, 'D', `by=philoponus&note=phil-1&cm=${cm}`);
    const r = await p.evaluate(([o, e]) => {
      const out = []; let n = 0; const rg = document.createRange();
      for (const para of A2.q(`${o}, ${e}`)) for (const el of para.querySelectorAll('*')) {
        const t = el.nextSibling; if (!t || t.nodeType !== 3) continue;
        const m = /^(\s*)([,.;:])/.exec(t.data); if (!m) continue;
        const vis = [el, ...el.querySelectorAll('*')].reverse().find(x => { const c = A2.col(getComputedStyle(x).backgroundColor); return c && c.a >= 0.5; }) || el;
        const b = vis.getBoundingClientRect(); if (!b.width) continue;
        rg.setStart(t, m[1].length); rg.setEnd(t, m[1].length + 1); const pr = rg.getClientRects()[0]; if (!pr) continue; n++;
        let sp = 0; if (m[1].length) { rg.setStart(t, 0); rg.setEnd(t, m[1].length); const s = rg.getClientRects()[0]; sp = s ? s.width : 0; }
        const cy = (pr.top + pr.bottom) / 2, line = cy > b.top - 2 && cy < b.bottom + 2;
        if (!line) out.push(`"${A2.text(el).slice(0, 12)}${m[2]}" punctuation starts the next line`);
        else if (pr.left - b.right - sp > 2.5) out.push(`"${A2.text(el).slice(0, 12)}${m[2]}" ${(pr.left - b.right - sp).toFixed(1)}px apart`);
      }
      return { n, out };
    }, [T('D', 'note-orig'), T('D', 'note-en')]);
    n += r.n; r.out.forEach(x => bad.add(`${dev} cm=${cm}: ${x}`)); await p.done();
  }
  return { ok: n > 0 && !bad.size, n, detail: `${n} tags followed by punctuation; ` + short([...bad], 4) };
});

check('D-F16', 'D phone: "Open" in the lens leaves focus on something on screen in the opened note, not the body (iPhone 13) (added r10)', async () => {
  const p = await open('iPhone 13', 'D', 'by=themistius&note=them-1-p1');
  await act(p, wordSel('εἴδησις'), 450);
  const ok1 = await act(p, `:is(${T('D', 'lens')}) a[href]`, 700);
  const r = ok1 ? await p.evaluate(() => { const a = document.activeElement; return { body: !a || a === document.body, vis: !!a && a !== document.body && A2.inView(a), act: a ? `${a.tagName} "${A2.name(a).slice(0, 20)}"` : 'none', note: (/note=([\w-]+)/.exec(location.hash) || [])[1] }; }) : null;
  await p.done();
  return { ok: !!r && !r.body && r.vis, n: r ? 1 : 0, detail: r ? `${r.note} opened; focus on ${r.act}` : 'no lens link' };
});

check('D-F17', 'D phone: Back from B returns D to the reader\'s scroll position (phil-1 at y=1500, iPhone 13) (added r10)', async () => {
  const p = await open('iPhone 13', 'D', 'by=philoponus&note=phil-1');
  await p.evaluate(() => scrollTo(0, 1500)); await p.waitForTimeout(400);
  const y0 = await p.evaluate(() => scrollY);
  const cmp = p.locator('[data-test="compare"]').first(); await cmp.tap(); await p.waitForTimeout(1200);
  const inB = await p.evaluate(() => /\/B\/index\.html/.test(location.pathname));
  let y1 = null;
  if (inB) { await p.locator('[data-test="back"]').first().tap(); await p.waitForTimeout(1200); y1 = await p.evaluate(() => /\/D\/index\.html/.test(location.pathname) ? scrollY : null); }
  await p.done();
  return { ok: y1 != null && Math.abs(y1 - y0) <= 150, n: inB ? 1 : 0, detail: !inB ? 'Compare did not open B' : `left D at y=${Math.round(y0)}, came back at y=${y1 == null ? '(not D)' : Math.round(y1)}` };
});

check('D-U13', 'D desktop: while the quoted line is open it never lies over Quotes, Reports or Next, at any scroll position where they are on screen (1440, 1024) (added r10)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', '1024']) {
    const p = await open(dev, 'D', 'by=philoponus&note=phil-1');
    if (!(await act(p, `[data-test="quote-ref"][data-ref="402a10"]`, 450))) { bad.push(`${dev}: no 402a10 tag`); await p.done(); continue; }
    const r = await p.evaluate(nx => {
      const note = document.querySelector('[data-test="note"]') || document.body;
      const ts = [...A2.q('*', note)].filter(e => /^(quotes|reports)$/i.test((e.textContent || '').trim()) && e.children.length === 0).map(e => ({ name: e.textContent.trim(), el: e.closest('p,li,div') || e }));
      const nxe = A2.q1(nx); if (nxe) ts.push({ name: 'Next', el: nxe });
      const out = new Set(); let n = 0; const max = document.documentElement.scrollHeight - innerHeight;
      for (let y = 0; y <= max + 1; y += 60) {
        scrollTo(0, Math.min(y, max)); const q = A2.q1('[data-test="quoted-line"]'); if (!q) break;
        for (const { name, el } of ts) { const r = el.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight || !r.height) continue; n++;
          for (const [x, yy] of [[r.left + 6, r.top + Math.min(r.height / 2, 12)], [r.left + r.width / 2, r.top + Math.min(r.height / 2, 12)]]) { if (yy < 0 || yy > innerHeight) continue; const h = document.elementFromPoint(x, yy); if (h && q.contains(h)) { out.add(`${name} under the quoted line at y=${Math.min(y, max)}`); break; } } }
      }
      return { names: ts.map(t => t.name), n, out: [...out] };
    }, T('D', 'next-note'));
    await p.done();
    n += r.n; if (r.names.length < 3) bad.push(`${dev}: found ${r.names.join(', ') || 'nothing'}`);
    r.out.slice(0, 3).forEach(x => bad.push(`${dev}: ${x}`));
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} views of the targets; ` + short(bad, 4) };
});

check('B-P10', 'B phone: on arrival from D no chart text shows between the header and the passage band (every note, every phone) (added r10)', async () => {
  const bad = []; let n = 0;
  for (const dev of PHONES) for (const u of UNITS) {
    const p = await open(dev, 'B', `by=${u.by}&note=${u.id}&cm=both&ar=both`);
    const r = await p.evaluate(() => {
      const hdr = document.querySelector('header'); if (!hdr) return null;
      const hb = hdr.getBoundingClientRect().bottom;
      const next = A2.q('body *').filter(e => { const cs = getComputedStyle(e); if (cs.position !== 'sticky' && cs.position !== 'fixed') return false; const r = e.getBoundingClientRect(); return !hdr.contains(e) && r.top >= hb - 1 && r.top < hb + 80 && r.width > innerWidth * 0.5; }).map(e => e.getBoundingClientRect().top);
      if (!next.length) return { gap: 0, hits: [] };
      const nt = Math.min(...next); if (nt - hb < 1) return { gap: nt - hb, hits: [] };
      const hits = []; const rg = document.createRange();
      for (const { n: t, e } of A2.texts()) { if (hdr.contains(e)) continue; rg.selectNodeContents(t);
        for (const rc of rg.getClientRects()) { const a = Math.max(rc.top, hb), b = Math.min(rc.bottom, nt); if (b - a <= 1) continue;
          const h = document.elementFromPoint(rc.left + Math.min(rc.width / 2, 10), (a + b) / 2); if (h && (h === e || e.contains(h) || h.contains(e))) { hits.push(t.data.trim().slice(0, 24)); break; } } }
      return { gap: Math.round(nt - hb), hits };
    });
    await p.done(); n++;
    if (!r) bad.push(`${dev} ${u.id}: no header`); else if (r.hits.length) bad.push(`${dev} ${u.id}: ${r.gap}px gap shows "${r.hits[0]}"`);
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} arrivals; ${bad.length} show text in the gap: ` + short(bad, 3) };
});

async function hiddenColBar(p) {
  return p.evaluate(() => {
    const open = (new URLSearchParams(location.hash.slice(1)).get('open') || '').split(',').filter(Boolean);
    const shown = A2.q('[data-test="read-col"]').map(c => c.dataset.by);
    const bar = A2.q('[data-test="bar"]').find(b => open.includes(b.dataset.by) && !shown.includes(b.dataset.by) && /^[a-z]+-\d+(-p\d)?$/.test(b.dataset.noteId || ''));
    if (!bar) return null; bar.setAttribute('data-a2hid', '1'); return { id: bar.dataset.noteId, by: bar.dataset.by, open, shown };
  });
}
const noteSeen = (p, id) => p.evaluate(i => { const e = document.querySelector(`[data-note-id="${i}"]:not([data-test="bar"])`); if (!A2.shown(e)) return { seen: false }; const r = e.getBoundingClientRect(), sb = A2.stickyBottom(); const a = document.activeElement; return { seen: r.top < innerHeight - 40 && r.bottom > sb + 20, focus: !!a && e.contains(a) }; }, id);
check('B-F15', 'B desktop: a bar for a commentator who is open but not shown side by side brings his note into view, by mouse and by keyboard (1024 default; 1440 with four open) (added r10)', async () => {
  const bad = []; let n = 0;
  for (const [dev, hash] of [['1024', 'by=philoponus&note=phil-1&cm=both&ar=both'], ['1440', 'p=1&c=themistius,philoponus,simplicius,aquinas&open=themistius,philoponus,simplicius,aquinas&from=phil-1']]) for (const how of ['mouse', 'keyboard']) {
    const p = await open(dev, 'B', hash);
    const h = await hiddenColBar(p);
    if (!h) { bad.push(`${dev}: no open commentator left out of the columns, or no bar for him`); await p.done(); continue; }
    if (how === 'mouse') await p.locator('[data-a2hid]').click();
    else { await p.locator('[data-a2hid]').evaluate(b => b.focus()); await p.keyboard.press('Enter'); }
    await p.waitForTimeout(800);
    const r = await noteSeen(p, h.id); await p.done(); n++;
    if (!r.seen) bad.push(`${dev} ${how}: ${h.id} (${h.by}) not brought into view`);
    else if (how === 'keyboard' && !r.focus) bad.push(`${dev} keyboard: ${h.id} shown but focus not in it`);
  }
  return { ok: n === 4 && !bad.length, n, detail: short(bad, 4) };
});

check('B-F16', 'B desktop: jumps from the top of the page land below all sticky bars: a bar (click, Enter) shows the note\'s citation line and lemma; a line pick shows the "Who comments on" heading and first row (1440, 1024) (added r10; B-F5 and B-F13 met in letter only)', async () => {
  const bad = []; let n = 0;
  const H = 'p=1&c=themistius,philoponus,simplicius&open=themistius,philoponus,simplicius&from=phil-1';
  for (const dev of ['1440', '1024']) {
    for (const how of ['click', 'enter']) {
      const p = await open(dev, 'B', H);
      const b = p.locator(barSel('simp-2')).first();
      if (!(await b.count())) { bad.push(`${dev}: no simp-2 bar`); await p.done(); continue; }
      if (how === 'click') await b.click(); else { await b.evaluate(e => e.focus()); await p.keyboard.press('Enter'); }
      await p.waitForTimeout(900);
      const r = await p.evaluate(([m, l]) => { const note = document.querySelector('[data-note-id="simp-2"]:not([data-test="bar"])'); if (!A2.shown(note)) return null; const mt = A2.q1(m, note), lm = A2.q1(l, note), sb = A2.stickyBottom(); return { sb, mt: mt ? Math.round(mt.getBoundingClientRect().top) : null, lm: lm ? Math.round(lm.getBoundingClientRect().bottom) : null, H: innerHeight }; }, [T('B', 'note-meta'), T('B', 'lemma')]);
      await p.done(); n++;
      if (!r) bad.push(`${dev} ${how}: simp-2 not shown`);
      else if (r.mt == null || r.mt < r.sb - 1 || r.lm == null || r.lm > r.H) bad.push(`${dev} bar ${how}: citation at ${r.mt}px, lemma ends ${r.lm}px, bars end ${r.sb}px`);
    }
    for (const [loc, how] of [['402a2', 'click'], ['402a3', 'enter']]) {
      const p = await open(dev, 'B', H);
      const l = p.locator(lineSel(loc)).first();
      if (how === 'click') await l.click(); else { await l.focus(); await p.keyboard.press('Enter'); }
      await p.waitForTimeout(900);
      const r = await p.evaluate(w => { const W = A2.q1(w); if (!W) return null; const h = A2.q1('h1,h2,h3,h4,[role=heading]', W) || W, li = W.querySelector('li'); const sb = A2.stickyBottom(); return { sb, h: Math.round(h.getBoundingClientRect().top), li: li ? Math.round(li.getBoundingClientRect().top) : null, H: innerHeight }; }, T('B', 'who-list'));
      await p.done(); n++;
      if (!r) bad.push(`${dev} line ${loc}: no who-list`);
      else if (r.h < r.sb - 1 || r.li == null || r.li < r.sb - 1 || r.li > r.H - 20) bad.push(`${dev} line ${loc} ${how}: heading at ${r.h}px, first row at ${r.li}px, bars end ${r.sb}px`);
    }
  }
  return { ok: n === 8 && !bad.length, n, detail: short(bad, 5) };
});

check('B-F17', 'B: after "Read in full" by keyboard, focus is on something on screen at the start of the note (phil-1; 1440, iPhone 13) (added r10; B-F14 met in letter only)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'B', 'by=philoponus&note=phil-1&cm=both&ar=both&len=short');
    const ok1 = await p.evaluate(() => { const note = document.querySelector('[data-note-id="phil-1"]:not([data-test="bar"])'); const b = note && A2.q('button', note).find(x => /in full/i.test(A2.name(x) + ' ' + A2.text(x))); if (!b) return false; b.setAttribute('data-a2more', '1'); return true; });
    if (!ok1) { bad.push(`${dev}: no Read in full`); await p.done(); continue; }
    await p.locator('[data-a2more]').focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(700);
    const r = await p.evaluate(() => { const note = document.querySelector('[data-note-id="phil-1"]:not([data-test="bar"])'), a = document.activeElement; if (!note || !a || a === document.body) return { body: true }; const nr = note.getBoundingClientRect(), ar = a.getBoundingClientRect(); return { vis: ar.bottom > 0 && ar.top < innerHeight && ar.height > 0, off: Math.round(ar.top - nr.top), name: A2.name(a).slice(0, 20) }; });
    await p.done(); n++;
    if (r.body) bad.push(`${dev}: focus on BODY`);
    else if (!r.vis || r.off > 300) bad.push(`${dev}: focus on "${r.name}", ${r.off}px below the note's top${r.vis ? '' : ', off screen'}`);
  }
  return { ok: n === 2 && !bad.length, n, detail: short(bad, 3) };
});

check('B-U15', 'B [iPhone SE]: every segmented control in Settings fits inside its frame (added r10)', async () => {
  const p = await open('iPhone SE', 'B', 'by=philoponus&note=phil-1');
  await act(p, '[data-test="settings"]', 400);
  const r = await p.evaluate(() => {
    const dlg = A2.q('[role=dialog], [aria-modal="true"]').pop() || document.body; const out = []; let n = 0;
    for (const g of A2.q('[role=radiogroup], [role=group], .seg', dlg)) { const gr = g.getBoundingClientRect(); const cs = A2.controls(g); if (cs.length < 2) continue; n++;
      cs.forEach(c => { const r = c.getBoundingClientRect(); if (r.right > gr.right + 0.5 || r.left < gr.left - 0.5) out.push(`"${A2.name(c).slice(0, 12)}" ends ${r.right.toFixed(1)}px, frame ${gr.right.toFixed(1)}px`); }); }
    return { n, out };
  });
  await p.done();
  return { ok: r.n > 0 && !r.out.length, n: r.n, detail: `${r.n} groups; ` + short(r.out, 4) };
});

check('B-F18', 'B: a "Still on …" status links to the note it names (simp-3 arrival; 1440, iPhone 13) (added r10)', async () => {
  const bad = []; let n = 0;
  for (const dev of ['1440', 'iPhone 13']) {
    const p = await open(dev, 'B', 'by=simplicius&note=simp-3&cm=both&ar=both');
    const r = await p.evaluate(() => { const els = new Set(); A2.texts().forEach(({ n, e }) => { if (/still on/i.test(n.data)) els.add(e.closest('li,p,div,span') || e); }); return [...els].map(e => ({ t: A2.text(e).slice(0, 50), ctl: A2.controls(e).length || (e.closest('a,button') ? 1 : 0) })); });
    await p.done();
    n += r.length; r.filter(x => !x.ctl).forEach(x => bad.push(`${dev}: "${x.t}" is plain text`));
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} statuses; ` + short(bad, 3) };
});

check('B-X3', 'B: the chart key names only marks that the chart or notes show (passages 1–4, 1440) (added r10)', async () => {
  const bad = []; let n = 0;
  for (const k of [1, 2, 3, 4]) {
    const p = await open('1440', 'B', `p=${k}&by=philoponus&note=phil-1`);
    const r = await p.evaluate(([ky, ch]) => {
      const key = A2.q(ky).map(A2.text).join(' '); const C = A2.q1(ch); if (!C) return null;
      const cc = C.cloneNode(true); cc.querySelectorAll('[data-test="chart-key"]').forEach(x => x.remove()); const chartText = A2.text(C).replace(key, '');
      const bars = A2.q('[data-test="bar"]', C);
      const has = { dashed: bars.some(b => getComputedStyle(b).borderTopStyle === 'dashed'), up: /↑/.test(chartText), down: /↓/.test(chartText), underlined: A2.q('[data-test="lemma-variant"]').length > 0, notheld: /not held/i.test(chartText), para: /¶/.test(chartText) };
      const says = { dashed: /dashed/i.test(key), up: /↑/.test(key), down: /↓/.test(key), underlined: /underlined/i.test(key), notheld: /not held/i.test(key) && !/held on|notes held/i.test(key.replace(/not held here[^·]*/i, '')), para: /¶/.test(key) };
      return { key: key.slice(0, 80), extra: Object.keys(says).filter(x => says[x] && !has[x]), n: Object.keys(says).filter(x => says[x]).length };
    }, [T('B', 'chart-key'), T('B', 'chart')]);
    await p.done();
    if (!r) { bad.push(`p${k}: no chart`); continue; }
    n += r.n; r.extra.forEach(x => bad.push(`p${k}: key names "${x}" but none is shown`));
  }
  return { ok: n > 0 && !bad.length, n, detail: `${n} key entries; ` + short(bad, 5) };
});

// Added 2026-11-30 (critique-16 D1): every lens excerpt must be text the page holds in that commentator's notes,
// so a lens row never quotes something the reader cannot open. Splits excerpts at "…" and ignores pieces under 9 chars.
check('DATA-lens', 'data: every lens excerpt occurs in the held text of its commentator\'s notes', async () => {
  const dd = JSON.parse(fs.readFileSync(path.join(HILL, 'data/commentary.json'), 'utf8'));
  const flat = s => (s || '').replace(/\s+/g, ' ');
  const held = by => dd.notes.filter(n => n.by === by).map(n => flat(n.orig) + ' ' + (n.parts || []).map(p => flat(p.orig)).join(' ')).join(' ');
  const bad = []; let n = 0;
  for (const w of dd.lens.words) for (const e of w.entries) {
    if (!e.orig) continue;
    for (const seg of e.orig.split('…').map(s => flat(s).trim().replace(/^[·\s]+|[·\s]+$/g, '')).filter(s => s.length > 8)) {
      n++; if (!held(e.by).includes(seg)) bad.push(`${w.word}/${e.by}: ${seg.slice(0, 40)}`);
    }
  }
  return { ok: n > 0 && !bad.length, n, detail: bad.length ? short(bad, 4) : '' };
});

// Added 2026-11-30 after a builder put the notes before the chart in the source and moved them back with CSS
// so that note lookups would not hit chart bars: screen order and source order (keyboard, screen readers) must agree.
for (const dev of ['1440', 'iPhone 13']) check('B-F-order', `B [${dev}]: the chart comes before the notes in the source, as on screen, and no CSS order or reversed flex moves them`, async () => {
  const p = await open(dev, 'B', 'by=philoponus&note=phil-1');
  const r = await p.evaluate(() => {
    const chart = document.querySelector('[data-test="chart"]');
    const notes = [...document.querySelectorAll('[data-note-id]:not([data-test="bar"])')].filter(e => e.getBoundingClientRect().height > 0);
    if (!chart || !notes.length) return { n: 0 };
    const first = notes[0];
    const srcBefore = !!(chart.compareDocumentPosition(first) & Node.DOCUMENT_POSITION_FOLLOWING);
    const scrBefore = chart.getBoundingClientRect().top < first.getBoundingClientRect().top;
    const moved = [];
    for (let e = first; e && e !== document.body; e = e.parentElement) {
      const cs = getComputedStyle(e), pcs = e.parentElement ? getComputedStyle(e.parentElement) : null;
      if (cs.order !== '0') moved.push('order:' + cs.order);
      if (pcs && /reverse/.test(pcs.flexDirection)) moved.push('flex ' + pcs.flexDirection);
      if (pcs && pcs.display.includes('grid') && (cs.gridRowStart !== 'auto' || cs.gridArea.split('/')[0].trim() !== 'auto') && chart.parentElement === e.parentElement) moved.push('grid placement');
    }
    return { n: notes.length, srcBefore, scrBefore, moved };
  });
  await p.done();
  const ok = r.n > 0 && r.srcBefore && r.scrBefore && !r.moved.length;
  return { ok, n: r.n, detail: r.n ? `source: chart ${r.srcBefore ? 'before' : 'after'} notes; screen: chart ${r.scrBefore ? 'above' : 'below'} notes${r.moved.length ? '; moved by ' + r.moved.join(', ') : ''}` : 'no chart or no notes found' };
});

/* =====================================================================
   Both: accept.js still passes
   ===================================================================== */
check('X-1', 'accept.js still passes on this round', async () => {
  try { execFileSync('node', [path.join(HILL, 'accept.js'), round], { cwd: HILL, stdio: 'pipe', timeout: 900000 }); return { ok: true, n: 1, detail: '' }; }
  catch (e) { const out = String(e.stdout || ''); const f = out.split('\n').filter(l => l.startsWith('FAIL')); return { ok: false, n: 1, detail: f.length ? short(f.map(x => x.slice(6, 90)), 3) : (e.message || '').slice(0, 120) }; }
});

/* ---------- run ---------- */
(async () => {
  for (const f of ['B/index.html', 'D/index.html']) if (!fs.existsSync(path.join(HILL, round, f))) { console.log(`FAIL  ${round}/${f} does not exist`); process.exit(1); }
  br = await chromium.launch();
  for (const c of checks) {
    if (filter && !filter.test(c.id)) continue;
    let r;
    try { r = await c.fn(); } catch (e) { r = { ok: false, n: 0, detail: 'error: ' + String(e.message || e).split('\n')[0].slice(0, 160) }; }
    const examined = r.n > 0;
    report(c.id, c.title, r.ok && examined, (examined ? '' : 'examined nothing; ') + (r.detail || '') + (examined ? ` [examined ${r.n}]` : ''));
  }
  await br.close();
  fs.rmSync(TMP, { recursive: true, force: true });
  console.log(fails ? `\n${fails} of ${ran} FAILED` : `\nALL ${ran} PASSED`);
  process.exit(fails ? 1 : 0);
})();
