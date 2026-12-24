// Weight and speed of the reader's heaviest pages, two builds side by side.
// usage: node docs/bekker-rehearsal/speed.mjs http://127.0.0.1:4400 http://127.0.0.1:4401 [runs]
// Weight: every book page's HTML, gzipped as sent. Speed: median of the runs, alternating, processor slowed four times.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [a, b, runs = '5'] = process.argv.slice(2);
const PAGES = ['EN/book/6', 'Pol/book/5', 'Meta/book/7', 'HA/book/5', 'Prob/book/1'];
const median = v => [...v].sort((x, y) => x - y)[v.length >> 1];
const browser = await chromium.launch();
async function once(base, page) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const p = await ctx.newPage(), cdp = await ctx.newCDPSession(p);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  let bytes = 0; await cdp.send('Network.enable'); cdp.on('Network.loadingFinished', e => { bytes += e.encodedDataLength; });
  await p.addInitScript(() => { window.__long = 0; new PerformanceObserver(l => l.getEntries().forEach(e => { window.__long += e.duration - 50; })).observe({ type: 'longtask', buffered: true }); });
  await p.goto(`${base}/${page}/`, { waitUntil: 'load' }); await p.waitForTimeout(1500);
  const t = await p.evaluate(() => { const n = performance.getEntriesByType('navigation')[0]; return { paint: performance.getEntriesByName('first-contentful-paint')[0]?.startTime ?? 0, ready: n.domContentLoadedEventEnd, load: n.loadEventEnd, blocked: window.__long, nodes: document.querySelectorAll('*').length, html: n.encodedBodySize }; });
  await ctx.close(); return { ...t, bytes };
}
for (const page of PAGES) {
  const got = [[], []];
  for (let i = 0; i < +runs; i++) for (const k of i % 2 ? [1, 0] : [0, 1]) got[k].push(await once([a, b][k], page));
  const f = k => Object.fromEntries(Object.keys(got[0][0]).map(m => [m, Math.round(median(got[k].map(x => x[m])))]));
  console.log(page.padEnd(12), 'before', JSON.stringify(f(0)), '\n'.padEnd(13), 'after ', JSON.stringify(f(1)));
}
await browser.close();
