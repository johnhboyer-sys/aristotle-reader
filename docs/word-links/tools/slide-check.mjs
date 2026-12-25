// Taps words whose partner is far away, in Chromium, and reports what the slide does (slide-probe.js).
//   node docs/word-links/tools/slide-check.mjs <base> <book> <WxH> <level 0|1> [words a language] [sweeps]
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.env.NODE_PATH ? process.env.NODE_PATH + '/x.js' : import.meta.url)('playwright');
const [base, book, size, level, want = '200', sweep = '10'] = process.argv.slice(2);
const [width, height] = size.split('x').map(Number);
const probe = readFileSync(new URL('./slide-probe.js', import.meta.url), 'utf8');
export const show = (name, r) => {
  const q = (a, p) => (a.length ? [...a].sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(a.length * p))].toFixed(1) : '-');
  const n = r.tried - r.none;
  return `${name}: ${r.tried} tapped, ${(100 * r.far / n).toFixed(0)}% far. Of ${r.far} far: ${r.level.length} brought level (off by ${q(r.level, .5)} px, worst ${q(r.level, 1)}), ${r.arrow} left to the arrow (${r.stuck} without one). `
    + `Were ${q(r.offset, .5)} lines off, 95% under ${q(r.offset, .95)}. Tapped word moved: worst ${q(r.moved, 1)} px. Back: worst ${q(r.back, 1)} px, ${r.left} left over. `
    + `Text outside its chapter: ${r.spill.toFixed(1)} px. Hidden: ${r.slidBlind}. ${r.sweeps} scrolled away and back: pair off by ${q(r.drift, .5)} px, 95% ${q(r.drift, .95)}; ${r.sweepBack} not level on return.${r.bad.length ? ' ODD ' + JSON.stringify(r.bad.slice(0, 6)) : ''}`;
};
const browser = await chromium.launch();
const jobs = ['greek', 'english'].map(async (lang, i) => {
  const page = await (await browser.newContext({ viewport: { width, height }, hasTouch: width < 700, isMobile: width < 700 })).newPage();
  const errors = []; page.on('pageerror', (e) => errors.push(e.message));
  await page.addInitScript((lv) => { for (const [k, v] of Object.entries({ 'reader-view': 'both', 'reader-trans-EN': 'ostwald', 'reader-word-links': '1', 'reader-level-notice': '1', 'reader-word-links-notice': '1', 'reader-level': lv })) localStorage.setItem(k, v); }, level);
  await page.goto(`${base}/EN/book/${book}/`);
  await page.waitForSelector('.wl-w', { timeout: 60000 }); await page.waitForTimeout(2500);
  const r = await page.evaluate(`(${probe.slice(probe.indexOf('async (a)'))})(${JSON.stringify({ lang, want: +want, sweep: +sweep, seed: 20261225 + i })})`);
  if (process.env.WHY) console.log(lang, 'over 3/4/5/6 lines:', [3, 4, 5, 6].map((n) => (100 * r.gaps.filter((g) => g > n).length / r.gaps.length).toFixed(0) + '%').join(' '), 'not moved [gap, chapter top, room under its end]:', JSON.stringify(r.why), 'hidden:', JSON.stringify(r.hid));
  console.log(show(`EN ${book} ${size} level ${level === '1' ? 'on' : 'off'} ${lang}`, r) + (errors.length ? ' ERRORS ' + errors.join(' | ') : ''));
});
await Promise.all(jobs); await browser.close();
