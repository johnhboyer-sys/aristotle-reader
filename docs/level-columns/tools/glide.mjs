import { chromium, webkit } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
for (const E of ['chromium', 'webkit']) {
  const b = E === 'webkit' ? await webkit.launch() : await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
  await p.addInitScript(() => localStorage.setItem('reader-view', 'both'));
  await p.goto('http://127.0.0.1:4391/EN/book/1/', { waitUntil: 'networkidle' }); await p.waitForTimeout(2500);
  // a row whose columns differ in length, scrolled so its middle is on screen
  const pt = await p.evaluate(async () => {
    const row = [...document.querySelectorAll('.lc-row')][6]; const r = row.getBoundingClientRect();
    scrollTo(0, r.top + scrollY + r.height / 2 - 400); await new Promise(r => setTimeout(r, 300));
    const rr = row.querySelector('.english-col').getBoundingClientRect();
    window.__g = row.querySelector('.greek-col > .lc-content'); window.__log = [];
    const tick = () => { window.__log.push(Math.round(window.__g.getBoundingClientRect().top * 10) / 10); if (window.__log.length < 40) requestAnimationFrame(tick); };
    window.__start = () => requestAnimationFrame(tick);
    return { x: rr.left + 40, y: 400, before: window.__g.getBoundingClientRect().top };
  });
  await p.evaluate(() => window.__start());
  await p.mouse.click(pt.x, pt.y);
  await p.waitForTimeout(900);
  const log = await p.evaluate(() => window.__log);
  console.log(E, 'before', Math.round(pt.before), 'frames', log.join(' '));
  await b.close();
}
