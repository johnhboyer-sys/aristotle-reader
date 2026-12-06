import { chromium } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
const [W, H] = [390, 844];
const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
await ctx.addInitScript(() => localStorage.setItem('reader-view', 'both'));
const p = await ctx.newPage(); await p.goto('http://127.0.0.1:4391/Pol/book/1/', { waitUntil: 'networkidle', timeout: 180000 }); await p.waitForTimeout(2500);
// find a row edge with the English shifted: scan rows for |t| > 30 px when the row's top is at 12% of the screen
const pick = await p.evaluate(async () => {
  for (const [i, row] of [...document.querySelectorAll('.lc-row')].entries()) {
    const top = row.getBoundingClientRect().bottom + scrollY;
    scrollTo(0, top - innerHeight * 0.62); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    const c = row.querySelector('.lc-follower > .lc-content'); const ty = new DOMMatrix(getComputedStyle(c).transform).m42;
    const end = row.querySelector('.lc-follower').getBoundingClientRect().height - c.scrollHeight; if (ty - end > 30) return { i, ty, end };
  }
  return null;
});
console.log(JSON.stringify(pick)); await p.waitForTimeout(300); await p.screenshot({ path: 'edge4.png', clip: { x: 0, y: H * 0.4, width: W, height: H * 0.45 } });
await b.close();
