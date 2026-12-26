// Where the page goes after a tap: the dictionary never covers the word, and a match out of sight is scrolled to. Real
// taps and clicks, in Chromium, on the built site. node tap-cases.mjs <base> [part]
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.env.NODE_PATH ? process.env.NODE_PATH + '/x.js' : import.meta.url)('playwright');
const [base, only = ''] = process.argv.slice(2);
const browser = await chromium.launch();
let bad = 0, good = 0;
const ok = (n, v, x = '') => { if (v) good++; else bad++; if (!v || process.env.V) console.log(v ? 'ok  ' : 'FAIL', n, v ? '' : JSON.stringify(x).slice(0, 500)); };
const G = '.greek-col .tok', E = '.wl-w';

const inPage = () => {
  const r = (e) => e.getClientRects()[0];
  const bar = () => document.querySelector('.b-rh').offsetHeight;
  const foot = () => { const s = document.querySelector('.b-side'); return s && innerWidth <= 700 ? s.getBoundingClientRect().top : innerHeight; };
  const inSight = (e) => { const q = r(e); return q.top >= bar() - 1 && q.bottom <= foot() + 1; };
  const src = () => document.querySelector('[data-wl-src]') ?? document.querySelector('.tok.active');
  const match = () => { const s = document.querySelector('[data-wl-src]'); return s ? [...document.querySelectorAll(s.matches('.tok') ? '.wl-w[data-wl]' : '.tok[data-wl]')] : []; };
  window.P = { r, bar, foot, inSight,
    state: () => {
      const s = src(), m = match();
      return { word: s?.textContent, y: s && Math.round(r(s).top), seen: !!s && inSight(s), match: m.length,
        matchSeen: m.some((e) => { const q = r(e); return q.bottom > bar() + 4 && q.top < foot() - 4; }),
        ys: m.slice(0, 4).map((e) => Math.round(r(e).top)), foot: Math.round(foot()), panel: document.querySelectorAll('.b-side').length,
        arrow: !!document.querySelector('.wl-edge'), scroll: Math.round(scrollY) };
    },
    top: (sel, i) => r(document.querySelectorAll(sel)[i]).top,
    put: (sel, i, y) => scrollTo({ top: scrollY + r(document.querySelectorAll(sel)[i]).top - y, behavior: 'instant' }),
    // The tapped word's place frame by frame.
    film: (ms, sel, i) => new Promise((done) => { const e = document.querySelectorAll(sel)[i], out = [], t = performance.now(); const f = () => { out.push(r(e).top); if (performance.now() - t < ms) requestAnimationFrame(f); else done(out); }; f(); }) };
};
const open = async (book, [width, height], ls = {}, more = {}) => {
  const p = await (await browser.newContext({ viewport: { width, height }, hasTouch: width < 700, isMobile: width < 700, ...more })).newPage();
  p.errs = []; p.on('pageerror', (e) => p.errs.push(e.message));
  await p.addInitScript((o) => { for (const [k, v] of Object.entries(o)) localStorage.setItem(k, v); },
    { 'reader-view': 'both', 'reader-trans-EN': 'ostwald', 'reader-word-links': '1', 'reader-level-notice': '1', 'reader-word-links-notice': '1', ...ls });
  await p.goto(`${base}/EN/book/${book}/`);
  await p.waitForSelector(ls['reader-word-links'] === '0' ? '.reader-body .tok' : '.wl-w');
  await p.waitForTimeout(1800);
  await p.evaluate(inPage);
  return p;
};
// Level columns moves the Greek at its own pace, so ask again until the word is there, and never tap one out of sight.
const put = async (p, sel, i, y) => {
  let at = NaN;
  for (let k = 0; k < 16 && !(Math.abs(at - y) < 4); k++) { await p.evaluate(([s, i, y]) => P.put(s, i, y), [sel, i, y]); await p.waitForTimeout(60); at = await p.evaluate(([s, i]) => P.top(s, i), [sel, i]); }
  await p.waitForTimeout(120);
  if (at < 60 || at > p.viewportSize().height - 34) throw new Error(`the word could not be put in sight: ${at}`);
};
const press = async (p, sel, i) => {
  const [x, y] = await p.evaluate(([s, i]) => { const q = P.r(document.querySelectorAll(s)[i]); return [q.left + q.width / 2, q.top + q.height / 2]; }, [sel, i]);
  if (p.viewportSize().width < 700) await p.touchscreen.tap(x, y); else await p.mouse.click(x, y);
};
const state = (p) => p.evaluate(() => P.state());
const count = (p, s) => p.evaluate((s) => document.querySelectorAll(s).length, s);
const shut = async (p) => { for (let k = 0; k < 2; k++) { await p.keyboard.press('Escape'); await p.waitForTimeout(420); } };
const oneWay = (f) => { const d = f.slice(1).map((v, i) => v - f[i]).filter((v) => Math.abs(v) > 3); return d.every((v) => v > 0) || d.every((v) => v < 0); };
const answered = (s) => s.matchSeen || !s.match || s.arrow;

