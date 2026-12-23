/* node questions/check.cjs OUT [SHOTS]   the finished pages: pictures load and switch in place, nothing runs sideways, a tap says saved only when it is */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), http = require('http');
const [OUT, SH] = process.argv.slice(2), qs = fs.readdirSync(OUT).filter(x => /^q(\d\w?|en)$/.test(x)); let bad = 0, n = 0;
if (!qs.length) { console.log('FAIL nothing to check'); process.exit(1); }
const ok = (c, m) => { n++; if (!c) { bad++; console.log('FAIL', m); } };
const fake = mode => { let v = JSON.parse(sessionStorage.v || 'null'), ls = []; const snap = () => ({ exists: !!v, data: () => v, metadata: { fromCache: false, hasPendingWrites: false } });
  const doc = { onSnapshot: f => { ls.push(f); setTimeout(() => f(snap()), 30); }, get: async () => snap(), set: async x => { if (mode === 'fail') throw { code: 'unavailable' }; if (mode === 'lost') return; v = x; sessionStorage.v = JSON.stringify(x); ls.forEach(f => f(snap())); } };
  window.claude = { use: async () => mode === 'none' ? null : { doc: p => { window.PATH = p; return doc; } } }; };
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(OUT, q.url.split(/[?#]/)[0]); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': f.endsWith('html') ? 'text/html' : 'image/webp' }); r.end(d); }); }).listen(0); const at = 'http://localhost:' + srv.address().port;
  const b = await chromium.launch();
  const one = async (q, w, th) => { const c = await b.newContext({ viewport: { width: w, height: w < 500 ? 740 : 900 }, colorScheme: th, isMobile: w < 500, hasTouch: w < 500, deviceScaleFactor: 1 }), p = await c.newPage(), id = `${q} ${w} ${th}`;
    p.on('pageerror', e => ok(0, id + ' ' + e.message)); p.on('response', r => r.url().startsWith(at) && r.status() > 399 && !/favicon/.test(r.url()) && ok(0, id + ' ' + r.url()));
    await p.addInitScript(fake, 'ok'); await p.goto(`${at}/${q}/index.html`, { waitUntil: 'load' }); await p.waitForTimeout(500);
    const ks = await p.$$eval('[data-t]', a => a.map(b => b.dataset.t)); ok(ks.length > 1, id + ' has options'); let y0 = null; const seen = new Set();
    for (const k of ks) { await p.click(`[data-t=${k}]`); await p.waitForTimeout(80);
      const r = await p.evaluate(() => { const o = document.querySelector('.opt:not([hidden])'), im = [...o.querySelectorAll('img')].filter(i => i.offsetWidth), figs = [...o.querySelectorAll('figure')], a = im[0].getBoundingClientRect(); return { two: figs.every(f => { const v = [...f.querySelectorAll('img')].filter(i => i.offsetWidth).map(i => i.dataset.v + (i.src.includes('-' + i.dataset.v + '-') ? '' : ' wrong')).join(); return v === (innerWidth < 900 ? 'p,d' : 'd'); }), ys: im.map(i => Math.round(i.getBoundingClientRect().top + scrollY)), k: o.dataset.k, n: document.querySelectorAll('.opt:not([hidden])').length, y: a.top + scrollY, w: a.width, h: a.height, src: im[0].src, good: im.every(i => i.complete && i.naturalWidth > 0 && Math.abs(i.naturalWidth / i.naturalHeight / (i.clientWidth / i.clientHeight) - 1) < .02), side: document.documentElement.scrollWidth - innerWidth, tap: [...document.querySelectorAll('button')].filter(b => b.offsetWidth).every(b => b.getBoundingClientRect().height >= 44 && b.getBoundingClientRect().width >= 44) }; });
      ok(r.k === k && r.n === 1, id + ' shows ' + k); ok(r.two, `${id} ${k} phone and laptop pictures`);
      if (w < 900) { const g = await p.evaluate(() => { const b = document.querySelector('.opt:not([hidden]) .big'); b.click(); return new Promise(r => setTimeout(() => { const i = document.querySelector('#zi'), d = document.querySelector('#zoom'), c = document.querySelector('#shut').getBoundingClientRect(); r({ open: d.open, w: i.getBoundingClientRect().width, src: i.src === b.firstElementChild.src, more: d.scrollWidth > innerWidth + 200, close: c.width >= 44 && c.height >= 44 && c.right <= innerWidth && c.bottom <= innerHeight }); }, 150)); });
        ok(g.open && g.w > 1000 && g.src && g.more && g.close, `${id} ${k} enlarges ${JSON.stringify(g)}`); if (SH && k === 'A' && th === 'light') await p.screenshot({ path: `${SH}/${q}-${w}-big.png` });
        await p.click('#shut'); ok(!(await p.evaluate(() => document.querySelector('#zoom').open)) && (await p.textContent('#go')).startsWith('Choose'), `${id} ${k} closes and saves nothing`); }
      if (y0 && w < 900) ok(Math.abs(y0.ys[1] - r.ys[1]) < 2, `${id} ${k} laptop picture moved`); ok(r.good, `${id} ${k} pictures`); ok(r.side <= 0, `${id} ${k} sideways ${r.side}`); ok(r.tap, id + ' tap areas'); ok(r.src.includes(th) && r.src.includes(w < 900 ? '-p-' : '-d-'), id + ' wrong picture');
      if (y0) ok(Math.abs(y0.y - r.y) < 1 && Math.abs(y0.w - r.w) < 1 && Math.abs(y0.h - r.h) < 1, `${id} ${k} moved`); y0 = y0 || r; seen.add(r.src);
      if (SH && th === 'light' ? true : SH && k === 'B') { const top = w < 500; await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${SH}/${q}-${w}-${th}-${k}.png` }); if (k === ks.at(-1)) await p.screenshot({ path: `${SH}/${q}-${w}-${th}-all.png`, fullPage: true }); } }
    ok(seen.size === ks.length, id + ' options share a picture'); await c.close(); };
  const save = async (q, mode) => { const c = await b.newContext({ viewport: { width: 390, height: 740 } }), p = await c.newPage(), id = `${q} save ${mode}`, t = s => p.textContent(s);
    await p.addInitScript(fake, mode); await p.goto(`${at}/${q}/index.html`); await p.waitForTimeout(300); ok(await t('#go') === 'Choose A', id + ' starts empty');
    await p.click('[data-t=B]'); await p.click('#go'); await p.waitForTimeout(300); const g = await t('#go'), s = await t('#say');
    if (mode === 'ok') { ok(g === 'Saved: B', id + ' ' + g); ok(await p.evaluate(() => PATH) === 'answers/choice', id + ' path'); const z = await p.$$eval('[data-t]', a => a.map(b => b.dataset.t).filter(x => x !== 'B').at(-1)); await p.click(`[data-t=${z}]`); ok(await t('#go') === 'Change to ' + z && (await t('#say')).startsWith('Saved: B'), id + ' change'); await p.click('#go'); await p.waitForTimeout(200); await p.reload(); await p.waitForTimeout(400); ok((await t(await p.evaluate(v => document.querySelector('[aria-pressed=true]').dataset.t === v, z) ? '#go' : '#say')).startsWith('Saved: ' + z), id + ' after a reload'); if (SH) await p.screenshot({ path: `${SH}/${q}-saved.png` }); }
    else { ok(g === 'Choose B' && s.startsWith('Not saved'), `${id} says "${g}" "${s}"`); if (SH && mode === 'fail') await p.screenshot({ path: `${SH}/${q}-fail.png` }); } await c.close(); };
  await Promise.all(qs.flatMap(q => [one(q, 390, 'light'), one(q, 390, 'dark'), one(q, 360, 'light'), one(q, 1440, 'light'), one(q, 1440, 'dark')])); await Promise.all(qs.flatMap(q => ['ok', 'none', 'fail', 'lost'].map(m => save(q, m))));
  /* no two options may look the same in their first picture, on phone or laptop: at least 1 dot in 2,000 must plainly differ */
  const twins = require('child_process').execFileSync('python3', ['-I', '-c', `import sys, glob, os, itertools
from PIL import Image, ImageChops
for q in sys.argv[2:]:
    for v in ('p-light', 'p-dark', 'd-light', 'd-dark'):
        fs = sorted(glob.glob(os.path.join(sys.argv[1], q, '?1-' + v + '.webp'))); im = [Image.open(f).convert('L') for f in fs]
        same = len(fs) < 2 or any(a.size == b.size and sum(ImageChops.difference(a, b).histogram()[60:]) * 2000 < a.width * a.height for a, b in itertools.combinations(im, 2))
        print(q, v, 'same' if same else 'differ')`, OUT, ...qs], { encoding: 'utf8' }).trim().split('\n');
  ok(twins.length === qs.length * 4, 'pictures compared'); twins.forEach(x => ok(x.endsWith('differ'), x + ': two options look the same'));
  await b.close(); srv.close(); console.log(`${qs.length} pages, ${n} checks, ${bad} failed`); process.exit(bad ? 1 : 0);
})();
