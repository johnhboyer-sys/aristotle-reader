import { chromium } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
await p.addInitScript(() => localStorage.setItem('reader-view', 'both'));
await p.goto('http://127.0.0.1:4391/Pol/book/1/', { waitUntil: 'networkidle' }); await p.waitForTimeout(2500);
const r = await p.evaluate(async () => {
  const sheet = () => document.querySelector('style[id^="reader-level-"]')?.textContent ?? '';
  let rebuilds = 0; const mo = new MutationObserver(() => rebuilds++); const s0 = document.querySelector('style[id^="reader-level-"]'); mo.observe(s0, { childList: true, characterData: true, subtree: true });
  await new Promise(x => setTimeout(x, 3000)); const idle = rebuilds;
  // a late figure: 400 px added to the 4th row's English
  const row = document.querySelectorAll('.lc-row')[3]; const content = row.querySelector('.lc-follower > .lc-content');
  const fh0 = content.getBoundingClientRect().height;
  const fig = document.createElement('div'); fig.style.height = '400px'; content.append(fig);
  await new Promise(x => setTimeout(x, 1500));
  const lead = row.querySelector('.lc-row > :not(.lc-follower)'); const H = row.querySelector('.lc-follower').getBoundingClientRect().height;
  // scroll to the row's end: the follower's bottom must meet the lead's
  const top = row.getBoundingClientRect().top + scrollY; scrollTo(0, top + H); await new Promise(x => requestAnimationFrame(() => requestAnimationFrame(x)));
  const f = row.querySelector('.lc-follower').getBoundingClientRect(), c = content.getBoundingClientRect();
  return { idleRebuilds: idle, rebuildsAfterGrowth: rebuilds - idle, followerGrew: Math.round(c.height - fh0), endGap: Math.round(c.bottom - f.bottom) };
});
console.log(JSON.stringify(r));
await b.close();
