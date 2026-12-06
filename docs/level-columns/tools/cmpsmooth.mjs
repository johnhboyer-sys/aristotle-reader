import { firefox, chromium, webkit } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
for (const [E, script] of [['chromium', false], ['chromium', true], ['webkit', false], ['webkit', true], ['firefox', true]]) {
const b = E === 'firefox' ? await firefox.launch() : E === 'webkit' ? await webkit.launch() : await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
for (const [w, h] of [[1280, 800], [844, 390]]) {
  const p = await b.newPage({ viewport: { width: w, height: h } });
  const logs = []; p.on('console', m => logs.push(m.text()));
  await p.addInitScript(sc => { localStorage.setItem('reader-view', 'both'); if (sc) { const o = CSS.supports.bind(CSS); CSS.supports = (...a) => String(a.join(' ')).includes('animation-timeline') ? false : o(...a); } }, script);
  await p.goto('http://127.0.0.1:4391/Pol/book/1/', { waitUntil: 'networkidle' }); await p.waitForTimeout(2500);
  await p.evaluate(() => { scrollTo(0, 1500); window.__s = []; const cs = [...document.querySelectorAll('.lc-follower > .lc-content')];
    const f = () => { window.__s.push([scrollY, ...cs.map(c => new DOMMatrix(getComputedStyle(c).transform).m42)]); window.__raf = requestAnimationFrame(f); }; window.__raf = requestAnimationFrame(f); });
  await p.mouse.move(w / 2, h / 2);
  for (let i = 0; i < 120; i++) { await p.mouse.wheel(0, 40 + (i % 30) * 4); await p.waitForTimeout(16); }
  await p.waitForTimeout(800);
  const s = await p.evaluate(() => { cancelAnimationFrame(window.__raf); return window.__s; });
  // J: change in the follower's speed relative to the page, between consecutive moving frames, for each row
  let worst = 0, over = 0, n = 0, stale = 0;
  for (let k = 1; k < s[0].length; k++) {
    let prev = null;
    for (let i = 1; i < s.length; i++) {
      const ds = s[i][0] - s[i - 1][0]; if (Math.abs(ds) < 2) { prev = null; continue; }
      const r = (s[i][k] - s[i - 1][k]) / ds;
      if (prev !== null) { const j = Math.abs(r - prev); n++; if (j > 0.033) over++; worst = Math.max(worst, j); }
      prev = r;
    }
  }
  console.log(`${E} ${script ? 'script' : 'compositor'} ${w}x${h}: frames ${s.length}, row-frames ${n}, over the bar ${(100 * over / Math.max(n, 1)).toFixed(1)}%, worst ${worst.toFixed(3)}; scroll-linked warning: ${logs.some(t => /scroll-linked/i.test(t))}`);
  await p.close();
}
await b.close();
}
