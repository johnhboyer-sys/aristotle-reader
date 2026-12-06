// The main-thread cost of a rebuild: long tasks after a width change, levelling on vs off, with the CPU slowed 4x.
import { chromium } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
for (const w of ['Pol/book/1', 'EN/book/1', 'Meta/book/1']) {
  const out = [];
  for (const on of [false, true]) {
    const p = await b.newPage({ viewport: { width: 844, height: 390 } });
    await p.addInitScript(o => { localStorage.setItem('reader-view', 'both'); if (o) localStorage.removeItem('reader-level'); else localStorage.setItem('reader-level', '0'); }, on);
    await p.goto(`http://127.0.0.1:4391/${w}/`, { waitUntil: 'networkidle' }); await p.waitForTimeout(2000);
    const cdp = await p.context().newCDPSession(p); await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
    await p.evaluate(() => { window.__lt = []; new PerformanceObserver(l => l.getEntries().forEach(e => window.__lt.push(Math.round(e.duration)))).observe({ type: 'longtask' }); });
    await p.setViewportSize({ width: 800, height: 390 }); await p.waitForTimeout(3000);
    out.push(`${on ? 'on' : 'off'}: long tasks ${JSON.stringify(await p.evaluate(() => window.__lt))}`);
    await p.close();
  }
  console.log(w.padEnd(12), out.join(' | '));
}
await b.close();
