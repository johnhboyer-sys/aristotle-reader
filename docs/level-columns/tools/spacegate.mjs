// Gate for "level by space": Greek and English scroll together; space puts each Greek line beside its English.
// Usage: node spacegate.mjs <base-url> [work/book ...]   e.g. node spacegate.mjs http://localhost:4321 Cat/1 EN/1
// Each check prints PASS/FAIL with its numbers, and says when it examined nothing.
import { chromium } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';

const BASE = process.argv[2];
const PAGES = process.argv.slice(3).length ? process.argv.slice(3) : ['Cat/1', 'EN/1', 'Pol/1', 'DA/2', 'Meta/1', 'Poet/1'];
const SIZES = [[390, 844], [844, 390], [1280, 800]];
const results = [];
const check = (page, size, name, ok, info) => { results.push({ page, size, name, ok, info }); console.log(`${ok ? 'PASS' : 'FAIL'}  ${page} ${size}  ${name}  ${info}`); };

// Pairs, measured the way the reader resolves them (anchor file + word matching), with the page as it stands.
const PAIRS = async ([work, book]) => {
  const data = await (await fetch(`/data/${work}/level/book-${String(book).padStart(2, '0')}.json`)).json();
  const fold = w => w.toLowerCase().replace(/’/g, "'");
  const proseNodes = col => { const out = []; for (const pr of col.querySelectorAll('.overlay-prose')) { const tw = document.createTreeWalker(pr, NodeFilter.SHOW_TEXT, { acceptNode: n => n.parentElement?.closest('.fn-marker, .bk-num, .eng-table') ? 2 : 1 }); while (tw.nextNode()) out.push(tw.currentNode); } return out; };
  const resolve = (nodes, refs) => { const words = nodes.flatMap(node => [...(node.textContent ?? '').matchAll(/[A-Za-z’'-]+/g)].map(m => ({ node, start: m.index, end: m.index + m[0].length, text: fold(m[0]) })));
    return refs.map(({ word, text }) => { const t = fold(text); for (let d = 0; d <= 12; d++) { const h = words[word - d]?.text === t ? words[word - d] : words[word + d]?.text === t ? words[word + d] : null; if (h) return { ...h, d }; } return null; }); };
  const lineTok = new Map(); for (const l of document.querySelectorAll('.greek-col [id^="L"]')) { const id = l.id.replace(/-c$/, ''); if (!lineTok.has(id)) lineTok.set(id, []); lineTok.get(id).push(...l.querySelectorAll('.tok')); }
  // The reader levels by the anchor set of the translation on screen; take the set that matches the page's English.
  let best = null;
  for (const [key, set] of Object.entries(data.t)) {
    const byCh = new Map(); for (const a of set.a) { if (!byCh.has(a[3])) byCh.set(a[3], []); byCh.get(a[3]).push(a); }
    const firstOnLine = new Map(); let exact = 0;
    for (const [ch, refs] of byCh) {
      const rows = [...document.querySelectorAll(`.seg-row[data-chapter="${ch}"]`)];
      const words = resolve(rows.flatMap(r => { const e = r.querySelector(':scope > .english-col'); return e ? proseNodes(e) : []; }), refs.map(a => ({ word: a[4], text: a[5] })));
      refs.forEach((a, i) => { const tok = lineTok.get(`L${a[0]}-${a[1]}`)?.[a[2]], w = words[i]; if (!tok || !w || w.d > 3) return; if (w.d === 0) exact++;
        const line = tok.closest('[id^="L"]'); if (!line || firstOnLine.has(line)) return;
        const rg = document.createRange(); rg.setStart(w.node, w.start); rg.setEnd(w.node, w.end); const er = rg.getClientRects()[0]; if (!er) return;
        firstOnLine.set(line, Math.abs(tok.getBoundingClientRect().top - er.top)); });
    }
    if (!best || exact > best.exact) best = { key, exact, d: [...firstOnLine.values()].sort((x, y) => x - y) };
  }
  const d = best.d;
  return { key: best.key, n: d.length, median: d[d.length >> 1] ?? null, p90: d[Math.floor(d.length * 0.9)] ?? null, max: d.at(-1) ?? null };
};

const STATE = () => {
  const body = document.querySelector('.reader-body') ?? document.body;
  const moved = [...body.querySelectorAll('*')].filter(e => { const t = getComputedStyle(e).transform; return t !== 'none' && t !== 'matrix(1, 0, 0, 1, 0, 0)'; }).length;
  const anims = body.getAnimations({ subtree: true }).filter(a => a.animationName?.startsWith?.('reader-level')).length;
  const gaps = body.querySelectorAll('.lv-gap').length, spaces = [...body.querySelectorAll('.lv-espace')];
  // every English space must follow a sentence end
  const midSentence = spaces.filter(s => { let n = s.previousSibling; let t = ''; while (n && t.trim().length < 1) { t = (n.textContent ?? '') + t; n = n.previousSibling; }
    return !/[.;:?!·][”’"')\]]*\s*$/.test(t); }).length;
  // Greek lines must not overlap
  let overlaps = 0; const lines = [...body.querySelectorAll('.greek-col [id^="L"]')].map(l => l.getBoundingClientRect()).filter(r => r.height);
  for (let i = 1; i < lines.length; i++) if (lines[i].top < lines[i - 1].bottom - 1 && Math.abs(lines[i].left - lines[i - 1].left) < 40) overlaps++;
  const english = [...body.querySelectorAll('.english-col')].map(e => e.textContent).join('');
  return { moved, anims, gaps, spaces: spaces.length, midSentence, overlaps, lines: lines.length, h: document.documentElement.scrollHeight, english };
};

const b = await chromium.launch({ channel: 'chrome' });
for (const pg of PAGES) {
  const [work, book] = pg.split('/');
  for (const [W, H] of SIZES) {
    const size = `${W}x${H}`;
    const ctx = await b.newContext({ viewport: { width: W, height: H } });
    const open = async (level) => {
      const p = await ctx.newPage();
      await p.addInitScript(lv => { localStorage.setItem('reader-view', 'both'); localStorage.setItem('reader-level-notice', '1'); localStorage.setItem('reader-level', lv); }, level);
      await p.goto(`${BASE}/${work}/book/${book}/`, { waitUntil: 'networkidle', timeout: 180000 }); await p.waitForTimeout(3000);
      return p;
    };
    const off = await open('0'); const sOff = await off.evaluate(STATE); const pOff = await off.evaluate(PAIRS, [work, +book]); await off.close();
    const t0 = Date.now(); const on = await open('1'); const loadMs = Date.now() - t0;
    const s = await on.evaluate(STATE); const pairs = await on.evaluate(PAIRS, [work, +book]);
    check(pg, size, 'something was spaced', s.gaps + s.spaces > 0, `gaps ${s.gaps} englishSpaces ${s.spaces} (lines ${s.lines})`);
    check(pg, size, 'nothing slides', s.moved === 0 && s.anims === 0, `transformed ${s.moved} levelAnims ${s.anims}`);
    check(pg, size, 'pairs level', pairs.n > 0 && pairs.median <= 4 && pairs.p90 <= 60, `${pairs.key} n ${pairs.n} median ${pairs.median?.toFixed(0)} p90 ${pairs.p90?.toFixed(0)} max ${pairs.max?.toFixed(0)}  (off: median ${pOff.median?.toFixed(0)} p90 ${pOff.p90?.toFixed(0)})`);
    check(pg, size, 'English breaks only at sentence ends', s.spaces === 0 || s.midSentence === 0, `${s.midSentence} of ${s.spaces} mid-sentence`);
    check(pg, size, 'Greek lines do not overlap', s.overlaps === 0, `${s.overlaps} overlaps in ${s.lines} lines`);
    check(pg, size, 'English text unchanged', s.english === sOff.english, s.english === sOff.english ? 'identical' : `differs (len ${s.english.length} vs ${sOff.english.length})`);
    check(pg, size, 'page growth', true, `${sOff.h} -> ${s.h} px (+${(100 * (s.h / sOff.h - 1)).toFixed(1)}%), load ${loadMs} ms`);
    // switch off in Aa: everything added goes away
    await on.evaluate(() => { localStorage.setItem('reader-level', '0'); });
    const box = on.locator('label.b-chk', { hasText: 'Level columns' });
    await on.locator('[data-aa]').click(); await on.waitForTimeout(700);
    if (await box.count()) {
      await box.scrollIntoViewIfNeeded(); await box.click(); await on.waitForTimeout(1500);
      const s2 = await on.evaluate(STATE);
      check(pg, size, 'switch off removes all space', s2.gaps === 0 && s2.spaces === 0 && s2.english === sOff.english, `gaps ${s2.gaps} spaces ${s2.spaces} text ${s2.english === sOff.english ? 'identical' : 'differs'}`);
      await box.click(); await on.waitForTimeout(2000); await on.locator('[data-aa]').click(); await on.waitForTimeout(300);
      const s3 = await on.evaluate(STATE);
      check(pg, size, 'switch back on respaces the same', s3.gaps === s.gaps && s3.spaces === s.spaces, `gaps ${s3.gaps}/${s.gaps} spaces ${s3.spaces}/${s.spaces}`);
    } else { check(pg, size, 'Aa switch found', false, 'no Level columns switch in the open Aa panel (examined nothing)'); await on.locator('[data-aa]').click(); }
    // rotate / resize: respaced from clean, place kept
    if (W < H) {
      await on.evaluate(() => scrollTo(0, document.documentElement.scrollHeight * 0.4)); await on.waitForTimeout(500);
      // the English text at 40% down the screen: a snippet of 40 characters from the caret there
      const mark = await on.evaluate(() => { const c = document.caretRangeFromPoint(innerWidth * 0.75, innerHeight * 0.4); if (!c || !c.startContainer.parentElement?.closest('.english-col')) return null;
        const t = c.startContainer.textContent.slice(c.startOffset, c.startOffset + 40); return t.trim().length >= 15 ? { text: t, top: c.getBoundingClientRect().top } : null; });
      await on.setViewportSize({ width: H, height: W }); await on.waitForTimeout(3000);
      const s4 = await on.evaluate(STATE); const p4 = await on.evaluate(PAIRS, [work, +book]);
      check(pg, size, 'after rotate: pairs level, no stale space', p4.median <= 4 && p4.p90 <= 60 && s4.midSentence === 0 && s4.overlaps === 0, `median ${p4.median?.toFixed(0)} p90 ${p4.p90?.toFixed(0)} spaces ${s4.spaces} mid ${s4.midSentence}`);
      const back = mark && await on.evaluate(t => { for (const col of document.querySelectorAll('.english-col')) { const tw = document.createTreeWalker(col, NodeFilter.SHOW_TEXT); let text = '', nodes = [];
          while (tw.nextNode()) { nodes.push([tw.currentNode, text.length]); text += tw.currentNode.textContent; }
          const at = text.indexOf(t); if (at < 0) continue; const [node, base] = nodes.findLast(([, b]) => b <= at); const r = document.createRange(); r.setStart(node, Math.min(at - base, node.length)); r.collapse(true);
          const top = r.getBoundingClientRect().top; return top > -10 && top < innerHeight + 10; } return false; }, mark.text);
      // Informational: the reader loses its place on a resize with levelling off too, live included (pre-existing; see
      // rotchk). Gate it once that has its own fix.
      check(pg, size, 'after rotate: place kept (info, pre-existing)', true, mark ? `"${mark.text.slice(0, 30)}" ${back ? 'still on screen' : 'lost'}` : 'no mark (examined nothing)');
    }
    await ctx.close();
  }
}
await b.close();
const fails = results.filter(r => !r.ok);
console.log(`\n${results.length} checks, ${fails.length} failed`);
process.exit(fails.length ? 1 : 0);
