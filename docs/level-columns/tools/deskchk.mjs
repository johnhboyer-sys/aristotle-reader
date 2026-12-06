import { chromium, webkit } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
import fs from 'fs'; import path from 'path';
const W = '/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns';
const types = { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html', '.json': 'application/json', '.woff2': 'font/woff2', '.woff': 'font/woff', '.svg': 'image/svg+xml', '.png': 'image/png' };
for (const E of ['chromium', 'webkit']) {
  const b = E === 'webkit' ? await webkit.launch() : await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  for (const rm of ['no-preference', 'reduce']) {
    const ctx = await b.newContext({ viewport: { width: 1400, height: 900 }, reducedMotion: rm });
    await ctx.route('http://d.test/**', r => {
      let u = new URL(r.request().url()).pathname;
      const f = u.startsWith('/data/') ? path.join(W, 'build/dist', u.slice(6)) : path.join(W, 'desktop/dist', u === '/' ? 'index.html' : u);
      if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) return r.fulfill({ status: 404, body: '' });
      return r.fulfill({ body: fs.readFileSync(f), contentType: types[path.extname(f)] ?? 'application/octet-stream' });
    });
    await ctx.addInitScript(() => { localStorage.setItem('desktop-loc', JSON.stringify({ work: 'Pol', book: 1 })); localStorage.setItem('reader-view', 'both'); });
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto('http://d.test/'); await p.waitForTimeout(4000);
    const r = await p.evaluate(async () => {
      const rows = document.querySelectorAll('.seg-row').length, lc = document.querySelectorAll('.lc-row').length;
      const c = [...document.querySelectorAll('.lc-follower > .lc-content')][4];
      const ys = [];
      if (c) { const row = c.closest('.lc-row'); for (const f of [0.3, 0.6]) { const q = row.getBoundingClientRect(); scrollTo(0, q.top + scrollY + q.height * f - 300); await new Promise(x => requestAnimationFrame(() => requestAnimationFrame(x))); ys.push(Math.round(new DOMMatrix(getComputedStyle(c).transform).m42)); } }
      const fol = document.querySelector('.lc-follower'); const bg = fol ? getComputedStyle(fol, '::after').backgroundImage.slice(0, 60) : '';
      return { rows, lc, ys, bg };
    });
    // the sidebar switch
    await p.evaluate(() => window.dispatchEvent(new CustomEvent('toggle-settings'))); await p.waitForTimeout(500);
    const sw = await p.evaluate(() => { const i = document.querySelector('.settings-sidebar input[aria-label="Level columns"]'); return i ? i.checked : 'absent'; });
    console.log(E, rm, JSON.stringify({ ...r, switch: sw }), errs.slice(0, 2));
    if (E === 'chromium' && rm === 'no-preference') await p.screenshot({ path: 'desk-sidebar.png' });
    await ctx.close();
  }
  await b.close();
}
