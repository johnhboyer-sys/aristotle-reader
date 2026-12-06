// Frame pacing while scrolling, levelling off vs on, with the CPU slowed 4x (a phone). Chromium only (CDP).
import { chromium } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
const W = +(process.env.W || 390), H = +(process.env.H || 844);
const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
for (const spec of process.argv.slice(2)) {
  const [work, n] = spec.split(':'); const line = [];
  for (const on of [false, true]) {
    const ctx = await b.newContext({ viewport: { width: W, height: H }, isMobile: W < 900, hasTouch: W < 900, deviceScaleFactor: 3 });
    await ctx.addInitScript(o => { localStorage.setItem('reader-view', 'both'); if (o) localStorage.removeItem('reader-level'); else localStorage.setItem('reader-level', '0'); }, on);
    const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p);
    await p.goto(`http://127.0.0.1:4391/${work}/book/${n}/`, { waitUntil: 'networkidle', timeout: 180000 }); await p.waitForTimeout(2500);
    await p.evaluate(() => scrollTo(0, 3000)); await p.waitForTimeout(500);
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
    await p.evaluate(() => { window.__d = []; let last = 0; const f = t => { if (last) window.__d.push(t - last); last = t; window.__raf = requestAnimationFrame(f); }; window.__raf = requestAnimationFrame(f); });
    for (const [dist, speed] of [[-6000, 1500], [-6000, 4000], [3000, 600]])
      await cdp.send('Input.synthesizeScrollGesture', { x: Math.round(W / 2), y: Math.round(H / 2), yDistance: dist, speed, gestureSourceType: 'touch', preventFling: false });
    const d = await p.evaluate(() => { cancelAnimationFrame(window.__raf); return window.__d; });
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
    d.sort((a, b) => a - b);
    line.push(`${on ? 'on ' : 'off'}: frames ${d.length}, >20ms ${d.filter(x => x > 20).length}, >34ms ${d.filter(x => x > 34).length}, p50 ${d[d.length >> 1]?.toFixed(1)} p99 ${d[Math.floor(d.length * 0.99)]?.toFixed(1)} max ${d.at(-1)?.toFixed(0)}`);
    await ctx.close();
  }
  console.log(`${W}x${H}`, spec, '|', line.join(' | '));
}
await b.close();
