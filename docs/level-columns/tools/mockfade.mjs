import { chromium, webkit } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
import fs from 'fs'; import path from 'path';
const OUT = '/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/site-design/out/level-Pol-1';
const type = f => ({ '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json' }[path.extname(f)] || 'application/octet-stream');
for (const E of ['chromium', 'webkit']) {
  const b = E === 'webkit' ? await webkit.launch() : await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  await ctx.route('http://mock.test/**', r => { const f = path.join(OUT, decodeURIComponent(new URL(r.request().url()).pathname)); return fs.existsSync(f) ? r.fulfill({ body: fs.readFileSync(f), contentType: type(f) }) : r.fulfill({ status: 404, body: '' }); });
  await ctx.route(/^https:\/\//, r => r.abort());
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://mock.test/index.html'); await p.waitForTimeout(3000);
  const r = await p.evaluate(async () => {
    const fol = [...document.querySelectorAll('.wl-fol')]; let shown = 0, checked = 0;
    for (let y = 0; y < document.documentElement.scrollHeight; y += 400) {
      scrollTo(0, y); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      for (const f of fol) { const a = +getComputedStyle(f, '::after').opacity, bfr = +getComputedStyle(f, '::before').opacity; checked++; if (a > 0 || bfr > 0) shown++; }
    }
    return { followers: fol.length, withData: fol.filter(f => f.dataset.lc !== undefined).length, checked, shown };
  });
  console.log(E, JSON.stringify(r), errs.slice(0, 2));
  await p.screenshot({ path: `mockfade-${E}.png` });
  await b.close();
}
