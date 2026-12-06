// Export per-row geometry (lead top in document px, lead height, follower height, anchor points) from the dev app,
// using the reader's own level-layout module. Usage: node export.mjs Work:book[:trans] ...  env W,H.
import { chromium } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
import fs from 'fs';
const SH = '/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns/shared';
const W = +(process.env.W || 1280), H = +(process.env.H || 800);
const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
for (const spec of process.argv.slice(2)) {
  const [work, n, tid] = spec.split(':');
  const ctx = await b.newContext({ viewport: { width: W, height: H }, isMobile: W < 900, hasTouch: W < 900, deviceScaleFactor: 3 });
  await ctx.addInitScript(() => { localStorage.setItem('reader-view', 'both'); localStorage.setItem('reader-level', '0'); });
  const p = await ctx.newPage();
  await p.goto(`http://127.0.0.1:4391/${work}/book/${n}/${tid ? '?trans=' + tid : ''}`, { waitUntil: 'networkidle', timeout: 120000 }); await p.waitForTimeout(2000);
  const out = await p.evaluate(async ([SH, work, n]) => {
    const L = await import('/@fs' + SH + '/lib/level-layout.ts');
    const lvl = await (await fetch(`/data/${work}/level/book-${String(n).padStart(2, '0')}.json`)).json();
    // the key the reader uses: the translation shown in the English column
    const keys = Object.keys(lvl.t);
    const key = new URLSearchParams(location.search).get('k') || (keys.includes('english') ? 'english' : keys[0]); // ?k=third for Ostwald
    const rows = L.setupLevel(document.querySelector('.reader-body'), lvl.t[key].a, document.documentElement.clientHeight) // no inset: the fixtures test the curve on the whole screen;
    const res = rows.map(r => ({ T: r.lead.getBoundingClientRect().top + scrollY, H: r.height, FH: r.anchors.at(-1)[1], anchors: r.anchors }));
    L.clearLevel(rows);
    return { key, vh: innerHeight, docH: document.documentElement.scrollHeight, rows: res };
  }, [SH, work, n]);
  fs.writeFileSync(`climb/geo-${work}-${n}-${W}x${H}.json`, JSON.stringify(out));
  console.log(spec, `${W}x${H}`, out.key, 'rows', out.rows.length, 'anchors', out.rows.reduce((s, r) => s + r.anchors.length, 0), 'H range', Math.min(...out.rows.map(r => r.H)) | 0, '-', Math.max(...out.rows.map(r => r.H)) | 0, 'docH', out.docH);
  await ctx.close();
}
await b.close();
