import { chromium } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
for (const w of ['Pol/book/1', 'EN/book/1', 'EN/book/3', 'Cat/book/1', 'Meta/book/1', 'Phys/book/2', 'DA/book/2', 'Poet/book/1', 'Top/book/1', 'Rh/book/1']) {
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
  await p.addInitScript(() => localStorage.setItem('reader-view', 'both'));
  const r = await p.goto(`http://127.0.0.1:4391/${w}/`, { waitUntil: 'networkidle', timeout: 180000 }).catch(e => null); await p.waitForTimeout(2500);
  console.log(w.padEnd(12), r?.status(), await p.evaluate(() => `rows ${document.querySelectorAll('.seg-row').length} levelled ${document.querySelectorAll('.lc-follower').length}`));
  await p.close();
}
await b.close();
