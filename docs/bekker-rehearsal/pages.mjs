// The built pages at places chosen for risk, in every view, at 390 and 1280 px.
// usage: serve app/dist, then  node docs/bekker-rehearsal/pages.mjs http://127.0.0.1:4401 OUTDIR [--only Pol,EN] [--shots]
// Prints, for each place: the words its number stands on in the page, numbers printed over each other
// in the whole book, sideways scroll, and errors. Exits 1 on any of the last three or a number not shown.
import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const [base, out, ...flags] = process.argv.slice(2);
const only = flags.includes('--only') ? flags[flags.indexOf('--only') + 1].split(',') : null;
const shots = flags.includes('--shots');
// work, book, column, line, why, [translation, or a pair to stand side by side]
export const PLACES = [
  ['Meta', 7, '1029b', 5, 'moved lines, and VII.4 opens after them'],
  ['Pol', 4, '1300b', 25, 'a moved line in its column'],
  ['Pol', 5, '1315a', 1, 'a line moved into the column before; Jowett beside Ellis', ['jowett', 'ellis']],
  ['Phys', 5, '227a', 7, 'Greek and English both move it, across a column'],
  ['Phys', 7, '243a', 15, 'Greek printed out of order; the site had no number'],
  ['Poet', 1, '1456a', 10, 'moved into 1455b'],
  ['PA', 3, '673b', 1, 'was a chapter opened a column late, until its Greek start moved (chapter-breaks)'],
  ['GA', 3, '755b', 1, 'the same'],
  ['MA', 1, '698a', 1, 'the number stands inside the chapter that opens its column'],
  ['SE', 1, '175a', 1, 'the same'],
  ['HA', 3, '511b', 1, 'the same'],
  ['EE', 4, '1241a', 1, 'chapter opens on the column start'],
  ['EN', 3, '1116a', 15, 'Ross beside Ostwald', ['ross', 'ostwald']],
  ['EN', 6, '1139a', 20, 'after VI.2 opens; Ostwald beside Peters', ['ostwald', 'peters']],
  ['EN', 5, '1129a', 5, 'Rackham, whose book V opens on its first word now; beside Ross', ['ross', 'rackham']],
  ['DA', 2, '424b', 1, 'Smith beside Wallace, now with his own column starts', ['smith', 'wallace']],
  ['Prob', 1, '861a', 1, 'I.15 opens on the column start'],
  ['Rhet', 2, '1377b', 20, 'book II opens in mid column; Freese beside Roberts', ['freese', 'roberts']],
  // Chapter breaks moved on 2026-12-24 (docs/english-sweep/chapter-breaks/APPLIED.md)
  ['Cael', 4, '310a', 15, 'the number moved with its English, across IV.3'],
  ['GC', 2, '332a', 5, 'after II.5, where a sentence joined it'],
  ['EE', 2, '1225a', 35, 'the Greek of II.9 opens a line later'],
  ['HA', 6, '564b', 15, 'VI.10 opens one sentence later'],
  ['Cat', 1, '11b', 15, 'chapter 10 opens in mid line; Owen beside Taylor'],
  ['Pol', 8, '1337b', 25, 'the Greek of VIII.3 opens in mid line; Jowett beside Ellis', ['jowett', 'ellis']],
  // Lines that begin with the end of a sentence (r5/README.md, johns-places.yaml)
  ['Top', 6, '139b', 1, 'a column start, moved to the clean break'],
  ['SE', 1, '168a', 1, 'a column start, on his own place'],
  ['GC', 2, '329a', 5, 'moved to the clean break, over 25 words'],
];
const browser = await chromium.launch();
const jobs = [];
for (const [work, book, col, line, why, pair] of PLACES) {
  if (only && !only.includes(work)) continue;
  for (const width of [390, 1280]) for (const view of ['both', 'english', 'greek', ...(pair ? ['compare'] : [])]) jobs.push({ work, book, col, line, why, pair, width, view });
}
mkdirSync(out, { recursive: true });
const rows = [];
async function run(j) {
  const ctx = await browser.newContext({ viewport: { width: j.width, height: j.width < 500 ? 844 : 900 }, deviceScaleFactor: shots ? 2 : 1, isMobile: j.width < 500, hasTouch: j.width < 500 });
  const errors = [];
  const p = await ctx.newPage();
  p.on('pageerror', e => errors.push(String(e)));
  const view = j.view === 'compare' ? 'english' : j.view;
  if (j.pair) await ctx.addInitScript(([w, l, r]) => { localStorage.setItem(`reader-cmpl-${w}`, l); localStorage.setItem(`reader-cmpr-${w}`, r); }, [j.work, ...j.pair]);
  const trans = j.view === 'compare' ? '&trans=compare' : j.pair ? `&trans=${j.pair[1]}` : '';
  await p.goto(`${base}/${j.work}/book/${j.book}/?view=${view}${view === 'greek' ? '' : trans}&loc=${j.col}:${j.line}`, { waitUntil: 'load' });
  await p.waitForTimeout(1200);
  const r = await p.evaluate(({ col, line }) => {
    const seen = e => { const s = getComputedStyle(e), b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05; };
    const nums = [...document.querySelectorAll('.bk-num')].filter(e => e.textContent.trim() && seen(e));
    const box = nums.map(e => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect(); });
    const over = [];
    const order = box.map((b, i) => i).sort((a, b) => box[a].top - box[b].top);
    for (let a = 0; a < order.length; a++) for (let c = a + 1; c < order.length; c++) {
      const [x, y] = [box[order[a]], box[order[c]]];
      if (y.top > x.bottom - 3) break;
      if (Math.min(x.right, y.right) - Math.max(x.left, y.left) > 2) over.push(nums[order[a]].textContent.trim() + '/' + nums[order[c]].textContent.trim());
    }
    const at = [...document.querySelectorAll('.bk-num')].filter(e => e.dataset.bekkerColumn === col && e.dataset.bekkerLine === String(line)).map(e => {
      const w = document.createTreeWalker(e.closest('.reader-body, main') ?? document.body, NodeFilter.SHOW_TEXT);
      w.currentNode = e; let t = '';
      while (t.length < 60 && w.nextNode()) if (!e.contains(w.currentNode) && !w.currentNode.parentElement.closest('.bk-num, .b-chb')) t += w.currentNode.data;
      return (seen(e) ? '' : '(hidden) ') + t.trim().replace(/\s+/g, ' ').slice(0, 45);
    });
    const greek = [...document.querySelectorAll(`.line-num[data-bekker-column="${col}"][data-bekker-line="${line}"]`)].length;
    return { shown: nums.length, over, at, greek, wide: document.documentElement.scrollWidth - innerWidth, height: document.documentElement.scrollHeight };
  }, j);
  const name = `${j.work}-${j.col}${j.line}-${j.view}-${j.width}`;
  if (shots) await p.screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 70 });
  rows.push({ name, why: j.why, ...r, errors });
  await ctx.close();
}
const todo = [...jobs];
await Promise.all([0, 1, 2].map(async () => { while (todo.length) await run(todo.shift()); }));
await browser.close();
let bad = 0;
for (const r of rows.sort((a, b) => a.name.localeCompare(b.name))) {
  const english = !r.name.includes('-greek-');
  const faults = [r.over.length && `${r.over.length} printed over each other: ${r.over.slice(0, 6)}`, r.wide > 0 && `sideways ${r.wide}px`, r.errors.length && r.errors[0], english && !r.at.length && 'number not on the page'].filter(Boolean);
  bad += faults.length > 0;
  console.log(r.name.padEnd(30), `${r.shown} shown`, english ? JSON.stringify(r.at) : '', faults.length ? 'FAULT ' + faults.join('; ') : 'ok');
}
writeFileSync(`${out}/pages.json`, JSON.stringify(rows, null, 1));
console.log(rows.length, 'pages,', bad, 'with faults');
process.exit(bad || !rows.length ? 1 : 0);
