// Render a page at desktop and phone width and report problems.
// Usage: node shoot.js <page.html> <outPrefix> [--scale 1] [--click "<css selector>"]... [--wide 1440]
// Writes <outPrefix>-desktop.jpg (full page, 1440 wide), <outPrefix>-mid.jpg (1024 wide),
// <outPrefix>-phone.jpg (390x844 phone, full page). With --click, also writes
// <outPrefix>-desktop-clicked.jpg and <outPrefix>-phone-clicked.jpg after clicking each selector in turn.
const { chromium } = require('playwright');
const path = require('path');
const args = process.argv.slice(2);
const page = path.resolve(args[0]); const out = path.resolve(args[1]);
let scale = 1, clicks = [];
for (let i = 2; i < args.length; i++) {
  if (args[i] === '--scale') scale = +args[++i];
  else if (args[i] === '--click') clicks.push(args[++i]);
}
(async () => {
  const b = await chromium.launch();
  const runs = [
    { name: 'desktop', ctx: { viewport: { width: 1440, height: 900 }, deviceScaleFactor: scale } },
    { name: 'mid', ctx: { viewport: { width: 1024, height: 800 }, deviceScaleFactor: scale } },
    { name: 'phone', ctx: { viewport: { width: 390, height: 844 }, deviceScaleFactor: Math.max(scale, 2), isMobile: true, hasTouch: true } },
  ];
  for (const r of runs) {
    const c = await b.newContext(r.ctx); const p = await c.newPage();
    const errs = [];
    p.on('pageerror', e => errs.push('pageerror: ' + e.message));
    p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
    await p.goto('file://' + page, { waitUntil: 'load', timeout: 30000 });
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
    const sw = await p.evaluate(() => document.documentElement.scrollWidth);
    const w = r.ctx.viewport.width;
    await p.screenshot({ path: `${out}-${r.name}.jpg`, type: 'jpeg', quality: 80, fullPage: true });
    if (clicks.length && r.name !== 'mid') {
      for (const s of clicks) {
        const el = p.locator(s).first();
        try { await el.scrollIntoViewIfNeeded({ timeout: 3000 }); r.ctx.hasTouch ? await el.tap({ timeout: 3000 }) : await el.click({ timeout: 3000 }); }
        catch (e) { errs.push(`click failed: ${s}: ${e.message.split('\n')[0]}`); }
        await p.waitForTimeout(400);
      }
      await p.screenshot({ path: `${out}-${r.name}-clicked.jpg`, type: 'jpeg', quality: 80, fullPage: true });
    }
    console.log(`${r.name}: width ${w}, page scrollWidth ${sw}${sw > w ? '  <-- SIDEWAYS SCROLL' : ''}${errs.length ? '\n  ' + errs.join('\n  ') : ''}`);
    await c.close();
  }
  await b.close();
})();
