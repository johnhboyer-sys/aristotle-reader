// How level the two columns' Bekker numbers stand as each English number crosses the reading line, on the built pages.
// usage: node levelpairs.mjs BASE OUT.json [--par N] [--only EN/6,...]     word links off, default translation, Both view
import { createRequire } from 'node:module'; import { writeFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const [base, out, ...a] = process.argv.slice(2); const opt = (k, d) => a.includes(k) ? a[a.indexOf(k) + 1] : d;
const PAGES = (opt('--only') ?? 'Cat/1,EN/1,EN/6,DA/1,DA/2,Pol/1,Meta/7,Phys/2,Rhet/2,PA/1,Mete/1,APo/1,Poet/1').split(',');
const jobs = []; for (const pg of PAGES) for (const [w, h] of [[402, 714], [1280, 800]]) jobs.push([pg, w, h]);
const b = await chromium.launch(); const all = [];
await Promise.all(Array.from({ length: +opt('--par', 4) }, async () => { for (let j; (j = jobs.shift());) {
  const [pg, w, h] = j; const [work, n] = pg.split('/');
  const c = await b.newContext({ viewport: { width: w, height: h }, isMobile: w < 700, hasTouch: w < 700 }); const p = await c.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.addInitScript(() => { localStorage.setItem('reader-view', 'both'); localStorage.removeItem('reader-word-links'); localStorage.setItem('reader-level-notice', '1'); localStorage.setItem('reader-word-links-notice', '1'); });
  await p.goto(`${base}/${work}/book/${n}/?view=both`, { waitUntil: 'load' }); await p.waitForSelector('.lc-follower', { timeout: 30000 }).catch(() => {}); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(2500);
  const r = await p.evaluate(async () => {
    const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return e.textContent.trim() && r.width && r.height && s.display !== 'none' && s.visibility !== 'hidden' && !('overprinted' in e.dataset); };
    const key = e => e.dataset.bekkerColumn + e.dataset.bekkerLine; const row = e => e.closest('.seg-row'); const greeks = [...document.querySelectorAll('.greek-col .line-num')].filter(e => e.dataset.bekkerColumn && vis(e)); const inRow = new Map(greeks.map(e => [row(e), new Map()])); for (const e of greeks) if (!inRow.get(row(e)).has(key(e))) inRow.get(row(e)).set(key(e), e); const any = new Set(greeks.map(key)); const mate = e => inRow.get(row(e))?.get(key(e)); const apart = [];
    const frame = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); const res = []; let skipped = 0;
    const l = document.querySelector('.greek-col .greek-line, .greek-col .line-text'), s = getComputedStyle(l); const line = parseFloat(s.lineHeight) + (parseFloat(s.paddingTop) || 0) + (parseFloat(s.paddingBottom) || 0), allow = Math.max(0, Math.min(6, (parseFloat(s.lineHeight) - parseFloat(s.fontSize)) / 2));
    for (const e of [...document.querySelectorAll('.english-col .bk-num')].filter(e => e.dataset.bekkerColumn && vis(e) && any.has(key(e)))) {
      const at = innerHeight / 3; if (!mate(e)) { apart.push(key(e)); continue; } const y = e.getBoundingClientRect().top + scrollY - at; const max = document.documentElement.scrollHeight - innerHeight;
      if (y < 0 || y > max) { skipped++; continue; }
      scrollTo({ top: y, behavior: 'instant' }); await frame(); const t = e.getBoundingClientRect().top; if (Math.abs(t - at) > 2) { skipped++; continue; }
      res.push([key(e), +(mate(e).getBoundingClientRect().top - t).toFixed(1)]);
    } return { res, apart, skipped, line, allow, level: document.querySelectorAll('.lc-follower').length };
  });
  all.push({ pg, w, ...r, errs }); await c.close();
} })); await b.close(); writeFileSync(out, JSON.stringify(all));
const kind = (d, r) => Math.abs(d) <= r.allow + 1 ? 0 : Math.abs(d) <= r.line + 1 ? 1 : 2; const sum = rs => { const c = [0, 0, 0]; for (const r of rs) for (const [, d] of r.res) c[kind(d, r)]++; const n = c[0] + c[1] + c[2]; return `${n} pairs: level ${c[0]} (${Math.round(100 * c[0] / n)}%), within a line ${c[1]} (${Math.round(100 * c[1] / n)}%), further ${c[2]} (${Math.round(100 * c[2] / n)}%)`; };
for (const pg of PAGES) for (const w of [402, 1280]) { const r = all.find(x => x.pg === pg && x.w === w); const worst = r.res.toSorted((a, b) => Math.abs(b[1]) - Math.abs(a[1]))[0]; console.log(`${pg} ${w}: ${sum([r])}; skipped ${r.skipped}; worst ${worst?.[0]} ${(Math.abs(worst?.[1] ?? 0) / r.line).toFixed(1)} lines${r.level ? '' : '; NO LEVEL COLUMNS'}${r.errs.length ? ' ERR ' + r.errs[0] : ''}`); }
for (const w of [402, 1280]) console.log(w, sum(all.filter(r => r.w === w))); console.log('ALL', sum(all));
console.log('numbers whose Greek number is in another chapter row:', all.map(r => r.apart.length ? `${r.pg} ${r.w}: ${r.apart.join(' ')}` : '').filter(Boolean).join('; ') || 'none');
console.log('worst five:', all.flatMap(r => r.res.map(([k, d]) => [Math.abs(d) / r.line, `${r.pg} ${r.w} ${k} ${(d / r.line).toFixed(1)} lines (${d}px)`])).sort((a, b) => b[0] - a[0]).slice(0, 5).map(x => x[1]).join(' | '));
