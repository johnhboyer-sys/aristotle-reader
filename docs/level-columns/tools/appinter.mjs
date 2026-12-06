import { chromium } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
const styled = p => p.evaluate(() => [...document.querySelectorAll('.english-col, .greek-col, .english-col > *, .greek-col > *')].filter(e => getComputedStyle(e).transform !== 'none' || getComputedStyle(e).animationName !== 'none' || e.style.height).length);
async function page(w, h, view, q = '') {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, isMobile: w < 900, hasTouch: w < 900 });
  await ctx.addInitScript(v => { localStorage.setItem('reader-view', v); localStorage.removeItem('reader-level'); }, view);
  const p = await ctx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message));
  await p.goto(`http://127.0.0.1:4391/Pol/book/1/${q}`, { waitUntil: 'networkidle', timeout: 120000 }); await p.waitForTimeout(2500); return p;
}
// layouts that must be left alone
for (const [w, h, v, q, label] of [[390, 844, 'both', '', 'phone upright, Both'], [1280, 800, 'greek', '', 'Greek only'], [1280, 800, 'english', '', 'English only'], [1280, 800, 'both', '?trans=compare', 'compare'], [844, 390, 'both', '', 'phone sideways, Both'], [1280, 800, 'both', '', 'desktop, Both']]) {
  const p = await page(w, h, v, q);
  const stacked = await p.evaluate(() => { const r = document.querySelector('.seg-row[data-chapter]'); const g = r?.querySelector('.greek-col')?.getBoundingClientRect(), e = r?.querySelector('.english-col')?.getBoundingClientRect(); return g && e ? Math.abs(g.left - e.left) < 5 : null; });
  console.log(label.padEnd(22), 'stacked', stacked, '| styled elements', await styled(p), p.errs.length ? 'ERRORS ' + p.errs.join('|') : '');
  await p.close();
}
// clicks keep their place (desktop and sideways phone)
for (const [w, h] of [[1280, 800], [844, 390]]) {
  const p = await page(w, h, 'both');
  await p.evaluate(() => scrollTo(0, document.documentElement.scrollHeight * 0.4)); await p.waitForTimeout(400);
  const pick = sel => p.evaluate(s => { const els = [...document.querySelectorAll(s)].filter(e => { const r = e.getBoundingClientRect(); return r.top > innerHeight * 0.45 && r.bottom < innerHeight - 30 && r.width > 0; }); const e = els[Math.floor(els.length / 2)]; if (!e) return null; e.dataset.k = 'x'; const r = e.getBoundingClientRect(); return [r.left + 3, r.top + r.height / 2, r.top]; }, sel);
  const top = () => p.evaluate(() => document.querySelector('[data-k="x"]').getBoundingClientRect().top);
  for (const [sel, what] of [['.english-col .overlay-prose .bk-seg', 'English text (English leads)'], ['.greek-col .tok', 'Greek token (Greek leads, panel opens)']]) {
    const r = await pick(sel); if (!r) { console.log(w, what, 'nothing to click'); continue; }
    await p.mouse.click(r[0], r[1]); await p.waitForTimeout(700);
    console.log(`${w}x${h} click ${what}: top ${Math.round(r[2])} -> ${Math.round(await top())}`);
    const x = await p.$('.b-side .b-x'); if (x) { await x.click(); await p.waitForTimeout(700); console.log(`${w}x${h}   panel closed: top -> ${Math.round(await top())}`); }
    await p.evaluate(() => { const e = document.querySelector('[data-k="x"]'); if (e) delete e.dataset.k; });
  }
  console.log(`${w}x${h} Aa has the setting:`, await p.evaluate(() => { document.querySelector('[data-reader-aa], .b-aab, button[aria-label*="Aa"], button[aria-label*="settings" i]')?.click(); return new Promise(r => setTimeout(() => r(!!document.evaluate("//label[contains(., 'Level columns')]", document, null, 9, null).singleNodeValue), 400)); }), p.errs.length ? 'ERRORS ' + p.errs.join('|') : '');
  await p.close();
}
await b.close();
