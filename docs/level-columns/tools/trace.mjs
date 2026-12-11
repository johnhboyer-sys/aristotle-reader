// Trace Level columns on one page: geometry of every levelled row, its Bekker pairs, and the curve the page plays
// (read from the page's own keyframes). Checks each pair in the DOM at its crossing too.
// Usage: node trace.mjs <base> <Work/book> <WxH> <query|""> <out.json>
// ENGINE=webkit lays the page out as Safari does (an iPhone's line breaks differ from Chrome's).
import { chromium, webkit } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
import { writeFileSync } from 'node:fs';

const [BASE, PG, SIZE, QUERY = '', OUT] = process.argv.slice(2);
const [W, H] = SIZE.split('x').map(Number);
const [work, book] = PG.split('/');
const b = process.env.ENGINE === 'webkit' ? await webkit.launch() : await chromium.launch({ channel: 'chrome' });
const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
await p.addInitScript(() => { localStorage.setItem('reader-view', 'both'); localStorage.setItem('reader-level-notice', '1'); localStorage.setItem('reader-level', '1'); });
await p.goto(`${BASE}/${work}/book/${book}/${QUERY}`, { waitUntil: 'networkidle', timeout: 180000 });
await p.waitForTimeout(3500);
const r = await p.evaluate(async () => {
  const fr = () => new Promise(res => requestAnimationFrame(() => requestAnimationFrame(res)));
  const shown = el => { const s = getComputedStyle(el); const r = el.getBoundingClientRect(); return s.display !== 'none' && s.visibility !== 'hidden' && r.height > 0 && r.width > 0; };
  const key = el => `${el.dataset.bekkerColumn}:${el.dataset.bekkerLine}`;
  const ty = el => { const t = getComputedStyle(el).transform; return t && t !== 'none' ? new DOMMatrixReadOnly(t).m42 : 0; };
  scrollTo(0, 0); await fr();
  const H = document.documentElement.clientHeight;
  const max = document.documentElement.scrollHeight - H;
  const frames = new Map();
  for (const sheet of document.querySelectorAll('style[id^="reader-level"]')) for (const rule of sheet.sheet.cssRules) {
    if (rule.type !== CSSRule.KEYFRAMES_RULE || rule.name.endsWith('-top')) continue;
    frames.set(rule.name, [...rule.cssRules].map(k => [parseFloat(k.keyText), parseFloat(/translateY\(([-\d.e]+)px\)/.exec(k.style.transform)?.[1] ?? 'NaN')]));
  }
  const rows = [];
  for (const row of document.querySelectorAll('.seg-row.lc-row')) {
    const eng = row.querySelector(':scope > .english-col'), grk = row.querySelector(':scope > .greek-col');
    const content = grk.querySelector(':scope > .lc-content');
    const t0 = ty(content);
    const top = grk.getBoundingClientRect().top + scrollY;
    const greek = new Map();
    for (const el of grk.querySelectorAll('.line-num[data-bekker-line]')) if (el.textContent.trim() && shown(el)) greek.set(key(el), el);
    const pairs = [];
    for (const el of eng.querySelectorAll('.bk-num[data-bekker-line]')) {
      const g = greek.get(key(el));
      pairs.push({ k: key(el), shown: shown(el), over: 'overprinted' in el.dataset, open: 'bekkerOpen' in el.dataset,
        e: el.getBoundingClientRect().top + scrollY - top, g: g ? g.getBoundingClientRect().top + scrollY - t0 - top : null, el, gel: g });
    }
    const line = grk.querySelector('.greek-line, .line-text');
    const ls = line && getComputedStyle(line);
    const range = /(-?[\d.]+)px\s+(-?[\d.]+)px/.exec(content.style.animationRange || getComputedStyle(content).animationRange || '');
    const kf = frames.get(grk.dataset.lc);
    const lo = range ? +range[1] : null, hi = range ? +range[2] : null;
    rows.push({ ch: row.dataset.chapter, top, eh: eng.getBoundingClientRect().height, gh: content.getBoundingClientRect().bottom - t0 - grk.getBoundingClientRect().top,
      box: grk.getBoundingClientRect().height, line: ls ? parseFloat(ls.lineHeight) + (parseFloat(ls.paddingTop) || 0) + (parseFloat(ls.paddingBottom) || 0) : 0,
      allowance: ls ? Math.max(0, Math.min(6, (parseFloat(ls.lineHeight) - parseFloat(ls.fontSize)) / 2)) : 0,
      s: kf && range ? kf.map(([o]) => lo + o / 100 * (hi - lo)) : null, t: kf ? kf.map(([, t]) => t) : null, pairs, content });
  }
  const carets = [...document.querySelectorAll('.lc-caret')].map(c => c.getBoundingClientRect().top + c.getBoundingClientRect().height / 2);
  const head = document.querySelector('.b-rh');
  const inset = head ? head.offsetHeight : 0;
  const meet = H / 3;
  for (const row of rows) for (const q of row.pairs) {
    if (q.g === null || !q.shown) continue;
    const s = row.top + q.e - meet;
    q.s = s;
    scrollTo(0, Math.max(0, Math.min(max, s))); await fr();
    q.d = q.gel.getBoundingClientRect().top - q.el.getBoundingClientRect().top;
    q.t = ty(row.content);
  }
  scrollTo(0, 0);
  for (const row of rows) { for (const q of row.pairs) { delete q.el; delete q.gel; } delete row.content; }
  return { H, W: innerWidth, max, meet, carets, inset, rows };
});
await b.close();
writeFileSync(OUT, JSON.stringify(r));
console.log(`${PG} ${SIZE} rows ${r.rows.length} max ${r.max} inset ${r.inset} carets ${r.carets} -> ${OUT}`);
