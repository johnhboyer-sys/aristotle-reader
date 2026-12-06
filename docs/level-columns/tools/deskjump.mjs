import { chromium, webkit } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
import fs from 'fs'; import path from 'path';
const W = '/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns';
const types = { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html', '.json': 'application/json', '.woff2': 'font/woff2' };
for (const E of ['chromium', 'webkit']) {
  const b = E === 'webkit' ? await webkit.launch() : await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  for (const [hash, id] of [['1256b20', 'L1256b-20'], ['1255a1', 'L1255a-1'], ['1259b10', 'L1259b-10']]) {
    const out = [];
    for (const level of ['0', '1']) {
      const ctx = await b.newContext({ viewport: { width: 1400, height: 900 } });
      await ctx.route('http://d.test/**', async r => {
        const u = new URL(r.request().url()).pathname;
        const f = u.startsWith('/data/') ? path.join(W, 'build/dist', u.slice(6)) : path.join(W, 'desktop/dist', u === '/' ? 'index.html' : u);
        if (u.includes('/level/')) await new Promise(x => setTimeout(x, 1500));
        if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) return r.fulfill({ status: 404, body: '' });
        return r.fulfill({ body: fs.readFileSync(f), contentType: types[path.extname(f)] ?? 'application/octet-stream' });
      });
      await ctx.addInitScript(l => { localStorage.setItem('desktop-loc', JSON.stringify({ work: 'Pol', book: 1 })); localStorage.setItem('reader-view', 'both'); localStorage.setItem('reader-level', l); }, level);
      const p = await ctx.newPage();
      await p.goto(`http://d.test/#${hash}`); await p.waitForTimeout(5000);
      out.push(await p.evaluate(id => { const el = document.getElementById(id); const ctrl = document.querySelector('.reader-controls')?.getBoundingClientRect().bottom ?? 0; return el ? `top ${Math.round(el.getBoundingClientRect().top)} (controls end ${Math.round(ctrl)}, rows ${document.querySelectorAll('.lc-row').length})` : 'no element'; }, id));
      await ctx.close();
    }
    console.log(E, hash, 'off', out[0], '| on', out[1]);
  }
  await b.close();
}
