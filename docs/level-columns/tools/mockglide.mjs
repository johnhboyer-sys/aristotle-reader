import { chromium, webkit } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
import fs from 'fs'; import path from 'path';
const OUT = '/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production/site-design/out/level-Pol-1';
const type = f => ({ '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json' }[path.extname(f)] || 'application/octet-stream');
for (const E of ['chromium', 'webkit']) {
  const b = E === 'webkit' ? await webkit.launch() : await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const ctx = await b.newContext({ viewport: { width: 1280, height: 800 } });
  await ctx.route('http://mock.test/**', r => { const f = path.join(OUT, decodeURIComponent(new URL(r.request().url()).pathname)); return fs.existsSync(f) ? r.fulfill({ body: fs.readFileSync(f), contentType: type(f) }) : r.fulfill({ status: 404, body: '' }); });
  await ctx.route(/^https:\/\//, r => r.abort());
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://mock.test/index.html'); await p.waitForTimeout(3000);
  const pt = await p.evaluate(async () => {
    const row = [...document.querySelectorAll('.seg-row')].find(r => r.querySelector('.wl-fol') && r.getBoundingClientRect().height > 2400);
    const r = row.getBoundingClientRect(); scrollTo(0, r.top + scrollY + r.height / 2 - 400); await new Promise(x => setTimeout(x, 300));
    const w = [...row.querySelectorAll('.english-col .w')].find(e => { const q = e.getBoundingClientRect(); return q.top > 350 && q.top < 450; });
    const g = row.querySelector('.greek-col > .wl-f'); window.__log = [];
    const tick = () => { window.__log.push(Math.round(g.getBoundingClientRect().top * 10) / 10); if (window.__log.length < 30) requestAnimationFrame(tick); };
    window.__start = () => requestAnimationFrame(tick);
    const q = w.getBoundingClientRect(); return { x: q.left + 3, y: q.top + q.height / 2, wtop: q.top };
  });
  await p.evaluate(() => window.__start()); await p.mouse.click(pt.x, pt.y); await p.waitForTimeout(800);
  console.log(E, errs, 'greek top by frame', (await p.evaluate(() => window.__log)).join(' '));
  await b.close();
}
