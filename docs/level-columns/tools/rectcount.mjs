import { chromium } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
for (const w of ['Meta/book/1', 'EN/book/1']) {
  const p = await b.newPage({ viewport: { width: 844, height: 390 } });
  await p.addInitScript(() => {
    localStorage.setItem('reader-view', 'both');
    window.__n = { el: 0, range: 0, elMs: 0, rangeMs: 0 };
    for (const [proto, k] of [[Element.prototype, 'el'], [Range.prototype, 'range']]) {
      const f = proto.getBoundingClientRect;
      proto.getBoundingClientRect = function () { const t = performance.now(); const r = f.call(this); window.__n[k + 'Ms'] += performance.now() - t; window.__n[k]++; return r; };
    }
  });
  await p.goto(`http://127.0.0.1:4391/${w}/`, { waitUntil: 'networkidle' }); await p.waitForTimeout(2000);
  await p.evaluate(() => { for (const k in window.__n) window.__n[k] = 0; });
  await p.setViewportSize({ width: 800, height: 390 }); await p.waitForTimeout(2500);
  const n = await p.evaluate(() => window.__n);
  console.log(w, `elements ${n.el} calls ${n.elMs.toFixed(0)} ms, ranges ${n.range} calls ${n.rangeMs.toFixed(0)} ms`);
  await p.close();
}
await b.close();
