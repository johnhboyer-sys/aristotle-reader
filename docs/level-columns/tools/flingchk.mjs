// Scroll 8 px a frame for 3 s from page open (the anchors arrive mid-scroll); count frames where the page moved by
// anything but our own step (setup's place-keeping scrollBy would show here, and on a phone it stops a fling dead).
import { chromium } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
for (const w of ['Pol/book/1', 'EN/book/1']) {
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  await p.addInitScript(() => {
    localStorage.setItem('reader-view', 'both');
    window.__jumps = []; let last = null, frames = 0; window.__calls = []; const orig = window.scrollBy.bind(window);
    window.scrollBy = (...a) => { if (typeof a[0] === 'object') window.__calls.push([frames, Math.round(a[0].top)]); return orig(...a); };
    const step = () => {
      if (document.readyState !== 'loading') {
        if (last !== null && Math.abs(scrollY - last) > 0.5) window.__jumps.push(Math.round(scrollY - last));
        if (frames++ < 300) { scrollBy(0, 8); last = scrollY; } else last = null;
      }
      if (frames < 300) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });
  await p.route('**/level/**', async r => { await new Promise(x => setTimeout(x, 1500)); await r.continue(); });
  await p.goto(`http://127.0.0.1:4391/${w}/`, { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(6000);
  console.log(w, 'unexpected moves during the scroll:', JSON.stringify(await p.evaluate(() => window.__jumps)), 'setup scrollBy [frame, px]:', JSON.stringify(await p.evaluate(() => window.__calls)), 'levelled', await p.evaluate(() => document.querySelectorAll('.lc-follower').length));
  await p.close();
}
await b.close();
