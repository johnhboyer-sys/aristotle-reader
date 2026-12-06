// Level columns in the app (dev server): distance from a Greek anchor token near the reading line to its English anchor word,
// setting off vs on. Usage: node appmeasure.mjs Work:book:key[:transId] ... ; env W,H for the viewport.
import { chromium } from '/Users/johnboyer/Developer/moerbeke/node_modules/playwright-core/index.mjs';
import fs from 'fs';
const LV = process.env.LV || '/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns/pipeline/data/level';
const W = +(process.env.W || 1280), Hh = +(process.env.H || 800);
const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
for (const spec of process.argv.slice(2)) {
  const [work, n, key0, tid] = spec.split(':'); const key = key0.replace('%', ':');
  const A = JSON.parse(fs.readFileSync(`${LV}/${work}/book-${n.padStart(2, '0')}.json`, 'utf8')).t[key].a;
  const line = [];
  for (const on of [false, true]) {
    const ctx = await b.newContext({ viewport: { width: W, height: Hh } });
    await ctx.addInitScript(o => { localStorage.setItem('reader-view', 'both'); if (!o) localStorage.setItem('reader-level', '0'); else localStorage.removeItem('reader-level'); }, on);
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto(`http://127.0.0.1:4391/${work}/book/${n}/${tid ? '?trans=' + tid : ''}`, { waitUntil: 'networkidle', timeout: 120000 }); await p.waitForTimeout(2500);
    const Hd = await p.evaluate(() => document.documentElement.scrollHeight), d = [];
    for (let f = 0.03; f < 0.97; f += 0.02) {
      await p.evaluate(y => scrollTo(0, y), Math.round(Hd * f)); await p.waitForTimeout(80);
      d.push(...await p.evaluate(A => {
        const R = innerHeight * 0.36, words = {};
        if (!window.__lcw) {
          for (const row of document.querySelectorAll('.seg-row[data-chapter]')) {
            const c = row.dataset.chapter, ec = row.querySelector('.english-col'); if (!ec) continue;
            for (const pr of ec.querySelectorAll('.overlay-prose')) {
              const tw = document.createTreeWalker(pr, NodeFilter.SHOW_TEXT, { acceptNode: t => t.parentElement.closest('.fn-marker, .bk-num, .eng-table') ? 2 : 1 });
              while (tw.nextNode()) for (const m of tw.currentNode.nodeValue.matchAll(/[A-Za-z’'-]+/g)) (words[c] ||= []).push([tw.currentNode, m.index, m[0]]);
            }
          }
          window.__lcw = words;
        }
        const ws = window.__lcw, out = [];
        for (const [col, line, tok, ch, wi, w] of A) {
          const id = `L${col}-${line}`; const toks = [document.getElementById(id), document.getElementById(id + '-c')].filter(Boolean).flatMap(e => [...e.querySelectorAll('.tok')]);
          const te = toks[tok]; if (!te) continue; const gr = te.getBoundingClientRect(); if (Math.abs(gr.top + gr.height / 2 - R) > 40) continue;
          const x = (ws[ch] || [])[wi]; if (!x || x[2].toLowerCase().replace(/’/g, "'") !== w.toLowerCase().replace(/’/g, "'")) continue;
          const r = document.createRange(); r.setStart(x[0], x[1]); r.setEnd(x[0], x[1] + x[2].length); const er = r.getBoundingClientRect();
          out.push(Math.abs((er.top + er.height / 2) - (gr.top + gr.height / 2)));
        }
        return out;
      }, A));
    }
    const lc = await p.evaluate(() => ({ anim: [...document.querySelectorAll('.english-col *, .greek-col *')].filter(e => getComputedStyle(e).animationName !== 'none').length, tf: [...document.querySelectorAll('.english-col, .greek-col, .english-col > *, .greek-col > *')].filter(e => getComputedStyle(e).transform !== 'none').length }));
    d.sort((x, y) => x - y);
    line.push(`${on ? 'on ' : 'off'}: median ${Math.round(d[d.length >> 1] ?? NaN)} px, 90th ${Math.round(d[Math.floor(d.length * 0.9)] ?? NaN)} (n=${d.length}; animated ${lc.anim}, transformed ${lc.tf}${errs.length ? '; ERRORS ' + errs.join(' | ').slice(0, 200) : ''})`);
    await ctx.close();
  }
  console.log(spec.padEnd(24), line.join('  |  '));
}
await b.close();
