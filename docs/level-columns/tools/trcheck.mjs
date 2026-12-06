import { chromium } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
const SH = '/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns/shared';
const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
for (const [work, n] of [['EN', 1], ['Pol', 1], ['Cat', 1], ['Top', 1], ['Meta', 1]]) {
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
  await p.addInitScript(() => { localStorage.setItem('reader-view', 'both'); localStorage.setItem('reader-level', '0'); });
  await p.goto(`http://127.0.0.1:4391/${work}/book/${n}/`, { waitUntil: 'networkidle', timeout: 180000 }); await p.waitForTimeout(1500);
  console.log(work, JSON.stringify(await p.evaluate(async ([SH, work, n]) => {
    const lvl = await (await fetch(`/data/${work}/level/book-${String(n).padStart(2, '0')}.json`)).json();
    const words = {};
    for (const row of document.querySelectorAll('.seg-row[data-chapter]')) for (const pr of row.querySelectorAll('.english-col .overlay-prose')) {
      const tw = document.createTreeWalker(pr, 4, { acceptNode: t => t.parentElement.closest('.fn-marker, .bk-num, .eng-table') ? 2 : 1 });
      while (tw.nextNode()) for (const m of tw.currentNode.nodeValue.matchAll(/[A-Za-z’'-]+/g)) (words[row.dataset.chapter] ||= []).push(m[0].toLowerCase());
    }
    const out = {};
    // the page shows 'english'; every other key is a wrong translation for this text
    for (const [key, { a }] of Object.entries(lvl.t)) {
      const d = [0, 0, 0, 0];   // within 0, ±3, ±12, none
      for (const [, , , ch, w, text] of a) {
        const ws = words[ch] || [], t = text.toLowerCase(); let k = 3;
        for (let dist = 0; dist <= 12; dist++) if (ws[w - dist] === t || ws[w + dist] === t) { k = dist === 0 ? 0 : dist <= 3 ? 1 : 2; break; }
        d[k]++;
      }
      const tot = a.length; out[key] = d.map(x => Math.round(100 * x / tot) + '%').join('/');
    }
    return out;
  }, [SH, work, n])));
  await p.close();
}
await b.close();
