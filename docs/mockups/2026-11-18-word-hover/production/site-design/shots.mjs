// Screenshots for the explainer draft (about.html), with a drawn cursor. Needs build.py's out/ served:
//   (cd out && python3 -m http.server 8765) ; (cd ../sample && python3 -m http.server 8766)
//   node shots.mjs <playwright-core index.mjs> <chromium binary>
import fs from 'fs';
const [pw, exe] = process.argv.slice(2);
const { chromium } = await import(pw);
const OUT = new URL('./out/shots/', import.meta.url).pathname; fs.mkdirSync(OUT, { recursive: true });
const R = 'http://localhost:8765/reader.html';
const CURSOR = `<svg xmlns="http://www.w3.org/2000/svg" width="22" height="30" viewBox="0 0 22 30"><path d="M2 2v22l6-5.5 4.2 9.3 3.6-1.6-4.2-9.2H20z" fill="#111" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>`;
const b = await chromium.launch({ executablePath: exe });
const page = async (url, w = 1152, h = 663) => {
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
  await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(2500); return p;
};
const point = async (p, sel, i = 0) => {          // hover an element and draw the cursor on it
  const box = await p.locator(sel).nth(i).boundingBox();
  const x = box.x + box.width * 0.55, y = box.y + box.height * 0.6;
  await p.mouse.move(x, y); await p.waitForTimeout(300);
  await p.evaluate(([svg, x, y]) => { const d = document.createElement('div'); d.innerHTML = svg; Object.assign(d.style, { position: 'fixed', left: x - 2 + 'px', top: y - 2 + 'px', zIndex: 9999, pointerEvents: 'none' }); document.body.append(d); }, [CURSOR, x, y]);
  return box;
};
// 1. a Greek word
let p = await page(R + '#shot');
await point(p, '.tok[data-c="1"][data-t="1"]');
await p.screenshot({ path: OUT + 'greek.png', clip: { x: 0, y: 330, width: 1152, height: 180 } }); await p.close();
// 2. an English word: "beyond" under παρ’ αὐτὰς, chapter 1
p = await page(R + '#shot');
const w = await p.evaluate(() => {
  const t = [...document.querySelectorAll('.tok[data-c="1"]')].find(e => e.textContent.startsWith('παρ'));
  t.scrollIntoView({ block: 'center' });
  return [...document.querySelectorAll('.w[data-c="1"]')].findIndex(e => e.textContent === 'beyond');
});
await p.waitForTimeout(300);
const box = await point(p, '.w[data-c="1"]', w);
await p.screenshot({ path: OUT + 'english.png', clip: { x: 0, y: Math.max(60, box.y - 110), width: 1152, height: 200 } }); await p.close();
// 3. the arrow at the edge
p = await page(R + '#shot-edge');
await point(p, '.tok[data-c="6"][data-t="386"]');
await p.screenshot({ path: OUT + 'edge.png' }); await p.close();
// 4. the Aa panel
p = await page(R + '#shot-aa');
{ const bx = await p.locator('.b-aa').boundingBox();       // the view row and the new row only
  await p.screenshot({ path: OUT + 'aa.png', clip: { x: bx.x, y: bx.y, width: bx.width, height: 160 } }); }
await p.close();
// 5. the review page, with John's saved rulings fed in. This copy of the page numbers English words the old way
// (":" and "=" are not words); rulings marked ix 2 use the new numbering, so map them back through words-ix2.json.
const snap = JSON.parse(fs.readFileSync(new URL('../sample/pickard-snap-2.json', import.meta.url)));
const { O2N } = JSON.parse(fs.readFileSync(new URL('../sample/pickard/words-ix2.json', import.meta.url)));
const N2O = new Map(O2N.map((n, o) => [n, o]));
for (const c of Object.values(snap.corrections)) if (c.ix === 2) {
  for (const f of ['lit', 'loose', 'sup']) c[f] = c[f].filter(i => N2O.has(i)).map(i => N2O.get(i));
  delete c.ix;
}
const review = async () => {
  const p = await b.newPage({ viewport: { width: 1152, height: 663 }, deviceScaleFactor: 2 });
  await p.addInitScript(snap => {
    const coll = name => ({ onSnapshot(cb) { setTimeout(() => cb({ metadata: { fromCache: false }, docs: Object.entries(snap[name] || {}).map(([id, v]) => ({ id, data: () => v })) }), 50); return () => {}; },
                            doc: () => ({ set: async () => {}, delete: async () => {} }) });
    window.claude = { use: async () => ({ collection: coll }) };
  }, snap);
  await p.route('**/pickard/index.html', async route => {   // the local server sends no charset
    const r = await route.fetch(); route.fulfill({ response: r, headers: { ...r.headers(), 'content-type': 'text/html; charset=utf-8' } });
  });
  await p.goto('http://localhost:8766/pickard/index.html', { waitUntil: 'load' }); await p.waitForTimeout(2500);
  return p;
};
const EN = '.tok[data-k="108a10.3"]';              // ἐν in "as A is in B": John adds the copula "is" under it
for (const [name, al] of [['review-opus', '#al-1'], ['review-yours', '#al-0']]) {
  p = await review();
  await p.click(al); await p.click(EN); await point(p, EN);
  await p.screenshot({ path: OUT + name + '.png', clip: { x: 0, y: 0, width: 1152, height: 400 } }); await p.close();   // the bar and 108a7–11, so the change reads at page width
}
p = await review();                                // Correct on: his rulings underlined red, the word picked, the tools below
await p.click('#c-on'); await p.waitForTimeout(400); await p.click(EN); await p.waitForTimeout(300); await point(p, EN);
await p.screenshot({ path: OUT + 'review-correct.png' }); await p.close();
await b.close();
console.log(fs.readdirSync(OUT).join(' '));
