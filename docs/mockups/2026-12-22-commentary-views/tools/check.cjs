/* Checks on the mock-ups. Needs Playwright and nothing else.
     node tools/check.cjs            every check on this folder; or one of: pages shell place levels links round notes
     node tools/check.cjs --prove    breaks a copy of the folder once per check, and wants each check to fail
   A check that looked at nothing counts as failed. */
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), os = require('os'), path = require('path');
const HERE = path.resolve(__dirname, '..'), REPO = path.resolve(HERE, '../../..');
const TYPE = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript' };
const serve = dir => new Promise(ok => { const s = http.createServer((q, r) => { const f = path.join(dir, decodeURIComponent(q.url.split('?')[0]).replace(/\.\./g, '')); fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': TYPE[path.extname(f)] || 'text/plain' }); r.end(e ? '' : b); }); }).listen(0, () => ok(s)); });

const ROUTES = [['reader/3.5', 'way=head'], ['reader/1.1', 'way=mark'], ['reader/3.5', 'way=mark'], ['index'], ['chapter/3.5'], ['chapter/1.1'], ['chapter/1.5'], ['chapter/2.4'],
  ['division'], ['division/III-3-1-1-1-2'], ['lecture/2.16', 'depth=size&near=names'], ['lecture/2.16', 'depth=face&near=names'], ['lecture/2.16', 'depth=full&near=names'],
  ['lecture/2.16', 'near=step'], ['lecture/2.16', 'near=group'], ['lecture/2.6'], ['lecture/3.10/728'], ['one/philoponus/402a4'], ['one/aquinas/402a1'], ['one/sophonias/402b9'], ['under'], ['under/402a4']];
const OPEN = { index: '', reader: '.mk', lecture: '.hd [data-side]', one: '.fold', under: '[data-ro]' };       // what to open on a phone, and look again

/* runs in the page: everything that can be seen by measuring */
function measure(phone){
  const out = { overlap: [], side: [], tap: [], contrast: [], n: { text: 0, tap: 0, box: 0 } };
  const vis = e => { if (!e.checkVisibility()) return false; for (let x = e; x && x !== document.body; x = x.parentElement) { const s = getComputedStyle(x); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) return false; } return true; };
  const layer = e => { for (let x = e; x && x !== document.body; x = x.parentElement) { const s = getComputedStyle(x); if (/fixed|sticky/.test(s.position) || x.matches('.pop')) return x; } return null; };
  const clip = (e, r) => { let b = { left: r.left, top: r.top, right: r.right, bottom: r.bottom };                 // what is left of it after its scrolling or cutting parents
    for (let x = e; x && x !== document.body; x = x.parentElement) { const s = getComputedStyle(x); if (s.overflowX !== 'visible' || s.overflowY !== 'visible') { const c = x.getBoundingClientRect(); b = { left: Math.max(b.left, c.left), top: Math.max(b.top, c.top), right: Math.min(b.right, c.right), bottom: Math.min(b.bottom, c.bottom) }; } }
    return b.right - b.left > 1 && b.bottom - b.top > 3 ? b : null; };
  const name = e => (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : e.tagName.toLowerCase()) + ' "' + (e.textContent || e.getAttribute('aria-label') || '').trim().slice(0, 32) + '"';
  const lum = c => { const f = v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const rgb = s => { const m = s.match(/[\d.]+/g).map(Number); return m.length < 4 ? [...m, 1] : m; };
  // text
  const T = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let t;
  const seen = new Map();
  while ((t = w.nextNode())) { if (!t.data.trim()) continue; const e = t.parentElement; if (/SCRIPT|STYLE|OPTION/.test(e.tagName) || !vis(e)) continue;
    const g = document.createRange(); g.selectNodeContents(t); const L = layer(e), cs = getComputedStyle(e); if (cs.color === 'rgba(0, 0, 0, 0)') continue;
    for (const r of g.getClientRects()) { const c = clip(e, r); if (!c) continue; out.n.text++;
      const h = parseFloat(cs.fontSize) * .5, m = (r.top + r.bottom) / 2;                                              // the x-height band, not the line box
      if (c.top <= m - h / 2 + 1 && c.bottom >= m + h / 2 - 1) T.push({ l: c.left, r: c.right, t: m - h / 2, b: m + h / 2, e, L, node: t });
      if (!L && !e.closest('.side,.tree,.pv,.tx1') && (c.right > innerWidth + 1 || c.left < -1)) out.side.push('text off the page: ' + name(e)); }
    if (!seen.has(e)) { seen.set(e, 1); let b = null; for (let x = e; x; x = x.parentElement) { const k = rgb(getComputedStyle(x).backgroundColor); if (k[3] > .99) { b = k; break; } } b = b || [255, 255, 255];
      const a = lum(rgb(cs.color)), z = lum(b), q = (Math.max(a, z) + .05) / (Math.min(a, z) + .05), px = parseFloat(cs.fontSize), big = px >= 24 || (px >= 18.66 && +cs.fontWeight >= 700); if (q < (big ? 3 : 4.5)) out.contrast.push(q.toFixed(2) + ' ' + name(e)); } }
  T.sort((a, b) => a.t - b.t);
  for (let i = 0; i < T.length; i++) for (let k = i + 1; k < T.length && T[k].t < T[i].b; k++) { const a = T[i], b = T[k]; if (a.node === b.node || a.L !== b.L) continue;
    if (Math.min(a.r, b.r) - Math.max(a.l, b.l) > 1.5 && Math.min(a.b, b.b) - Math.max(a.t, b.t) > 1.5) out.overlap.push(name(a.e) + ' on ' + name(b.e)); }
  // controls
  const C = [...document.querySelectorAll('a[href],button,select,input,summary')].filter(e => !e.disabled && vis(e)).map(e => ({ e, r: e.getBoundingClientRect(), L: layer(e) })).filter(x => x.r.width && x.r.height && clip(x.e, x.r));
  C.forEach(x => { if (phone) { out.n.tap++; if (x.r.width < 43.5 || x.r.height < 43.5) out.tap.push(Math.round(x.r.width) + '×' + Math.round(x.r.height) + ' ' + name(x.e)); } });
  C.sort((a, b) => a.r.top - b.r.top);
  for (let i = 0; i < C.length; i++) for (let k = i + 1; k < C.length && C[k].r.top < C[i].r.bottom - 2; k++) { const a = C[i], b = C[k]; if (a.L !== b.L || a.e.contains(b.e) || b.e.contains(a.e)) continue; if (Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left) > 2) out.overlap.push('control ' + name(a.e) + ' on ' + name(b.e)); }
  // sideways
  if (document.documentElement.scrollWidth > innerWidth) out.side.push('the page scrolls sideways: ' + document.documentElement.scrollWidth + ' in ' + innerWidth);
  document.querySelectorAll('body *').forEach(e => { const s = getComputedStyle(e); if (/auto|scroll/.test(s.overflowX + s.overflowY) && e.clientWidth) { out.n.box++; if (e.scrollWidth > e.clientWidth + 1) out.side.push('scrolls sideways: ' + name(e)); } });
  return out;
}

async function run(dir, only, few){                                  // few: enough pages to show that a check can fail
  const s = await serve(dir), base = `http://localhost:${s.address().port}/`, b = await chromium.launch(), bad = {}, n = {};
  const fail = (k, m) => (bad[k] = bad[k] || new Set()).add(m), add = (k, c) => n[k] = (n[k] || 0) + c, want = k => !only || only === k;
  const open = async (url, w, dark, h = w < 500 ? 844 : 900) => { const c = await b.newContext({ viewport: { width: w, height: h }, colorScheme: dark ? 'dark' : 'light', isMobile: w < 500, hasTouch: w < 500 }), p = await c.newPage();
    p.on('pageerror', e => fail('errors', url + ': ' + e.message)); p.on('response', r => { if (r.url().startsWith(base) && r.status() > 399 && !/favicon/.test(r.url())) fail('errors', 'missing file ' + r.url().slice(base.length)); });
    await p.goto(base + url); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(350); add('errors', 1); return p; };
  const read = async (p, tag, phone) => { const m = await p.evaluate(measure, phone); ['overlap', 'side', 'contrast', 'tap'].forEach(k => m[k].forEach(x => fail(k, tag + ' ' + x))); add('overlap', m.n.text); add('contrast', m.n.text); add('side', 1 + m.n.box); if (phone) add('tap', m.n.tap); };
  const jobs = [];
  // 1. every view, 390 and 1440, light and dark
  if (want('pages')) for (const w of [390, 1440]) for (const dark of few ? [0] : [0, 1]) for (const [r, q] of ROUTES) if (!few || /^(index|division|lecture\/2.16)$/.test(r)) jobs.push(async () => {
    const tag = `[${r}${q ? '?' + q : ''} ${w}${dark ? ' dark' : ''}]`, p = await open(`app.html?${q || ''}&theme=${dark ? 'dark' : 'light'}#${r}`, w, dark);
    if (await p.evaluate(() => document.body.dataset.ok) !== r) fail('links', tag + ' did not open'); await read(p, tag, w === 390);
    const k = OPEN[r.split('/')[0]]; if (k && (w === 390 || k === '.mk' || k === '[data-ro]')) { const e = p.locator(k).first(); if (await e.count() && await e.isVisible()) { await e.click(); await p.waitForTimeout(80); await read(p, tag + ' opened', w === 390); } }
    await p.context().close(); });
  // 2. the page of buttons: every option, on both devices; and phone frames on a laptop
  if (want('shell')) for (const w of [390, 1440]) for (const dark of [0, 1]) jobs.push(async () => {
    const p = await open('index.html', w, dark); await p.waitForFunction(() => frames[0] && frames[0].document.body && frames[0].document.body.dataset.ok); const views = await p.locator('#views button').count();
    for (let v = 0; v < views; v++) { await p.locator('#views button').nth(v).click(); const os = await p.locator('#opts button').count();
      for (let o = 0; o < os; o++) { await p.locator('#opts button').nth(o).click(); await p.waitForTimeout(90);
        for (const d of ['phone', 'desk']) { const x = p.locator(`#dev [data-d=${d}]`); if (await x.isVisible()) { await x.click(); await p.waitForTimeout(160); }
          const tag = `[shell ${v + 1}.${o + 1} ${d} ${w}${dark ? ' dark' : ''}]`, on = await p.locator('#opts [aria-pressed=true]').count(); await read(p, tag, w === 390); add('shell', 1);
          if (on !== 1 || await p.locator('#opts button').nth(o).getAttribute('aria-pressed') !== 'true') fail('shell', tag + ' the button pressed is not the one shown');
          const f = p.frames()[1], st = await f.evaluate(() => [document.body.dataset.ok, document.documentElement.dataset.theme]); if (!st[0]) fail('shell', tag + ' is empty'); if (st[1] !== (dark ? 'dark' : 'light')) fail('shell', tag + ' is in the wrong light'); } } }
    await p.context().close(); });
  // 3. options change in place: the frame and the line being read stay where they are
  if (want('place')) for (const w of [390, 1440]) for (const [v, at, sel] of [['depth', 0, '#n443'], ['depth', 1, '.part [lang=grc]'], ['neighbours', 0, '#n443'], ['neighbours', 1, '.part [lang=grc]'], ['chapters', 0, '[data-l="430a17"]']]) jobs.push(async () => {
    const p = await open(`index.html#${v}-${v === 'chapters' ? 3 : 1}`, w, 0), f = p.frames()[1]; await f.waitForFunction(() => document.body && document.body.dataset.ok); await p.waitForTimeout(500);
    await f.evaluate(([s, a]) => { const e = document.querySelector(s); scrollTo(0, a ? 40 : e.getBoundingClientRect().top + scrollY - 200); }, [sel, at]); await p.waitForTimeout(80);
    const where = async () => [await f.evaluate(s => document.querySelector(s).getBoundingClientRect().top, sel), ...Object.values(await p.locator('#stage iframe').boundingBox())];
    const a = await where(), look = async () => (await p.locator('#stage').screenshot()).toString('base64'), seen = new Set([await look()]);
    for (const o of v === 'chapters' ? [3, 2] : [1, 2, 0]) { await p.locator('#opts button').nth(o).click(); await p.waitForTimeout(140); const z = await where(); add('place', 1);
      if (!at || v === 'neighbours') if (Math.abs(a[0] - z[0]) > 1) fail('place', `${v} ${w}: ${sel} moved ${Math.round(z[0] - a[0])}px`); if (a.slice(1).some((x, i) => Math.abs(x - z[i + 1]) > .5)) fail('place', `${v} ${w}: the frame moved`); seen.add(await look()); }
    if (seen.size < (v === 'chapters' ? 2 : 3)) fail('place', `${v} ${w}: the options look the same`); await p.context().close(); });
  // 3b. levels: on a desktop the rail indents every level by one step; in the text no heading is indented, and no two levels look alike
  if (want('levels')) for (const w of [390, 1440]) for (const d of ['size', 'face', 'full']) jobs.push(async () => { const p = await open(`app.html?depth=${d}&near=names#lecture/2.16`, w, 0);
    const o = await p.evaluate(phone => { const bad = [], look = {}, left = new Set(), rail = {}; let n = 0;
      document.querySelectorAll('.dh').forEach(e => { const s = getComputedStyle(e), k = [s.fontFamily, s.fontSize, s.fontWeight, s.fontStyle, s.color].join(), r = e.dataset.r; n++; left.add(e.getBoundingClientRect().left + parseFloat(s.paddingLeft)); if (look[r] && look[r] !== k) bad.push('level ' + r + ' has two looks'); look[r] = k; });
      const v = Object.values(look); if (new Set(v).size < v.length) bad.push('two levels look alike'); if (v.length < 8) bad.push('only ' + v.length + ' levels seen'); if (left.size !== 1) bad.push('a heading in the text is indented');
      if (!phone) { document.querySelectorAll('#cur .sr').forEach(e => { n++; (rail[e.dataset.lv] = rail[e.dataset.lv] || new Set()).add(parseFloat(getComputedStyle(e).paddingLeft)); }); const x = Object.keys(rail).sort((a, b) => a - b).map(q => [...rail[q]]); if (x.length < 8 || x.some(q => q.length > 1) || x.some((q, i) => i && q[0] <= x[i - 1][0])) bad.push('the rail does not indent every level'); }
      return { n, bad }; }, w < 500);
    add('levels', o.n); o.bad.forEach(x => fail('levels', `${d} ${w}: ${x}`)); await p.context().close(); });
  // 4. every link on every page, followed until no new one turns up
  if (want('links')) for (const w of [390, 1440]) jobs.push(async () => {
    const p = await open('app.html#index', w, 0);
    const o = await p.evaluate(async () => { const done = new Set(), dead = []; let q = ['#index', '#under', '#reader/1.1', '#one/themistius/402a1'];
      while (q.length) { const h = q.pop(); if (done.has(h)) continue; done.add(h);
        if (/^#u-/.test(h)) { if (!document.querySelector(h) && location.hash.startsWith('#under')) dead.push(h); continue; }
        if (decodeURIComponent(location.hash) !== h) { const c = new Promise(r => addEventListener('hashchange', r, { once: true })); location.hash = h; await c; }
        const [v, a, x] = h.slice(1).split('/'); if (document.body.dataset.ok !== h.slice(1) || document.querySelector('[data-dead]')) dead.push(h);
        else if (v === 'lecture' && x && !document.getElementById('n' + x)) dead.push(h + ' (no such paragraph)'); else if (v === 'one' && h.split('/')[3] && !document.getElementById(h.split('/')[3])) dead.push(h + ' (no such note)');
        document.querySelectorAll('a').forEach(e => { const g = e.getAttribute('href'); if (!g || g[0] !== '#' || g === '#') dead.push('link to nowhere: ' + g + ' on ' + h); else if (!done.has(g)) q.push(g); }); }
      return { n: done.size, dead }; });
    add('links', o.n); o.dead.forEach(x => fail('links', w + ' ' + x)); await p.context().close(); });
  // 5. from every part of the division to its lecture, and back to the same place
  if (want('round')) jobs.push(async () => { const p = await open('app.html#division', 1440, 0);
    const o = await p.evaluate(async () => { const { DA, N, L } = VIEWS, bad = []; let n = 0; const to = async h => { if (location.hash === h) return; const c = new Promise(r => addEventListener('hashchange', r, { once: true })); location.hash = h; await c; };
      for (const d of DA.division) { if (d.id === 'W') continue; await to(L.div(d.id)); const go = document.querySelector('.pv .go'); if (!go) { bad.push(d.id + ' has no way to its lecture'); continue; } await to(go.getAttribute('href')); n++;
        const back = document.querySelector('[data-todiv]').getAttribute('href').slice(10).replace(/-/g, '.'); let x = N[back]; while (x && x !== d) x = x.up; if (!x) bad.push(d.id + ' came back at ' + back);
        if (!document.querySelector('.side [aria-current=true]')) bad.push(d.id + ' is not marked in the contents'); }
      return { n, bad }; });
    add('round', o.n); o.bad.forEach(x => fail('round', x)); await p.context().close(); });
  // 6. no note is made up: each is, word for word, in D's data; and each stands in 402a1–403a2
  if (want('notes')) jobs.push(async () => { const p = await open('app.html#index', 1440, 0), here = await p.evaluate(() => VIEWS.NOTES.map(x => [x.id, x.by, x.orig, x.en, x.from, x.to]));
    const D = fs.readFileSync(path.join(REPO, 'docs/mockups/2026-11-30-commentary-compare/data/commentary.json'), 'utf8'), flat = new Set(); (function w(o){ if (typeof o === 'string') flat.add(o.replace(/\s+/g, ' ').trim()); else if (o && typeof o === 'object') Object.values(o).forEach(w); })(JSON.parse(D)); const all = [...flat].join('\n');
    here.filter(x => x[1] !== 'aquinas').forEach(([id, , g, e, f, t]) => { for (const y of [g, e]) for (const k of (y || '').split(/\n+/)) { add('notes', 1); if (!k.trim() || !all.includes(k.replace(/\s+/g, ' ').trim())) fail('notes', id + ' is not in D: ' + k.slice(0, 40)); } if (!/^402|^403a[12]$/.test(f) || !/^402|^403a[12]$/.test(t)) fail('notes', id + ' stands outside 402a1–403a2'); });
    await p.context().close(); });
  let i = 0; await Promise.all([...Array(Math.min(8, os.cpus().length * 2))].map(async () => { while (i < jobs.length) { const j = jobs[i++]; try { await j(); } catch (e) { fail('errors', e.message.split('\n')[0]); } } }));
  await b.close(); s.close(); return { bad, n };
}
const SAY = { errors: 'pages opened without an error', overlap: 'pieces of text, none on another', side: 'pages and boxes, none scrolling sideways', contrast: 'pieces of text, all readable', tap: 'things to tap at 390 px, all 44 px', shell: 'settings of the buttons', place: 'switches in place', levels: 'headings and rail rows, each level its own', links: 'links followed', round: 'parts to their lecture and back', notes: 'paragraphs of notes, all from D' };
(async () => {
  if (process.argv[2] !== '--prove') { const { bad, n } = await run(HERE, process.argv[2]); let ko = 0;
    for (const k of Object.keys(SAY)) { if (process.argv[2] && !(k in n) && !bad[k]) continue; const f = [...bad[k] || []]; if (!n[k]) f.push('looked at nothing'); if (f.length) ko++; console.log(`${f.length ? 'FAIL' : 'ok  '} ${k}: ${n[k] || 0} ${SAY[k]}`); f.slice(0, 14).forEach(x => console.log('       ' + x)); if (f.length > 14) console.log(`       and ${f.length - 14} more`); }
    process.exit(ko ? 1 : 0); }
  // break one thing at a time; with names after it, only those
  const css = s => d => fs.appendFileSync(path.join(d, 'app.css'), '\n' + s), sub = (f, a, z) => d => { const p = path.join(d, f), t = fs.readFileSync(p, 'utf8'); if (!t.includes(a)) throw Error('nothing to break: ' + a); fs.writeFileSync(p, t.replace(a, z)); };
  const BREAK = [['pages', 'overlap', css('.tr{grid-template-columns:minmax(0,1fr) 68px 40px 142px!important}')], ['pages', 'side', css('.pg1{min-width:1600px}')], ['pages', 'tap', css('.ib{height:30px!important}')], ['pages', 'contrast', css(':root{--mid:#9a9992!important}')],
    ['pages', 'errors', sub('app.html', '<script src="data/aquinas.js"></script>', '')], ['shell', 'shell', sub('index.html', "'index', {}]", "'indexx', {}]")], ['place', 'place', sub('app.js', "scrollTo(0, e.getBoundingClientRect().top + scrollY - y);", 'scrollTo(0, 0);')],
    ['levels', 'levels', css('.dh.l7{font:500 16.5px/1.35 var(--ui)!important}')], ['links', 'links', sub('app.js', "`#chapter/${c}`", "`#chapter/${c === '2.9' ? '2.99' : c}`")], ['round', 'round', sub('app.js', "a.href = L.div(leaf.id)", "a.href = L.div('I')")], ['notes', 'notes', sub('data/notes.js', 'soul', 'sole')]];
  const res = await Promise.all(BREAK.filter(x => !process.argv[3] || process.argv.slice(3).includes(x[1])).map(async ([part, k, f]) => { const d = fs.mkdtempSync(path.join(os.tmpdir(), 'cv-')); for (const x of ['index.html', 'app.html', 'app.css', 'app.js', 'data']) fs.cpSync(path.join(HERE, x), path.join(d, x), { recursive: true }); f(d);
    const { bad } = await run(d, part, 1); fs.rmSync(d, { recursive: true }); return [k, bad[k] ? [...bad[k]][0] : null]; }));
  res.forEach(([k, m]) => console.log(m ? `ok   ${k} fails when broken: ${m}` : `FAIL ${k} did not notice`)); process.exit(res.every(r => r[1]) ? 0 : 1);
})();
