import { chromium, webkit } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
for (const E of ['chromium', 'webkit']) {
  const b = E === 'webkit' ? await webkit.launch() : await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  for (const [url, id] of [['/Pol/book/1/#1255a1', 'L1255a-1'], ['/Pol/book/1/?loc=1256b:20', 'L1256b-20'], ['/Cat/book/1/?loc=12b:5', 'L12b-5'], ['/Cat/book/1/#11a20', 'L11a-20']]) {
    const out = [];
    for (const on of [false, true]) {
      const ctx = await b.newContext({ viewport: { width: 1280, height: 800 } });
      await ctx.addInitScript(o => { localStorage.setItem('reader-view', 'both'); if (o) localStorage.removeItem('reader-level'); else localStorage.setItem('reader-level', '0'); }, on);
      const p = await ctx.newPage(); await p.goto('http://127.0.0.1:4391' + url, { waitUntil: 'networkidle', timeout: 180000 }); await p.waitForTimeout(3500);
      out.push(`${on ? 'on' : 'off'} top ${await p.evaluate(id => Math.round(document.getElementById(id)?.getBoundingClientRect().top ?? NaN), id)} (levelled rows ${await p.evaluate(() => document.querySelectorAll('.lc-follower').length)})`);
      await ctx.close();
    }
    console.log(E, url, out.join(' | '));
  }
  await b.close();
}
