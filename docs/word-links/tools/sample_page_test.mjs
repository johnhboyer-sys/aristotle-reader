// Taps every Greek word on every card of a check page (sample_page.py) at a phone, a phone on its side and a desktop.
//   node docs/word-links/tools/sample_page_test.mjs <page.html> [folder for pictures] [one size, as 390x844; run the five side by side] [1 or 2, half the cards]
import { createRequire } from 'module';
const { chromium } = createRequire('/opt/x.js')('playwright'); const [file, pics, only, half] = process.argv.slice(2);
const b = await chromium.launch(); let bad = 0;
await Promise.all([[390, 844], [390, 664], [844, 390], [714, 402], [1280, 800]].filter(q => !only || q.join('x') === only).map(async ([w, h]) => {
  const p = await b.newPage({ viewport: { width: w, height: h }, hasTouch: w < 900, isMobile: w < 900, deviceScaleFactor: 1 });
  p.on('pageerror', e => { bad++; console.log('ERR', w, e.message); });
  await p.addInitScript(() => { const m = {}; window.saved = m; window.writes = 0; window.claude = { use: async () => ({ doc: x => ({ set: async v => { m[x] = v; window.writes++; } }), collection: () => ({ get: async () => ({ docs: [{ id: JSON.parse(document.getElementById('d').textContent).items[0].id, data: () => ({ v: 'right' }) }] }) }) }) }; });
  await p.goto('file://' + file, { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(500);
  const first = await p.textContent('#start'); await p.click('#start'); await p.click('#back');
  const r = { taps: 0, noPopup: [], covered: [], tall: [], wrongLit: [], greekHidden: 0, noText: [], judgedLost: [], notRestored: [], recorded: 0, wide: 0, none: 0, outside: 0, minTap: 99 };
  if (half === "2") for (let c = 1; c <= 20; c++) await p.click("#next");
  for (let c = half === "2" ? 21 : 1; c <= (half === "1" ? 20 : 40); c++) {
    if (pics && (c === 1 || c === 5)) await p.screenshot({ path: `${pics}/s-${w}x${h}-${c}.png` });
    const words = p.locator('#g .w'), n = await words.count();
    const start = await p.evaluate(() => [...document.querySelectorAll('#e span')].map(s => s.className + s.textContent).join('|'));
    for (let i = 0; i < n; i++) {
      // a real tap: the page scrolls to the word as a reader would, and the word must be the thing under the finger
      await p.evaluate(i => { const e = document.querySelectorAll('#g .w')[i]; const q = e.getClientRects()[0], top = document.querySelector('#pop').hidden ? '#bar' : '#pop', lim = document.querySelector(top).getBoundingClientRect().top; if (q.top < 0 || q.bottom > lim) scrollBy(0, q.top - 60); }, i);
      const at = await p.evaluate(i => { const q = document.querySelectorAll('#g .w')[i].getClientRects()[0]; return [q.left + q.width / 2, q.top + q.height / 2, q.height]; }, i); r.minTap = Math.min(r.minTap, at[2]);
      await (w < 900 ? p.touchscreen.tap(at[0], at[1]) : p.mouse.click(at[0], at[1]));
      const s = await p.evaluate(i => {
        const D = self.data ??= JSON.parse(document.getElementById('d').textContent), x = D.items[parseInt(document.getElementById('n').textContent) - 1];
        const pop = document.getElementById('pop'), W = document.querySelectorAll('#g .w'), U = x.u[x.g[i][2]], pt = pop.hidden ? 0 : pop.getBoundingClientRect().top;
        const lit = [...document.querySelectorAll('#e span')], rects = lit.flatMap(e => [...e.getClientRects()]);
        const top = Math.min(...rects.map(q => q.top)), bot = Math.max(...rects.map(q => q.bottom)), g = W[i].getClientRects()[0];
        const want = ['l', 'o', 's'].map((c, k) => U[k + 1].map(n => x.e[n][0]).sort().join(' ')).join('|');
        const got = ['l', 'o', 's'].map(c => lit.filter(e => e.className === c).flatMap(e => e.textContent.match(/[A-Za-z’'-]+/g)).sort().join(' ')).join('|');
        const mates = [...W].flatMap((e, j) => e.classList.contains('mate') || e.classList.contains('on') ? [j] : []).join();
        return { id: x.id + ' ' + W[i].textContent, shown: !pop.hidden && W[i].classList.contains('on'), text: document.querySelectorAll('#pc .c h3').length && document.querySelector('#pc .c i'), none: !rects.length, note: !document.getElementById('pn').hidden,
          covered: rects.length && (top < 0 || bot > pt), tall: bot - top > innerHeight - 150, told: document.getElementById('pn').textContent.includes('runs past'), ok: want === got && mates === [...U[0]].sort((a, b) => a - b).join(), greek: g.top >= 0 && g.bottom <= pt, judged: document.querySelectorAll('.t .src').length === x.u[x.k][0].length, wide: document.documentElement.scrollWidth > innerWidth };
      }, i);
      r.taps++; if (!s.shown) r.noPopup.push(s.id); if (!s.text) r.noText.push(s.id); if (s.none) { r.none++; if (!s.note) r.noText.push('no note ' + s.id); }
      if (s.covered) (s.tall && s.told ? r.tall : r.covered).push(s.id); if (!s.ok) r.wrongLit.push(s.id); if (!s.greek) r.greekHidden++; if (!s.judged) r.judgedLost.push(s.id); r.wide += s.wide;
      if (pics && c === 5 && i === 30) await p.screenshot({ path: `${pics}/s-${w}x${h}-tap.png` });
    }
    // close it two ways: the button, and the same word again
    if (c % 2) await p.click('#px'); else { await p.evaluate(() => document.querySelector('#g .w.on').click()); }
    const end = await p.evaluate(() => [document.getElementById('pop').hidden, [...document.querySelectorAll('#e span')].map(s => s.className + s.textContent).join('|'), document.querySelectorAll('.mate,.on').length]);
    if (!end[0] || end[1] !== start || end[2]) r.notRestored.push(c);
    await p.click('#next');
  }
  r.recorded = await p.evaluate(() => window.writes); if (half !== '1') { await p.click('#back'); } await p.click('#wrong'); await p.waitForTimeout(80); await p.click('#w-miss'); await p.waitForTimeout(80);
  const writes = await p.evaluate(() => JSON.stringify(window.saved));
  for (const k of ['noPopup', 'covered', 'wrongLit', 'noText', 'judgedLost', 'notRestored']) bad += r[k].length; bad += r.recorded + r.wide;
  console.log(w + 'x' + h, first, JSON.stringify(r, (k, v) => Array.isArray(v) ? v.length ? [v.length, ...new Set(v)].slice(0, 5) : 0 : v), writes); if (!r.taps) bad++;
})); await b.close(); console.log(bad ? 'FAILED ' + bad : 'all passed'); process.exit(bad ? 1 : 0);
