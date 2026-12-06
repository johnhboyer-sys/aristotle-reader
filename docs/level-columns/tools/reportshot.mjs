import { chromium } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
import fs from 'fs'; import path from 'path';
const R = '/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns/docs/level-columns/report';
const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
for (const [w, h, theme] of [[1280, 900, 'light'], [390, 844, 'dark']]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, colorScheme: theme });
  await ctx.route('http://r.test/**', r => { const f = path.join(R, new URL(r.request().url()).pathname); return r.fulfill({ body: fs.readFileSync(f), contentType: f.endsWith('.png') ? 'image/png' : 'text/html' }); });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://r.test/index.html'); await p.waitForTimeout(2500);
  console.log(w, errs, 'scrollWidth', await p.evaluate(() => document.documentElement.scrollWidth));
  await p.screenshot({ path: `report-${w}.png`, fullPage: true });
  await ctx.close();
}
await b.close();
