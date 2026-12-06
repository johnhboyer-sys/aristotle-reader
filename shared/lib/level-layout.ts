import type { LevelAnchor } from './data';
import { buildAnchors, curveAt, fadeAt, fadeKeyframes, levelCurve, levelKeyframes, resolveWords, MATCHED, type Curve, type Point } from './level-columns';

export interface LeveledRow {
  row: HTMLElement;
  lead: HTMLElement;
  follower: HTMLElement;
  height: number;
  followerHeight: number;
  anchors: Point[];
  curve: Curve;
}

let nextAnimationId = 0;

export function stopLevelAnimation(rows: readonly LeveledRow[]) {
  for (const { lead, follower } of rows) {
    for (const column of [lead, follower]) {
      const style = column.querySelector<HTMLElement>(':scope > .lc-content')?.style;
      style?.removeProperty('transform');
      style?.removeProperty('animation');
      style?.removeProperty('animation-timeline');
      style?.removeProperty('animation-range');
    }
    // The fades follow --lc-fade-* from the script until the sheet's animations are attached again.
    delete follower.dataset.lc;
  }
}

export function clearLevel(rows: readonly LeveledRow[]) {
  stopLevelAnimation(rows);
  for (const { row, follower } of rows) {
    row.classList.remove('lc-row');
    follower.classList.remove('lc-follower');
    follower.style.removeProperty('--lc-height');
    follower.style.removeProperty('--lc-y');
    follower.style.removeProperty('--lc-fade-top');
    follower.style.removeProperty('--lc-fade-bottom');
  }
}

function proseNodes(column: HTMLElement): Text[] {
  const nodes: Text[] = [];
  for (const prose of column.querySelectorAll('.overlay-prose')) {
    const walker = document.createTreeWalker(prose, NodeFilter.SHOW_TEXT, {
      acceptNode: node => node.parentElement?.closest('.fn-marker, .bk-num, .eng-table')
        ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT,
    });
    while (walker.nextNode()) nodes.push(walker.currentNode as Text);
  }
  return nodes;
}

