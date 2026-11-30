// Acceptance test for the final pair: <round>/B/index.html (compare) and <round>/D/index.html (solo).
// Usage (from the hill folder): node accept.js r5            -> prints PASS/FAIL lines, exits 1 on any FAIL.
// Every check below reproduces a defect a critic found in round 4. Each check says how many things it examined,
// so a check that examined nothing shows up as a FAIL, not a silent pass.
//
// Hooks the pages must carry (data-test attributes):
//  B: back (link to D), settings (button), settings-close (button inside the open panel),
//     passage-label (text naming the passage, e.g. "402a1–4"), quote-ref (links to a quoted Aristotle line; data-ref="402a10"),
//     bar-label (text label inside each chart bar), column (desktop column per commentator, with data-by and data-open="true|false").
//     Every rendered note carries data-note-id="<note id>" (Themistius parts: them-1-p1, them-1-p2, them-1-p3).
//  D: title (the commentator name in the header), commentators (button opening the commentator list),
//     switch-<commentatorId> (entry in that list), compare (link to B), quote-ref (data-ref="402a10"),
//     quoted-line (the element showing the quoted Aristotle line once a quote-ref is tapped).
const { chromium, devices } = require('playwright');
const path = require('path');
const fs = require('fs');
const round = process.argv[2] || 'r5';
const root = path.resolve(__dirname, round);
const B = 'file://' + path.join(root, 'B/index.html');
const D = 'file://' + path.join(root, 'D/index.html');
const data = JSON.parse(fs.readFileSync(path.join(__dirname, 'data/commentary.json'), 'utf8'));
const noteIds = data.notes.filter(n => !n.lost).map(n => ({ by: n.by, id: n.id }))
  .filter(n => n.id !== 'them-1')
  .concat([1, 2, 3].map(i => ({ by: 'themistius', id: 'them-1-p' + i })));
const phones = {
  'iPhone 13': devices['iPhone 13'],
  'iPhone SE': devices['iPhone SE'],
  'Pixel 7': devices['Pixel 7'],
  '320px': { ...devices['iPhone SE'], viewport: { width: 320, height: 568 }, screen: { width: 320, height: 568 } },
};
let fails = 0;
const report = (ok, name, detail) => { if (!ok) fails++; console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  — ' + detail : ''}`); };

async function open(ctx, url) {
  const p = await ctx.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto(url, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(250);
  p._errs = errs;
  return p;
}
const inView = async (p, loc) => {
  if (!(await loc.count())) return false;
  const bb = await loc.first().boundingBox(); if (!bb) return false;
  const vw = p.viewportSize();
  return bb.x >= -1 && bb.y >= -1 && bb.x + bb.width <= vw.width + 1 && bb.y + bb.height <= vw.height + 1;
};
// height of sticky/fixed chrome covering the top of the screen while reading
const stickyCover = p => p.evaluate(() => {
  let maxBottom = 0;
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    if (cs.position !== 'sticky' && cs.position !== 'fixed') continue;
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const r = el.getBoundingClientRect();
    if (r.height < 2 || r.bottom <= 0 || r.top > 200 || r.width < innerWidth * 0.5) continue;
    maxBottom = Math.max(maxBottom, r.bottom);
  }
  return Math.round(maxBottom);
});
// visible controls smaller than 44px in either dimension
const smallTargets = p => p.evaluate(() => {
  const out = [];
  for (const el of document.querySelectorAll('a[href], button, select, input, summary, [role=button], [role=tab]')) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || el.closest('[hidden],[aria-hidden=true]')) continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    if (r.width < 44 || r.height < 44) out.push(`${(el.textContent || el.getAttribute('aria-label') || el.tagName).trim().slice(0, 24)} ${Math.round(r.width)}x${Math.round(r.height)}`);
  }
  return out;
});

