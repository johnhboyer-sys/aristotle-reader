import type { LevelAnchor } from './data';
import { buildAnchors, curveAt, fadeAt, fadeDepth, fadeKeyframes, followerBottomRoom, pageEndRoom, levelBoxHeight, levelCurve, levelKeyframes, readingPoint, resolveWords, wordLocks, MATCHED, MAX_TOP_ALLOWANCE, type Curve, type LevelOptions, type Point } from './level-columns';

export interface LeveledRow {
  row: HTMLElement;
  lead: HTMLElement;
  follower: HTMLElement;
  height: number;
  followerHeight: number;
  bottomRoom?: number;
  topAllowance?: number;
  lineHeight?: number;
  anchors: Point[];
  curve: Curve;
}

let nextAnimationId = 0;

function levelOptions(): LevelOptions {
  if (import.meta.env.DEV && typeof window !== 'undefined') {
    const query = new URLSearchParams(window.location.search);
    const glide = query.get('lcglide');
    return { read: query.get('lcline') === 'middle' ? 1 / 2 : undefined, swing: query.get('lcswing') === '1' || undefined,
      glide: glide !== null && Number(glide) >= 0 ? Number(glide) : undefined };
  }
  return {};
}

export function stopLevelAnimation(rows: readonly Pick<LeveledRow, 'lead' | 'follower'>[]) {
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

export function clearLevel(rows: readonly Pick<LeveledRow, 'row' | 'lead' | 'follower'>[]) {
  stopLevelAnimation(rows);
  for (const { row, follower } of rows) {
    row.classList.remove('lc-row');
    follower.classList.remove('lc-follower');
    follower.style.removeProperty('--lc-height');
    follower.style.removeProperty('--lc-y');
    follower.style.removeProperty('--lc-fade-top');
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

const markerObservers = new WeakMap<HTMLElement, { observer: ResizeObserver; remeasure: () => void; count: number }>();

const STEP_GAP = 6;  // px between two numbers that share a margin
const ROOM_GAP = 4;  // px kept clear of the next column or the window's edge

function printedWidth(el: HTMLElement) {
  const range = document.createRange();
  range.selectNodeContents(el);
  return range.getBoundingClientRect?.().width ?? 0;
}

// The width numbers can take beside this text's line, measured from where they stand: to the column on that side,
// else to the window's edge.
function marginRoom(prose: HTMLElement, slot: DOMRect, left: boolean) {
  const text = prose.getBoundingClientRect();
  const own = prose.closest('.english-col, .overlay-col');
  let edge = left ? 0 : document.documentElement.clientWidth;
  for (const column of own?.parentElement?.children ?? []) {
    if (column === own) continue;
    const { left: l, right: r, top, bottom } = column.getBoundingClientRect();
    if (r <= l || bottom <= slot.top || top >= slot.bottom) continue;
    if (left && r <= text.left) edge = Math.max(edge, r);
    if (!left && l >= text.right) edge = Math.min(edge, l);
  }
  return Math.abs(edge - (left ? slot.right : slot.left)) - ROOM_GAP;
}

// Two numbers can fall on one line of the prose. They stand side by side in the order of the text where the margin
// has room; where it has not, the lesser is hidden. A column start outranks a chapter's opening reference, and that an
// ordinary tick; of two alike, the first column start, or else the later line, stays.
function markOverprintedTicks(prose: HTMLElement) {
  const ticks = Array.from(prose.querySelectorAll<HTMLElement>('.bk-num'));
  for (const el of ticks) {
    if (el.style.getPropertyValue('--bk-step')) el.style.removeProperty('--bk-step');
  }
  const markers = ticks.map(el => ({ el, rect: el.getBoundingClientRect() }))
    .filter(({ rect }) => rect.width && rect.height)
    .sort((a, b) => a.rect.top - b.rect.top);
  const lines: (typeof markers)[] = [];
  for (const marker of markers) {
    const line = lines.at(-1);
    if (line && marker.rect.top - line[0].rect.top <= 0.5) line.push(marker);
    else lines.push([marker]);
  }
  const steps: [HTMLElement, number][] = [];
  const hidden = new Set<HTMLElement>();
  for (const line of lines) {
    if (line.length < 2) continue;
    const number = (el: HTMLElement) => Number(el.dataset.bekkerLine);
    const rank = (el: HTMLElement) => number(el) === 1 ? 2 : 'bekkerOpen' in el.dataset ? 1 : 0;
    const ranked = line.map(({ el }) => el).sort((a, b) =>
      rank(b) - rank(a) || (rank(a) === 2 ? 0 : number(b) - number(a)));
    const slot = line[0].rect;
    const left = slot.left < prose.getBoundingClientRect().left;
    const room = marginRoom(prose, slot, left);
    const widths = new Map(ranked.map(el => [el, printedWidth(el)]));
    const shown = new Set([ranked[0]]);
    let used = widths.get(ranked[0])!;
    for (const el of ranked.slice(1)) {
      const width = widths.get(el)!;
      if (used && width && used + STEP_GAP + width <= room) { shown.add(el); used += STEP_GAP + width; }
      else hidden.add(el);
    }
    // The number nearest the text keeps its place and the others step away from it. The page's order, not the sort's:
    // two tops can differ by a fraction of a pixel.
    const across = ticks.filter(el => shown.has(el));
    if (left) across.reverse();
    let step = 0;
    for (const el of across) {
      if (step) steps.push([el, left ? -step : step]);
      step += widths.get(el)! + STEP_GAP;
    }
  }
  for (const { el } of markers) {
    if (hidden.has(el)) el.dataset.overprinted = '';
    else delete el.dataset.overprinted;
  }
  for (const [el, step] of steps) el.style.setProperty('--bk-step', `${step}px`);
}

// The prose can wrap differently after a resize or a font change, even with levelling off.
export function watchBekkerTick(el: HTMLElement, enabled = true) {
  const prose = el.closest<HTMLElement>('.overlay-prose');
  if (!enabled || !prose || typeof ResizeObserver === 'undefined') return;
  let group = markerObservers.get(prose);
  if (!group) {
    const remeasure = () => markOverprintedTicks(prose);
    group = { observer: new ResizeObserver(remeasure), remeasure, count: 0 };
    // The numbers' own font can arrive without changing the prose's size.
    document.fonts?.addEventListener?.('loadingdone', remeasure);
    markerObservers.set(prose, group);
  }
  group.count++;
  const { observer, remeasure } = group;
  // Reobserve when the set of markers changes so a same-height replacement also gets measured.
  observer.unobserve(prose);
  observer.observe(prose);
  return { destroy() {
    if (--group.count === 0) {
      observer.disconnect();
      document.fonts?.removeEventListener?.('loadingdone', remeasure);
      markerObservers.delete(prose);
    } else {
      observer.unobserve(prose);
      observer.observe(prose);
    }
  } };
}

function visibleMarkers(column: HTMLElement, selector: string) {
  return Array.from(column.querySelectorAll<HTMLElement>(selector)).flatMap(el => {
    if (!el.dataset.bekkerColumn || !el.dataset.bekkerLine || !el.textContent?.trim()) return [];
    const rect = el.getBoundingClientRect();
    if (!rect.width || !rect.height) return [];
    const style = getComputedStyle(el);
    if (style.display === 'none' || style.visibility === 'hidden') return [];
    return [{ key: el.dataset.bekkerColumn + ':' + el.dataset.bekkerLine, top: rect.top }];
  });
}

function bekkerPairs(lead: HTMLElement, follower: HTMLElement, top: number): Point[] {
  for (const prose of lead.querySelectorAll<HTMLElement>('.overlay-prose')) markOverprintedTicks(prose);
  const greek = new Map(visibleMarkers(follower, '.line-num').map(({ key, top }) => [key, top]));
  const pairs: Point[] = [];
  for (const marker of visibleMarkers(lead, '.bk-num')) {
    const match = greek.get(marker.key);
    if (match !== undefined) pairs.push([marker.top - top, match - top]);
  }
  return pairs;
}

export function firstLineHalfLeading(follower: HTMLElement) {
  const line = follower.querySelector('.greek-line, .line-text');
  if (!line) return 0;
  const style = getComputedStyle(line);
  const leading = (parseFloat(style.lineHeight) - parseFloat(style.fontSize)) / 2;
  return Number.isFinite(leading) ? Math.max(0, Math.min(MAX_TOP_ALLOWANCE, leading)) : 0;
}

// One unwrapped Greek line with its padding: a Bekker line's height. Unknown (0) means no tolerance.
export function greekLineHeight(follower: HTMLElement) {
  const line = follower.querySelector('.greek-line, .line-text');
  if (!line) return 0;
  const style = getComputedStyle(line);
  const height = parseFloat(style.lineHeight) + (parseFloat(style.paddingTop) || 0) + (parseFloat(style.paddingBottom) || 0);
  return Number.isFinite(height) ? height : 0;
}

// The English leads in both height orders. Measure the two natural heights after removing grid stretch.
export function setupLevel(body: HTMLElement, anchors: readonly LevelAnchor[], viewport: number, inset = 0): LeveledRow[] {
  const chapters = new Map<string, LevelAnchor[]>();
  for (const anchor of anchors) {
    const chapter = anchor[3];
    if (!chapters.has(chapter)) chapters.set(chapter, []);
    chapters.get(chapter)!.push(anchor);
  }
  const rowsByChapter = new Map<string, { row: HTMLElement; lead: HTMLElement; follower: HTMLElement }[]>();
  for (const row of body.querySelectorAll<HTMLElement>('.seg-row[data-chapter]')) {
    const lead = row.querySelector<HTMLElement>(':scope > .english-col');
    const follower = row.querySelector<HTMLElement>(':scope > .greek-col');
    if (!lead || !follower) continue;
    const l = lead.getBoundingClientRect(), f = follower.getBoundingClientRect();
    if (!l.width || !f.width || !l.height || !f.height || (f.right > l.left && l.right > f.left)) continue;
    const chapter = row.dataset.chapter!;
    if (!rowsByChapter.has(chapter)) rowsByChapter.set(chapter, []);
    rowsByChapter.get(chapter)!.push({ row, lead, follower });
  }

  for (const rows of rowsByChapter.values()) for (const { row } of rows) row.classList.add('lc-row');
  const naturalScroll = window.scrollY;
  const kept: (Omit<LeveledRow, 'curve'> & { top: number; pairs?: Point[] })[] = [];
  const unpaired: HTMLElement[] = [];
  for (const [chapter, rows] of rowsByChapter) {
    const measured = rows.map(entry => {
      const { lead, follower } = entry;
      const height = lead.getBoundingClientRect().height;
      // Use the clip's origin for both ticks. A margin or a spacer can put the
      // first children at different heights even though the columns share a row.
      const top = follower.getBoundingClientRect().top;
      const content = follower.firstElementChild!.getBoundingClientRect();
      const followerHeight = content.bottom - top;
      const raw = bekkerPairs(lead, follower, top);
      const pairs = raw.filter(([x, y]) => x >= 0 && x < height && y >= 0 && y < followerHeight);
      const anchors = buildAnchors(pairs, height, followerHeight);
      return { ...entry, height, followerHeight, top, anchors, pairs: pairs.length ? pairs : undefined };
    });

    const refs = chapters.get(chapter);
    if (refs?.length && measured.some(row => !row.pairs)) {
      const words = resolveWords(rows.flatMap(({ lead }) => proseNodes(lead)),
        refs.map(([, , , , word, text]) => ({ word, text })));
      if (words.filter(word => word && word.distance <= 3).length >= MATCHED * refs.length) {
        const fallback = new Map(measured.filter(row => !row.pairs).map(row => [row.row, { row, points: [] as Point[] }]));
        const lines = new Map<string, HTMLElement[]>();
        // Keep continuation tokens in source order even when laid out in another row.
        for (const { follower } of rows) for (const line of follower.querySelectorAll('[id^="L"]')) {
          // The pairs name a line by its number, so both lines of a number that stands twice go under it.
          const id = line.id.replace(/(~\d+)?(-c)?$/, '');
          if (!lines.has(id)) lines.set(id, []);
          lines.get(id)!.push(...line.querySelectorAll<HTMLElement>('.tok'));
        }
        refs.forEach(([column, line, index], i) => {
          const token = lines.get(`L${column}-${line}`)?.[index];
          const word = words[i];
          const row = token?.closest<HTMLElement>('.seg-row');
          if (!token || !word || !row || row !== word.node.parentElement?.closest('.seg-row')) return;
          const entry = fallback.get(row);
          if (!entry) return;
          const range = document.createRange();
          range.setStart(word.node, word.start);
          range.setEnd(word.node, word.end);
          const g = token.getBoundingClientRect(), e = range.getBoundingClientRect();
          if (g.height && e.height) entry.points.push([
            e.top + e.height / 2 - entry.row.top, g.top + g.height / 2 - entry.row.top,
          ]);
        });
        for (const { row, points } of fallback.values()) {
          row.anchors = buildAnchors(points, row.height, row.followerHeight);
        }
      }
    }
    for (const { row, lead, follower, top, height, followerHeight, anchors, pairs } of measured) {
      if (pairs || anchors.length > 2) kept.push({
        row, lead, follower, top: top + naturalScroll, height, followerHeight, anchors, pairs,
        topAllowance: firstLineHalfLeading(follower), lineHeight: greekLineHeight(follower),
      });
      else unpaired.push(row);
    }
  }
  for (const row of unpaired) row.classList.remove('lc-row');
  const options = levelOptions();
  const paddingView = { ...options, viewport, maxScroll: Infinity, inset };
  const laidOut = kept.map(row => {
    // Rows above the initial viewport may have moved as earlier rows took bottom room.
    const top = row.top < viewport ? row.follower.getBoundingClientRect().top + window.scrollY : row.top;
    const locks = row.pairs ? row.anchors : wordLocks(row.anchors);
    const bottomRoom = followerBottomRoom({ ...row, top, anchors: locks }, paddingView);
    row = { ...row, bottomRoom };
    row.follower.style.setProperty('--lc-height', `${levelBoxHeight(row)}px`);
    row.follower.classList.add('lc-follower');
    return { row, locks };
  });

  const maxScroll = () => Math.max(0, document.documentElement.scrollHeight - viewport);
  const view = { ...options, viewport, maxScroll: maxScroll(), inset };
  // The end lock may need more scroll to fit alongside a nearby middle
  // lock. Add that room below the text, then measure the real scroll limit.
  const last = laidOut.at(-1)?.row;
  if (last) {
    const room = pageEndRoom({ ...last, top: last.follower.getBoundingClientRect().top + window.scrollY }, view);
    if (room) {
      last.bottomRoom = (last.bottomRoom ?? 0) + room;
      last.follower.style.setProperty('--lc-height', `${levelBoxHeight(last)}px`);
      view.maxScroll = maxScroll();
    }
  }
  if (view.maxScroll < 1) {
    clearLevel(laidOut.map(({ row }) => row));
    return [];
  }
  const scroll = window.scrollY;
  return laidOut.map(({ row, locks }) => {
    const curve = levelCurve({ ...row, top: row.follower.getBoundingClientRect().top + scroll, anchors: locks }, view);
    return { ...row, curve };
  });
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
    const fades = fadeKeyframes(rows[i].curve, levelBoxHeight(rows[i]), rows[i].topAllowance);
    const fadeFrames = fades.map(({ offset, opacity }) => `${offset}%{opacity:${opacity}}`).join('');
    return `@keyframes ${prefix}-${i}{${keyframes}}@keyframes ${prefix}-${i}-top{${fadeFrames}}` +
      `[data-lc="${prefix}-${i}"]::before{animation:${prefix}-${i}-top linear both;${timeline(lo, hi)}}`;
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

function appliedOffset(follower: HTMLElement): number {
  const content = follower.querySelector(':scope > .lc-content');
  const transform = content && getComputedStyle(content).transform;
  return transform && transform !== 'none' ? new DOMMatrixReadOnly(transform).m42 : 0;
}

function clearTop(translate: number, clipTop: number, row: LeveledRow) {
  const height = levelBoxHeight(row);
  return clipTop + (fadeAt(translate, height, row.topAllowance) > 0 ? fadeDepth(height) : 0);
}

export function levelViewportHeight(): number {
  return document.documentElement.clientHeight || window.innerHeight;
}

interface ReadingArea {
  viewport: number;
  inset: number;
}

export function centreTarget(height: number, { viewport, inset }: ReadingArea): number {
  const { read } = levelOptions();
  // At the middle line, centre in the reading area below the header.
  if (read === 1 / 2) return (viewport + inset - height) / 2;
  // Never under the controls, where a short window puts the meeting line.
  return Math.max(inset, readingPoint(0, { viewport, read }) - height / 2);
}

export function focusIsVisible(row: LeveledRow, rect: DOMRect, { viewport, inset }: ReadingArea): boolean {
  const { follower } = row;
  const clip = follower.getBoundingClientRect();
  const top = clearTop(appliedOffset(follower), clip.top, row);
  return rect.top >= Math.max(inset, top) && rect.bottom <= Math.min(viewport, clip.bottom);
}

// Maximize the visible target height. Between the intersections of the target,
// clip and reading-area edges, that height is linear in scroll.
export function scrollToPlace(rows: readonly LeveledRow[], el: Element, area: ReadingArea): number | null {
  const row = rows.find(({ follower }) => follower.contains(el));
  if (!row) return null;
  const { follower, curve } = row;
  const scroll = window.scrollY;
  const { viewport, inset } = area;
  const rect = el.getBoundingClientRect();
  const y = centreTarget(rect.height, area);
  const unslid = rect.top + scroll - appliedOffset(follower);
  const clip = follower.getBoundingClientRect().top + scroll;
  const bottom = clip + levelBoxHeight(row);
  const max = Math.max(0, document.documentElement.scrollHeight - viewport);
  const knots = [0, ...curve.s.filter(s => s > 0 && s < max), max];
  let best = Math.min(max, scroll), visible = -1, error = Infinity;
  const consider = (position: number) => {
    const translate = curveAt(curve, position);
    const target = unslid - position + translate;
    const top = clearTop(translate, clip - position, row);
    const shown = Math.max(0, Math.min(target + rect.height, viewport, bottom - position) - Math.max(target, inset, top));
    const miss = Math.abs(target - y);
    if (shown > visible + 1e-8 || (Math.abs(shown - visible) <= 1e-8 &&
      (miss < error || (miss === error && Math.abs(position - scroll) < Math.abs(best - scroll))))) {
      best = position;
      visible = shown;
      error = miss;
    }
  };
  consider(best);
  for (let k = 1; k < knots.length; k++) {
    const a = knots[k - 1], b = knots[k];
    const ta = curveAt(curve, a), tb = curveAt(curve, b);
    const cuts = [a, b];
    const f = (-(row.topAllowance ?? 0) - ta) / (tb - ta);
    if (f > 0 && f < 1) cuts.splice(1, 0, a + f * (b - a));
    for (let j = 1; j < cuts.length; j++) {
      const left = cuts[j - 1], right = cuts[j];
      consider(left);
      consider(right);
      const mid = (left + right) / 2;
      const clipTop = clearTop(curveAt(curve, mid), clip, row);
      const targetLeft = unslid - left + curveAt(curve, left);
      const targetRight = unslid - right + curveAt(curve, right);
      const edges: [number, number][] = [
        [targetLeft, targetRight], [targetLeft + rect.height, targetRight + rect.height],
        [clipTop - left, clipTop - right],
        [bottom - left, bottom - right],
        [inset, inset], [viewport, viewport],
      ];
      const cross = (start: number, end: number) => {
        const f = start / (start - end);
        if (f > 0 && f < 1) consider(left + f * (right - left));
      };
      cross(targetLeft - y, targetRight - y);
      for (let i = 0; i < edges.length; i++) {
        for (let j = i + 1; j < edges.length; j++) {
          cross(edges[i][0] - edges[j][0], edges[i][1] - edges[j][1]);
        }
      }
    }
  }
  return best;
}

export function updateLevel(rows: readonly LeveledRow[]) {
  const scroll = window.scrollY;
  for (const row of rows) {
    const { follower, curve } = row;
    const translate = curveAt(curve, scroll);
    const fade = fadeAt(translate, levelBoxHeight(row), row.topAllowance);
    follower.style.setProperty('--lc-y', `${translate}px`);
    follower.style.setProperty('--lc-fade-top', `${fade}`);
  }
}
