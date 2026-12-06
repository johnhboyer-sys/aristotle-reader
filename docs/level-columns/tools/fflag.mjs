import { firefox } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
const b = await firefox.launch();
for (const [w, h] of [[1280, 800], [844, 390]]) {
  const p = await b.newPage({ viewport: { width: w, height: h } });
  await p.addInitScript(() => localStorage.setItem('reader-view', 'both'));
  await p.goto('http://127.0.0.1:4391/Pol/book/1/', { waitUntil: 'networkidle' }); await p.waitForTimeout(2500);
  await p.evaluate(() => { scrollTo(0, 1500); window.__s = []; const cs = [...document.querySelectorAll('.lc-follower > .lc-content')];
    const sample = () => window.__s.push([scrollY, ...cs.map(c => new DOMMatrix(getComputedStyle(c).transform).m42)]);
    // after the reader's own scroll handler: its frame callback is queued first, so this one sees the frame as painted
    window.__on = () => requestAnimationFrame(sample); addEventListener('scroll', window.__on, { passive: true }); });
  await p.waitForTimeout(300); await p.evaluate(() => { window.__s.length = 0; });
  await p.mouse.move(w / 2, h / 2);
  for (let i = 0; i < 60; i++) { await p.mouse.wheel(0, 30 + (i % 10) * 6); await p.waitForTimeout(16); }
  await p.waitForTimeout(800);
  const r = await p.evaluate(async () => {
    removeEventListener('scroll', window.__on); const s = window.__s.slice(); const cs = [...document.querySelectorAll('.lc-follower > .lc-content')];
    const two = () => new Promise(x => requestAnimationFrame(() => requestAnimationFrame(x)));
    let worst = 0, n = 0, sum = 0; const bad = [];
    for (let i = 0; i < s.length; i += 3) {
      scrollTo(0, s[i][0]); await two(); await new Promise(x => setTimeout(x, 30)); await two();
      cs.forEach((c, k) => { const d = Math.abs(new DOMMatrix(getComputedStyle(c).transform).m42 - s[i][k + 1]); worst = Math.max(worst, d); sum += d; n++; if (d > 2) bad.push([i, k, Math.round(d), Math.round(s[i][0] - (s[i - 1]?.[0] ?? s[i][0]))]); });
    }
    return { frames: s.length, compared: n, mean: (sum / n).toFixed(2), worst: worst.toFixed(1), moved: Math.round(s.at(-1)[0] - s[0][0]), bad };
  });
  console.log(`firefox ${w}x${h}: scrolled ${r.moved} px over ${r.frames} frames; follower vs its place at rest: mean ${r.mean} px, worst ${r.worst} px (${r.compared} row-frames); over 2 px: ${r.bad.length} [frame,row,px,step] ${JSON.stringify(r.bad.slice(0, 12))}`);
  await p.close();
}
await b.close();
