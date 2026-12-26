// Runs in the page. Taps random words whose partner is far away and measures what the slide does.
// args: { lang: 'greek'|'english', want, seed, sweep }  See slide-check.mjs.
async (a) => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const frame = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 0))));
  let seed = a.seed; const rnd = () => ((seed = (seed * 48271) % 2147483647) / 2147483647);
  const box = (el) => el.getClientRects()[0] ?? el.getBoundingClientRect();
  const mid = (el) => { const r = box(el); return r.top + r.height / 2; };
  const COL = '.greek-col, .english-col, .overlay-col';
  const top = () => { const h = document.querySelector('.b-rh'); return h ? Math.max(0, h.getBoundingClientRect().bottom) : 0; };
  const blank = document.querySelector('.b-bookh');
  const marks = (kind) => [...document.querySelectorAll(kind === 'tok' ? '.reader-body .tok[data-wl]' : '.reader-body .wl-w[data-wl]')];
  const partnerOf = (src) => {
    const all = marks(src.matches('.tok') ? 'wl' : 'tok');
    const lit = src.matches('.tok') ? all.filter((e) => e.dataset.wl === 'lit') : all;
    const list = lit.length ? lit : all;
    return list.sort((x, y) => Math.abs(box(x).top - box(src).top) - Math.abs(box(y).top - box(src).top))[0] ?? null;
  };
  // Words over a chapter's heading or the next chapter: a slid column's visible text outside its chapter's rows.
  const spill = () => {
    let worst = 0;
    for (const el of document.querySelectorAll('.reader-body [style*="translate"]')) {
      const col = el.closest(COL), rows = [...document.querySelectorAll(`.seg-row[data-chapter="${col.closest('.seg-row').dataset.chapter}"]`)];
      const t = rows[0].getBoundingClientRect().top, b = rows.at(-1).getBoundingClientRect().bottom;
      for (const line of el.querySelectorAll('.greek-line, .bk-seg')) for (const r of line.getClientRects()) {
        if (r.bottom < top() || r.top > innerHeight || !r.width) continue;
        const over = Math.max(t > top() ? t - r.top - 3 : 0, r.bottom - b - 3);
        if (over > 3 && over > worst) (out.over ??= []).push([line.id || line.className, Math.round(r.top), Math.round(r.bottom), Math.round(t), Math.round(b), el.style.translate, Math.round(scrollY), out.sweeps]);
        worst = Math.max(worst, over);
      }
    }
    return Math.max(0, worst);
  };
  const words = [...document.querySelectorAll(a.lang === 'greek' ? '.reader-body .greek-col .tok' : '.reader-body .wl-w')];
  const out = { tried: 0, near: 0, none: 0, far: 0, level: [], moved: [], offset: [], arrow: 0, stuck: 0, back: [], left: 0, spill: 0, drift: [], sweepBack: 0, sweeps: 0, slidBlind: 0, bad: [] };
  const LINE = parseFloat(getComputedStyle(document.querySelector('.wl-w')).lineHeight);
  while (out.far < a.want && out.tried < a.want * 60) {
    const w = words[Math.floor(rnd() * words.length)];
    const y = top() + 30 + rnd() * (innerHeight - top() - 80);
    scrollTo({ top: scrollY + box(w).top - y, behavior: 'instant' }); await frame();
    scrollTo({ top: scrollY + box(w).top - y, behavior: 'instant' }); await frame();
    const s = box(w);
    if (s.top < top() || s.bottom > innerHeight - 4) continue;
    const hit = document.elementFromPoint(s.left + s.width / 2, s.top + s.height / 2);
    if (!hit || (hit !== w && !w.contains(hit))) continue;
    out.tried++;
    // Where the partner is before the tap: pointing lights without holding, so nothing moves.
    w.dispatchEvent(new PointerEvent('pointerover', { bubbles: true, pointerType: 'mouse' }));
    if (!w.hasAttribute('data-wl')) { await wait(5); }
    const p = partnerOf(w);
    if (!p) { out.none++; blank.click(); continue; }
    const g0 = mid(p) - mid(w), r = box(p);
    (out.gaps ??= []).push(Math.abs(g0) / LINE);
    const away = r.bottom <= top() + 4 || r.top >= innerHeight - 4;
    if (!away && Math.abs(g0) <= 3.5 * LINE) { out.near++; blank.click(); await wait(0); continue; }
    out.far++;
    const w0 = box(w), p0 = box(p).top, scroll0 = scrollY;
    w.click();
    let jig = 0; for (let k = 0; k < 4; k++) { await wait(70); jig = Math.max(jig, Math.abs(box(w).top - w0.top), Math.abs(box(w).left - w0.left)); }
    await wait(130); for (let k = 0; k < 20 && document.getAnimations().some((n) => n.effect?.composite === 'add' && n.playState === 'running'); k++) await wait(50);
    jig = Math.max(jig, Math.abs(box(w).top - w0.top)); out.moved.push(jig);
    const q = partnerOf(w), gap = mid(q) - mid(w);
    const did = Math.abs(box(p).top - p0) > 0.5;
    if (did) {
      out.level.push(Math.abs(gap)); out.offset.push(Math.abs(g0) / LINE);
      if (Math.abs(gap) > 2) out.bad.push([w.textContent, Math.round(g0), Math.round(gap), Math.round(box(p).top - p0), w.closest('.bk-seg, .greek-line')?.textContent.slice(0, 40), q === p, scroll0]);
      if (document.querySelector('.wl-edge')) out.bad.push([w.textContent, 'arrow beside a level pair']);
      const at = document.elementFromPoint(box(q).left + 2, mid(q)); if (!at || !(at === q || q.contains(at) || at.contains(q))) { out.slidBlind++; (out.hid ??= []).push([q.textContent, at?.outerHTML.slice(0, 120), Math.round(mid(q))]); }
      out.spill = Math.max(out.spill, spill());
    } else { const c = [...document.querySelectorAll(`.seg-row[data-chapter="${p.closest('.seg-row').dataset.chapter}"]`)]; (out.why ??= []).push([Math.round(g0), Math.round(c[0].getBoundingClientRect().top), Math.round(innerHeight - c.at(-1).getBoundingClientRect().bottom)]); if (away && !document.querySelector('.wl-edge')) { out.stuck++; out.bad.push(['no arrow', w.textContent, Math.round(box(w).top), marks(a.lang === 'greek' ? 'wl' : 'tok').map((e) => [e.textContent, e.dataset.wl, Math.round(box(e).top)]).join(' ')]); } out.arrow++; }
    if (did && out.sweeps < a.sweep) {
      out.sweeps++;
      for (const dir of [1, -1]) {
        for (let k = 1; k <= 30; k++) {
          scrollTo({ top: scroll0 + dir * k * innerHeight / 8, behavior: 'instant' }); await frame();
          out.spill = Math.max(out.spill, spill());
          const b = box(w); if (b.top > top() && b.bottom < innerHeight) out.drift.push(Math.abs(mid(q) - mid(w)));
        }
        scrollTo({ top: scroll0, behavior: 'instant' }); await frame();
        if (Math.abs(mid(q) - mid(w)) > 2) out.sweepBack++;
      }
    }
    blank.click(); await wait(did ? 400 : 20);
    out.back.push(Math.abs(box(p).top - p0));
    if (document.querySelector('.reader-body [style*="translate"], [data-wl]')) out.left++;
  }
  return out;
}
