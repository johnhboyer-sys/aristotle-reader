import { chromium, webkit } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
for (const E of ['chromium', 'webkit']) {
  const b = E === 'webkit' ? await webkit.launch() : await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const p = await b.newPage({ viewport: { width: 1280, height: 800 }, reducedMotion: 'reduce' });
  await p.addInitScript(() => { localStorage.setItem('reader-view', 'both'); localStorage.setItem('reader-level', '1'); }); // reduced motion starts with levelling off: switch it on
  await p.goto('http://127.0.0.1:4391/EN/book/1/', { waitUntil: 'networkidle' }); await p.waitForTimeout(2500);
  const r = await p.evaluate(async () => {
    const c = [...document.querySelectorAll('.lc-follower > .lc-content')][6]; const row = c.closest('.lc-row');
    const out = [];
    for (const f of [0.3, 0.5, 0.7]) { const q = row.getBoundingClientRect(); scrollTo(0, q.top + scrollY + q.height * f - 300); await new Promise(x => requestAnimationFrame(() => requestAnimationFrame(x))); out.push(Math.round(new DOMMatrix(getComputedStyle(c).transform).m42)); }
    return out;
  });
  console.log(E, 'reduced motion: follower slide at 30/50/70% of a row:', r.join(' '));
  await b.close();
}