// In each row the taller column leads, so the page keeps its height; the shorter one slides.
// `inset`: the controls over the top of the screen, where they stay put.
export function setupLevel(body: HTMLElement, anchors: readonly LevelAnchor[], viewport: number, inset = 0): LeveledRow[] {
  const chapters = new Map<string, LevelAnchor[]>();
  for (const anchor of anchors) {
    const chapter = anchor[3];
    if (!chapters.has(chapter)) chapters.set(chapter, []);
    chapters.get(chapter)!.push(anchor);
  }
  const rowsByChapter = new Map<string, { row: HTMLElement; greek: HTMLElement; english: HTMLElement }[]>();
  for (const row of body.querySelectorAll<HTMLElement>('.seg-row[data-chapter]')) {
    const chapter = row.dataset.chapter!;
    if (!chapters.has(chapter)) continue;
    const greek = row.querySelector<HTMLElement>(':scope > .greek-col');
    const english = row.querySelector<HTMLElement>(':scope > .english-col');
    if (!greek || !english) continue;
    if (!rowsByChapter.has(chapter)) rowsByChapter.set(chapter, []);
    rowsByChapter.get(chapter)!.push({ row, greek, english });
  }

  // Index both halves in DOM order. A continuation can live in another row.
  const lines = new Map<string, HTMLElement[]>();
  for (const line of body.querySelectorAll<HTMLElement>('.greek-col [id^="L"]')) {
    const id = line.id.replace(/-c$/, '');
    if (!lines.has(id)) lines.set(id, []);
    lines.get(id)!.push(...line.querySelectorAll<HTMLElement>('.tok'));
  }

  const pairsByRow = new Map<HTMLElement, { token: HTMLElement; range: Range }[]>();
  const candidates = [];
  for (const [chapter, rows] of rowsByChapter) {
    const refs = chapters.get(chapter)!;
    const words = resolveWords(rows.flatMap(({ english }) => proseNodes(english)),
      refs.map(([, , , , word, text]) => ({ word, text })));
    if (words.filter(word => word && word.distance <= 3).length < MATCHED * refs.length) continue;
    refs.forEach(([column, line, index], i) => {
      const token = lines.get(`L${column}-${line}`)?.[index];
      const word = words[i];
      const row = token?.closest<HTMLElement>('.seg-row');
      if (!token || !word || !row || row !== word.node.parentElement?.closest('.seg-row')) return;
      const range = document.createRange();
      range.setStart(word.node, word.start);
      range.setEnd(word.node, word.end);
      if (!pairsByRow.has(row)) pairsByRow.set(row, []);
      pairsByRow.get(row)!.push({ token, range });
    });

    for (const { row, greek, english } of rows) {
      const g = greek.getBoundingClientRect();
      const e = english.getBoundingClientRect();
      // Stacked/hidden columns and DOMs without layout have no geometry to sync.
      if (!g.width || !e.width || !g.height || !e.height || (g.right > e.left && e.right > g.left)) continue;
      candidates.push({ row, greek, english });
    }
  }
  // Set align-self before measuring natural heights so the grid does not
  // stretch the shorter column to the taller one's height.
  for (const { row } of candidates) row.classList.add('lc-row');
  const measured = candidates.map(({ row, greek, english }) => {
    const greekLeads = greek.getBoundingClientRect().height >= english.getBoundingClientRect().height;
    const [lead, follower] = greekLeads ? [greek, english] : [english, greek];
    const height = lead.getBoundingClientRect().height;
    const l = lead.firstElementChild!.getBoundingClientRect();
    const f = follower.firstElementChild!.getBoundingClientRect();
    const points: Point[] = [];
    if (height && f.height) {
      for (const { token, range } of pairsByRow.get(row) ?? []) {
        const g = token.getBoundingClientRect();
        const e = range.getBoundingClientRect();
        if (!g.height || !e.height) continue;
        const [a, b] = greekLeads ? [g, e] : [e, g];
        points.push([a.top + a.height / 2 - l.top, b.top + b.height / 2 - f.top]);
      }
    }
    return { row, lead, follower, height, followerHeight: f.height, points };
  });
  const kept = [];
  for (const { row, lead, follower, height, followerHeight, points } of measured) {
    // A row with no verified pair has nothing to level by: leave it in the normal flow.
    if (!height || !followerHeight || !points.length) {
      row.classList.remove('lc-row');
      continue;
    }
    follower.classList.add('lc-follower');
    follower.style.setProperty('--lc-height', `${height}px`);
    kept.push({ row, lead, follower, height, followerHeight, anchors: buildAnchors(points, height, followerHeight) });
  }
  // Clipping the followers changes the page's length: measure the tops and the scroll range afterwards.
  const scroll = window.scrollY;
  const view = { viewport, maxScroll: Math.max(0, document.documentElement.scrollHeight - viewport), inset };
  // A page that does not scroll cannot slide anything into view: leave it as it was.
  if (view.maxScroll < 1) {
    clearLevel(kept as LeveledRow[]);
    return [];
  }
  return kept.map(row => ({
    ...row,
    curve: levelCurve({ top: row.lead.getBoundingClientRect().top + scroll, height: row.height,
      followerHeight: row.followerHeight, anchors: row.anchors }, view),
  }));
}