const parts = [];
for (const size of [[390, 844], [402, 714]]) for (const lv of ['1', '0']) parts.push([`sheet ${size[0]} ${lv}`, async (N) => {
  const p = await open(6, size, { 'reader-level': lv }), n = await count(p, G);
  for (const [f, y] of [[.2, .8], [.5, .9], [.7, .6]]) {
    const i = Math.floor(n * f), M = `${N} at ${y}`;
    await put(p, G, i, size[1] * y); await press(p, G, i); await p.waitForTimeout(550);
    let s = await state(p); ok(`${M}: first tap keeps the word in sight`, s.seen && answered(s), s);
    const film = p.evaluate(([s, i]) => P.film(700, s, i), [G, i]); await press(p, G, i); const run = await film; await p.waitForTimeout(250);
    s = await state(p); ok(`${M}: the dictionary leaves the word in sight, in one movement`, s.panel === 1 && s.seen && oneWay(run), { s, run: [run[0], run.at(-1)] });
    ok(`${M}: its match too, or the arrow`, answered(s), s);
    for (const dir of ['Next', 'Next', 'Next', 'Next', 'Next', 'Next', 'Previous', 'Previous']) {
      await p.getByRole('button', { name: new RegExp(dir + ' word') }).first().tap(); await p.waitForTimeout(480);
      s = await state(p); ok(`${M}: ${dir} word stays in sight`, s.seen && s.panel === 1, s);
    }
    await shut(p); s = await state(p); ok(`${M}: closed`, s.panel === 0, s);
  }
  const i = Math.floor(n * .33); await put(p, G, i, 150); await press(p, G, i); await p.waitForTimeout(500);
  let a = await state(p);
  if (a.matchSeen && a.ys.some((y) => y < size[1] * .36)) {
    await press(p, G, i); await p.waitForTimeout(700); const b = await state(p);
    ok(`${N}: a word already clear stays where it is`, Math.abs(b.scroll - a.scroll) < 2 && Math.abs(b.y - a.y) < 2, { a, b });
  }
  await shut(p);
  await put(p, G, n - 2, size[1] * .85); await press(p, G, n - 2); await p.waitForTimeout(500); await press(p, G, n - 2); await p.waitForTimeout(800);
  a = await state(p); ok(`${N}: the last words of the book`, a.panel === 1 && a.seen, a);
  ok(`${N}: no errors`, !p.errs.length, p.errs); await p.context().close();
}]);
parts.push(['kyria', async () => { for (const size of [[390, 844], [402, 714]]) for (const lv of ['1', '0']) {
  const N = `κύρια ${size[0]} level ${lv}`, p = await open(6, size, { 'reader-level': lv });
  const i = await p.evaluate(() => [...document.querySelectorAll('.greek-col .tok')].indexOf([...document.querySelectorAll('#L1139a-18 .tok, #L1139a-18-c .tok')].find((e) => e.textContent.startsWith('κύρι'))));
  await put(p, G, i, size[1] * .55); await press(p, G, i); await p.waitForTimeout(550);
  let s = await state(p); ok(`${N}: first tap shows word and match`, i >= 0 && s.seen && s.matchSeen && !s.arrow, s);
  await press(p, G, i); await p.waitForTimeout(800); s = await state(p);
  ok(`${N}: with the dictionary, the word and its match above it`, s.panel === 1 && s.seen && s.matchSeen, s);
  if (process.env.SHOT) await p.screenshot({ path: `${process.env.SHOT}/kyria-${size[0]}-${lv}.png` });
  await p.context().close();
} }]);
parts.push(['alone', async () => {
  for (const [name, ls] of [['links off', {}], ['Greek only', { 'reader-view': 'greek' }], ['Ross', { 'reader-trans-EN': 'ross' }]]) {
    const p = await open(6, [390, 844], { 'reader-word-links': '0', ...ls }), n = await count(p, G);
    for (const f of [.3, .995]) {
      const i = Math.floor(n * f); await put(p, G, i, 700); await press(p, G, i); await p.waitForTimeout(850);
      let s = await state(p); ok(`${name}: the dictionary leaves the word in sight (${f})`, s.panel === 1 && s.seen, s);
      await p.getByRole('button', { name: /Next word/ }).first().tap(); await p.waitForTimeout(450);
      s = await state(p); ok(`${name}: the next word too`, s.seen, s); await shut(p);
    }
    await p.context().close();
  }
  const p = await open(6, [390, 844], {}, { reducedMotion: 'reduce' }), i = Math.floor(await count(p, G) * .4);
  await put(p, G, i, 700); await press(p, G, i); await p.waitForTimeout(300);
  const film = p.evaluate(([s, i]) => P.film(600, s, i), [G, i]); await press(p, G, i); const run = [...new Set((await film).map(Math.round))], s = await state(p);
  ok('less motion: there at once', s.seen && run.length <= 3, { s, run }); await p.context().close();
}]);
// Words near where a chapter begins and ends, where the column can't always slide.
for (const size of [[390, 844], [1280, 800]]) for (const lv of ['1', '0']) parts.push([`match ${size[0]} ${lv}`, async (N) => {
  const p = await open(10, size, { 'reader-level': lv }); let far = 0, shown = 0, near = 0, late = 0;
  for (const sel of [G, E]) {
    const spots = await p.evaluate((sel) => {
      const at = new Map([...document.querySelectorAll(sel)].map((e, i) => [e, i])), out = [];
      for (const ch of new Set([...document.querySelectorAll('.seg-row')].map((r) => r.dataset.chapter))) {
        const w = [...document.querySelectorAll(`.seg-row[data-chapter="${ch}"]`)].flatMap((r) => [...r.querySelectorAll(sel)]);
        for (const k of [6, 25, w.length - 25, w.length - 6]) if (w[k]) out.push(at.get(w[k]));
      }
      return out;
    }, sel);
    for (const i of spots.slice(0, 24)) {
      await put(p, sel, i, size[1] * (.3 + .55 * ((i * 7) % 10) / 10));
      const s0 = await p.evaluate(() => scrollY), film = p.evaluate(([s, i]) => P.film(480, s, i), [sel, i]); await press(p, sel, i);
      const run = await film; let s = await state(p); if (!s.word) continue;
      if (!answered(s)) { await p.waitForTimeout(500); s = await state(p); late++; }       // a busy machine: look once more
      ok(`${N}: tapped word in sight, one movement`, s.seen && oneWay(run), s);
      if (s.match) {
        ok(`${N}: match in sight, or the arrow`, answered(s), s);
        if (Math.abs(s.scroll - s0) > 2) { far++; if (s.matchSeen) shown++; else ok(`${N}: too far apart to fit`, Math.min(...s.ys.map((y) => Math.abs(y - s.y))) > (s.foot - 60) * .8, s); } else near++;
      }
      await p.evaluate(() => document.querySelector('.b-bookh').click()); await p.waitForTimeout(360);
    }
  }
  ok(`${N}: enough tried, no errors`, far + near > 20 && !p.errs.length, [far, near, p.errs]);
  console.log(`     ${N}: ${far} scrolled to a match, ${shown} of them shown whole; ${near} needed no scroll${late ? `; ${late} looked at twice` : ''}`); await p.context().close();
}]);
parts.push(['computer', async () => {
  for (const lv of ['1', '0']) for (const wl of ['1', '0']) {
    const p = await open(6, [1280, 800], { 'reader-level': lv, 'reader-word-links': wl }), i = Math.floor(await count(p, G) * .45);
    await put(p, G, i, 600); if (wl === '1') { await press(p, G, i); await p.waitForTimeout(550); }
    const a = await p.evaluate(([s, i]) => P.top(s, i), [G, i]); await press(p, G, i); await p.waitForTimeout(900);
    const b = await p.evaluate(([s, i]) => [P.top(s, i), document.querySelectorAll('.b-side').length], [G, i]);
    ok(`computer, level ${lv}, links ${wl}: opening the dictionary leaves the word where it was`, b[1] === 1 && Math.abs(b[0] - a) < 2, { a, b }); await p.context().close();
  }
  const p = await open(1, [1280, 800]); await put(p, G, 300, 400); const s0 = await p.evaluate(() => scrollY);
  for (const [x, y] of [[300, 200], [300, 500], [800, 400]]) { await p.mouse.move(x, y); await p.waitForTimeout(500); }
  ok('pointing never scrolls', (await p.evaluate(() => scrollY)) === s0); await p.context().close();
}]);

const list = parts.filter(([n]) => n.includes(only));
await Promise.all([0, 1, 2].map(async () => { for (let j; (j = list.shift());) try { await j[1](j[0]); } catch (e) { ok(j[0] + ' ran to the end', false, String(e).slice(0, 300)); } }));
await browser.close(); console.log(good, 'passed,', bad, 'failed');
