// Does the browser draw the curve? At scroll positions across the page, the follower's computed transform (the
// scroll-driven animation) against curveAt(curve, scrollY) from the reader's own module. ENGINE=chromium|webkit, W, H.
import { chromium, webkit } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
const SH = '/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns/shared';
const E = process.env.ENGINE || 'chromium', W = +(process.env.W || 1280), H = +(process.env.H || 800);
const b = E === 'webkit' ? await webkit.launch() : await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
for (const spec of process.argv.slice(2)) {
  const [work, n] = spec.split(':');
  const ctx = await b.newContext({ viewport: { width: W, height: H }, isMobile: E === 'chromium' && W < 900, hasTouch: W < 900 });
  await ctx.addInitScript(() => { localStorage.setItem('reader-view', 'both'); localStorage.removeItem('reader-level'); });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(`http://127.0.0.1:4391/${work}/book/${n}/`, { waitUntil: 'networkidle', timeout: 180000 });
  await p.waitForSelector('style[id^="reader-level-"]', { state: 'attached', timeout: 60000 }); await p.waitForTimeout(1500);
  const r = await p.evaluate(async SH => {
    const L = await import('/@fs' + SH + '/lib/level-layout.ts'), C = await import('/@fs' + SH + '/lib/level-columns.ts');
    const key = 'english';
    const lvl = await (await fetch(location.pathname.replace(/\/book\/(\d+)\/?$/, (m, n) => `/level/book-${n.padStart(2, '0')}.json`).replace(/^/, '/data'))).json();
    const rows = L.setupLevel(document.querySelector('.reader-body'), lvl.t[key].a, document.documentElement.clientHeight, (matchMedia('(min-width: 701px) and (max-width: 960px) and (max-height: 500px)').matches ? 0 : document.querySelector('.b-rh')?.offsetHeight ?? 0)) // as Reader.svelte: viewport, then the control bar's inset;
    const contents = rows.map(r => r.follower.querySelector(':scope > .lc-content'));
    const animated = contents.filter(c => getComputedStyle(c).animationName !== 'none').length;
    const frame = () => new Promise(res => requestAnimationFrame(() => requestAnimationFrame(res)));
    const max = document.documentElement.scrollHeight - innerHeight; let worst = 0, n = 0, worstAt = null;
    for (let s = 0; s <= max; s += 97) {
      scrollTo(0, s); await frame();
      const y = scrollY;
      rows.forEach((row, i) => {
        const ty = new DOMMatrixReadOnly(getComputedStyle(contents[i]).transform).m42;
        const want = C.curveAt(row.curve, y); const d = Math.abs(ty - want); n++;
        if (d > worst) { worst = d; worstAt = { row: i, scroll: y, ty, want }; }
      });
    }
    return { rows: rows.length, animated, n, worst, worstAt };
  }, SH);
  console.log(E, `${W}x${H}`, spec, JSON.stringify(r), errs.length ? 'ERRORS ' + errs.join(' | ').slice(0, 300) : '');
  await ctx.close();
}
await b.close();