(async () => {
  const br = await chromium.launch();
  for (const f of ['B/index.html', 'D/index.html']) report(fs.existsSync(path.join(root, f)), `${round}/${f} exists`);

  // 1. No sideways scroll, header controls on screen, no script errors: every note, every phone, both pages.
  for (const [dev, cfg] of Object.entries(phones)) {
    const ctx = await br.newContext(cfg);
    let bad = [], n = 0;
    for (const { by, id } of noteIds) {
      for (const [pg, url] of [['B', B], ['D', D]]) {
        const p = await open(ctx, `${url}#by=${by}&note=${id}`); n++;
        const sw = await p.evaluate(() => document.documentElement.scrollWidth);
        const vw = p.viewportSize().width;
        if (sw > vw) bad.push(`${pg} ${id}: page ${sw}px wide`);
        if (pg === 'B' && !(await inView(p, p.locator('[data-test=settings]')))) bad.push(`B ${id}: Settings not fully on screen`);
        if (pg === 'B' && !(await inView(p, p.locator('[data-test=back]')))) bad.push(`B ${id}: back link not fully on screen`);
        if (pg === 'D') { const t = p.locator('[data-test=title]'); if (await t.count()) { const clip = await t.first().evaluate(e => e.scrollWidth > e.clientWidth + 1); if (clip) bad.push(`D ${id}: title clipped`); } else bad.push(`D ${id}: no title hook`); }
        if (p._errs.length) bad.push(`${pg} ${id}: script error ${p._errs[0]}`);
        await p.close();
      }
    }
    report(n > 0 && bad.length === 0, `[${dev}] ${n} pages: no sideways scroll, header on screen, no errors`, bad.slice(0, 6).join('; ') + (bad.length > 6 ? ` (+${bad.length - 6} more)` : ''));
    await ctx.close();
  }

  // 2. Phone: tap targets, sticky chrome while reading, controls reachable mid-page, came-from note near the top, page length.
  for (const dev of ['iPhone 13', 'iPhone SE']) {
    const ctx = await br.newContext(phones[dev]);
    for (const [pg, url, start] of [['B', B, '#by=themistius&note=them-1-p1'], ['B', B, '#by=philoponus&note=phil-1'], ['D', D, '#by=philoponus&note=phil-1'], ['D', D, '#by=themistius&note=them-1-p2']]) {
      const p = await open(ctx, url + start);
      const small = await smallTargets(p);
      report(small.length === 0, `[${dev}] ${pg} ${start}: every control at least 44x44`, small.slice(0, 8).join('; '));
      const H = await p.evaluate(() => document.documentElement.scrollHeight);
      await p.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight * 0.55));
      await p.waitForTimeout(300);
      const cover = await stickyCover(p);
      report(cover <= 130, `[${dev}] ${pg} ${start}: sticky chrome while reading <= 130px`, `covers ${cover}px of ${p.viewportSize().height}`);
      if (pg === 'B') {
        report(await inView(p, p.locator('[data-test=back]')) && await inView(p, p.locator('[data-test=settings]')),
          `[${dev}] B ${start}: back and Settings reachable mid-page without scrolling up`);
        report(H <= 5200, `[${dev}] B ${start}: page length on first load <= 5200px`, `${H}px`);
        const id = start.split('note=')[1];
        const top = await p.evaluate(i => { const e = document.querySelector(`[data-note-id="${i}"]:not([data-test="bar"])`); return e ? e.getBoundingClientRect().top + scrollY : null; }, id);
        report(top !== null && top <= 2 * p.viewportSize().height, `[${dev}] B ${start}: the note you came from starts within two screens`, top === null ? 'note not rendered with data-note-id' : `${Math.round(top)}px down`);
      }
      await p.close();
    }
    await ctx.close();
  }

  // 3. B phone: settings panel can be closed from where it opens.
  {
    const ctx = await br.newContext(phones['iPhone SE']);
    const p = await open(ctx, B + '#by=philoponus&note=phil-1');
    const s = p.locator('[data-test=settings]');
    if (await s.count()) { await s.first().tap(); await p.waitForTimeout(400); }
    report(await inView(p, p.locator('[data-test=settings-close]')), '[iPhone SE] B: Settings opens with its close control on screen');
    await p.close(); await ctx.close();
  }

  // 4. B phone: tapping a quote of 402a10 shows 402a10.
  for (const dev of ['iPhone 13', 'iPhone SE']) {
    const ctx = await br.newContext(phones[dev]);
    const p = await open(ctx, B + '#by=philoponus&note=phil-1');
    const q = p.locator('[data-test=quote-ref][data-ref="402a10"]');
    let ok = false, why = 'no quote-ref with data-ref=402a10';
    if (await q.count()) {
      await q.first().scrollIntoViewIfNeeded(); await q.first().tap(); await p.waitForTimeout(500);
      const label = await p.locator('[data-test=passage-label]').first().textContent().catch(() => '');
      const seen = await p.evaluate(() => [...document.querySelectorAll('body *')].some(e => e.children.length === 0 && /402a10\b/.test(e.textContent) && (() => { const r = e.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight && r.height > 0; })()));
      ok = /402a10/.test(label || '') && seen; why = `passage label "${(label || '').trim()}", 402a10 on screen: ${seen}`;
    }
    report(ok, `[${dev}] B: quote link 402a10 moves to the passage holding 402a10 and shows it`, why);
    await p.close(); await ctx.close();
  }

  // 5. D phone: tapping a quote of 402a10 shows the quoted line on screen, not hidden in a scroll box.
  for (const dev of ['iPhone 13', 'iPhone SE']) {
    const ctx = await br.newContext(phones[dev]);
    const p = await open(ctx, D + '#by=philoponus&note=phil-1');
    const q = p.locator('[data-test=quote-ref][data-ref="402a10"]');
    let ok = false, why = 'no quote-ref with data-ref=402a10';
    if (await q.count()) {
      await q.first().scrollIntoViewIfNeeded(); await q.first().tap(); await p.waitForTimeout(500);
      const ql = p.locator('[data-test=quoted-line]');
      ok = await inView(p, ql) && await ql.first().evaluate(e => { const r = e.getBoundingClientRect(); const t = document.elementFromPoint(r.left + r.width / 2, r.top + Math.min(r.height / 2, 10)); return !!t && (e.contains(t) || t.contains(e)); });
      why = ok ? '' : 'quoted line not visible on screen';
    }
    report(ok, `[${dev}] D: quote link 402a10 shows the quoted line on screen`, why);
    await p.close(); await ctx.close();
  }

  // 6. D: switching commentator keeps the place.
  {
    const ctx = await br.newContext(phones['iPhone 13']);
    const p = await open(ctx, D + '#by=themistius&note=them-1-p2');
    const m = p.locator('[data-test=commentators]');
    let hash = '';
    if (await m.count()) { await m.first().tap(); await p.waitForTimeout(400); const sw = p.locator('[data-test=switch-simplicius]'); if (await sw.count()) { await sw.first().tap(); await p.waitForTimeout(500); hash = await p.evaluate(() => location.hash); } }
    report(/note=simp-4\b/.test(hash), 'D: from Themistius on 402a4–7, switching to Simplicius opens his note on 402a4–7 (simp-4)', `hash ${hash || '(nothing happened)'}`);
    await p.close();
    // the commentator list must not call Themistius silent where his paragraph runs (402a1–22)
    const p2 = await open(ctx, D + '#by=philoponus&note=phil-6');
    let txt = '';
    if (await p2.locator('[data-test=commentators]').count()) { await p2.locator('[data-test=commentators]').first().tap(); await p2.waitForTimeout(400); txt = await p2.locator('[data-test=switch-themistius]').first().textContent().catch(() => ''); }
    report(!!txt && !/nothing|no note/i.test(txt), 'D: on 402a8 the list does not call Themistius silent (his paragraph runs to 402a22)', `entry reads "${(txt || '').trim().replace(/\s+/g, ' ')}"`);
    await p2.close(); await ctx.close();
  }

  // 7. Themistius parts round-trip between D and B.
  {
    const ctx = await br.newContext(phones['iPhone 13']);
    const bad = [];
    for (const part of ['them-1-p1', 'them-1-p2', 'them-1-p3']) {
      const p = await open(ctx, D + `#by=themistius&note=${part}`);
      const c = await p.locator('[data-test=compare]').first().getAttribute('href').catch(() => null);
      if (!c || !c.includes(`note=${part}`)) bad.push(`D ${part} compare href ${c}`);
      await p.close();
      const q = await open(ctx, B + `#by=themistius&note=${part}`);
      const b = await q.locator('[data-test=back]').first().getAttribute('href').catch(() => null);
      if (!b || !b.includes(`note=${part}`)) bad.push(`B ${part} back href ${b}`);
      const books = await q.evaluate(pt => [...document.querySelectorAll(`[data-note-id="${pt}"]:not([data-test="bar"]) a[href*="D/index.html"]`)].map(a => a.getAttribute('href')), part);
      for (const h of books) if (!h.includes(`note=${part}`)) bad.push(`B ${part} book link ${h}`);
      await q.close();
    }
    report(bad.length === 0, 'Themistius parts keep their place both ways (3 parts)', bad.join('; '));
    await ctx.close();
  }

  // 8. Desktop: chart labels not clipped; came-from column open; no sideways scroll.
  for (const w of [1440, 1024]) {
    const ctx = await br.newContext({ viewport: { width: w, height: 900 } });
    const p = await open(ctx, B + '#by=philoponus&note=phil-1');
    const labels = await p.evaluate(() => [...document.querySelectorAll('[data-test=bar-label]')].filter(e => e.getBoundingClientRect().width > 0).map(e => ({ t: e.textContent.trim(), clip: e.scrollWidth > e.clientWidth + 1 || /…\s*…/.test(e.textContent) })));
    const clipped = labels.filter(l => l.clip).map(l => l.t);
    report(labels.length > 0 && clipped.length === 0, `[${w}] B: ${labels.length} chart bar labels, none clipped`, labels.length ? clipped.slice(0, 6).join(' | ') : 'no bar-label hooks found');
    const open1 = await p.locator('[data-test=column][data-by=philoponus]').first().getAttribute('data-open').catch(() => null);
    report(open1 === 'true', `[${w}] B: arriving from Philoponus, his column is open`, `data-open=${open1}`);
    const sw = await p.evaluate(() => document.documentElement.scrollWidth);
    report(sw <= w, `[${w}] B: no sideways scroll`, `${sw}px`);
    await p.close(); await ctx.close();
  }

  await br.close();
  console.log(fails ? `\n${fails} FAILED` : '\nALL PASSED');
  process.exit(fails ? 1 : 0);
})();