export function animateLevel(rows: readonly LeveledRow[], sheet: HTMLStyleElement | null) {
  if (!sheet) {
    sheet = document.createElement('style');
    sheet.id = `reader-level-${++nextAnimationId}`;
    document.head.append(sheet);
  }
  const prefix = sheet.id;
  const curves = rows.map(({ curve }) => levelKeyframes(curve));

  const timeline = (lo: number, hi: number) => `animation-timeline:scroll(root block);animation-range:${lo}px ${hi}px`;
  sheet.textContent = curves.map(({ frames, lo, hi }, i) => {
    const keyframes = frames.map(({ offset, translate }) =>
      `${offset}%{transform:translateY(${translate}px)}`).join('');
    // The fades are pseudo-elements, which inline styles cannot reach: their rules go in the sheet.
    const fades = fadeKeyframes(rows[i].curve, rows[i].height, rows[i].followerHeight);
    const edge = (name: 'top' | 'bottom', pseudo: string) =>
      `@keyframes ${prefix}-${i}-${name}{${fades[name].map(({ offset, opacity }) => `${offset}%{opacity:${opacity}}`).join('')}}` +
      `[data-lc="${prefix}-${i}"]${pseudo}{animation:${prefix}-${i}-${name} linear both;${timeline(lo, hi)}}`;
    return `@keyframes ${prefix}-${i}{${keyframes}}${edge('top', '::before')}${edge('bottom', '::after')}`;
  }).join('\n');

  rows.forEach(({ follower }, i) => {
    follower.dataset.lc = `${prefix}-${i}`;
    const content = follower.querySelector<HTMLElement>(':scope > .lc-content')!;
    const { lo, hi } = curves[i];
    content.style.setProperty('animation', `${prefix}-${i} linear both`);
    // The shorthand resets the timeline, so assign it afterwards.
    content.style.setProperty('animation-timeline', 'scroll(root block)');
    content.style.setProperty('animation-range', `${lo}px ${hi}px`);
  });
  // The script's values stay underneath: a new animation is not applied until the browser starts it, and the frame
  // before that would otherwise show the column unslid (Chromium, measured on a lead switch).
  updateLevel(rows);
  return sheet;
}

// The scroll position that puts the top of `el`, a part of a follower, at `y` on screen; null if it is in none. A
// follower moves at its own rate as the page scrolls: on screen its top is its unslid place, less the scroll, plus
// the slide, which is straight between the curve's knots. So look on each straight piece for the place, and take
// the one nearest the scroll now; failing any, the end that comes nearest.
export function scrollToPlace(rows: readonly LeveledRow[], el: Element, y: number): number | null {
  const row = rows.find(({ follower }) => follower.contains(el));
  if (!row) return null;
  const scroll = window.scrollY;
  // The slide applied now: none while setup has yet to place the follower, else the curve's at this scroll.
  const content = row.follower.querySelector(':scope > .lc-content');
  const transform = content ? getComputedStyle(content).transform : 'none';
  const applied = transform && transform !== 'none' ? new DOMMatrixReadOnly(transform).m42 : 0;
  const unslid = el.getBoundingClientRect().top + scroll - applied;
  const miss = (s: number) => unslid - s + curveAt(row.curve, s) - y;
  const max = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
  const knots = [0, ...row.curve.s.filter(s => s > 0 && s < max), max];
  let best = NaN;
  for (let k = 0; k + 1 < knots.length; k++) {
    const [a, b] = [knots[k], knots[k + 1]];
    const [ma, mb] = [miss(a), miss(b)];
    if (ma * mb > 0) continue;
    const s = ma === mb ? a : a + (b - a) * ma / (ma - mb);
    if (Number.isNaN(best) || Math.abs(s - scroll) < Math.abs(best - scroll)) best = s;
  }
  if (Number.isNaN(best)) best = Math.abs(miss(0)) < Math.abs(miss(max)) ? 0 : max;
  return Math.round(best);
}

export function updateLevel(rows: readonly LeveledRow[]) {
  const scroll = window.scrollY;
  for (const { follower, curve, height, followerHeight } of rows) {
    const translate = curveAt(curve, scroll);
    const fade = fadeAt(translate, height, followerHeight);
    follower.style.setProperty('--lc-y', `${translate}px`);
    follower.style.setProperty('--lc-fade-top', `${fade.top}`);
    follower.style.setProperty('--lc-fade-bottom', `${fade.bottom}`);
  }
}
