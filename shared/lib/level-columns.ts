export type Point = readonly [lead: number, follower: number];

// As in the reader mock, the input is sorted by lead position. Find the
// longest strictly increasing run in follower positions.
export function lis(points: readonly Point[]): Point[] {
  const tails: number[] = [];
  const previous: number[] = [];
  points.forEach((point, index) => {
    let lo = 0;
    let hi = tails.length;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (points[tails[mid]][1] < point[1]) lo = mid + 1;
      else hi = mid;
    }
    previous[index] = lo ? tails[lo - 1] : -1;
    tails[lo] = index;
  });
  const run: Point[] = [];
  for (let index = tails.at(-1) ?? -1; index >= 0; index = previous[index]) {
    run.push(points[index]);
  }
  return run.reverse();
}

export function buildAnchors(points: readonly Point[], height: number, followerHeight: number): Point[] {
  const interior = points
    .filter(([x, y]) => x > 0 && x < height && y > 0 && y < followerHeight)
    .sort(([ax, ay], [bx, by]) => ax - bx || ay - by);
  const anchors: Point[] = [[0, 0]];
  for (const point of lis(interior)) {
    const [x, y] = anchors[anchors.length - 1];
    if (point[0] > x && point[1] > y) anchors.push(point);
  }
  anchors.push([height, followerHeight]);
  return anchors;
}

// The follower's position in the lead column's coordinates: piecewise linear between anchors.
export function followerAt(y: number, anchors: readonly Point[]): number {
  let lo = 1;
  let hi = anchors.length - 1;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (anchors[mid][0] < y) lo = mid + 1;
    else hi = mid;
  }
  const [x0, y0] = anchors[lo - 1];
  const [x1, y1] = anchors[lo];
  return y0 + (y1 - y0) * (x1 > x0 ? (y - x0) / (x1 - x0) : 0);
}

// The reading line sits this far down the screen.
export const READ = 0.36;

export interface View {
  viewport: number;   // screen height, px
  maxScroll: number;  // the page's largest scroll position, px
  inset?: number;     // px: the controls over the top of the screen, where they stay put
}

// A smooth minimum: min(a, b) with the corner rounded over width k.
function softMin(a: number, b: number, k: number) {
  const h = Math.max(k - Math.abs(a - b), 0) / k;
  return Math.min(a, b) - h * h * k / 4;
}

// The document position read at scroll position S: the reading line, pulled up to the top of the screen at the top
// of the page and down to its bottom at the end, so that every row can be read whole at either end of the page.
export function readingPoint(scroll: number, view: View): number {
  const { viewport, maxScroll } = view;
  // A page that scrolls less than ~1.4 screens leaves no room for the reading line between the two ends (the rounded
  // corners below would start it partway down the page): run straight from the page's top to its end instead.
  if (maxScroll <= 0) return 0;
  const straight = scroll * (maxScroll + viewport) / maxScroll;
  // Blended over 1.2-1.6 screens, not switched at one length, so a page whose height changes by a pixel near the
  // boundary does not move the slide.
  const w = Math.min(1, Math.max(0, (maxScroll / viewport - 1.2) / 0.4));
  if (w === 0) return straight;
  const k = viewport / 2;
  const top = softMin(scroll + viewport * READ, 2 * scroll, k);
  const curved = -softMin(-top, -(2 * scroll - maxScroll + viewport), k);
  const blend = w * w * (3 - 2 * w);
  return blend * curved + (1 - blend) * straight;
}

export interface RowGeometry {
  top: number;             // the lead column's top in document px
  height: number;          // the lead column's height
  followerHeight: number;  // the follower's natural height
  anchors: readonly Point[];
}

export interface Curve {
  lo: number;   // scroll positions where the row enters and leaves the screen
  hi: number;
  s: number[];  // knots: scroll position ...
  t: number[];  // ... and the follower's offset there
}

// Solve a symmetric pentadiagonal system (diagonal d, first and second off-diagonals e and f) by LDLᵀ.
function solvePenta(d: Float64Array, e: Float64Array, f: Float64Array, b: Float64Array) {
  const n = d.length;
  const D = new Float64Array(n);
  const L1 = new Float64Array(n);
  const L2 = new Float64Array(n);
  const x = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    let di = d[i];
    if (i >= 1) di -= L1[i - 1] * L1[i - 1] * D[i - 1];
    if (i >= 2) di -= L2[i - 2] * L2[i - 2] * D[i - 2];
    D[i] = di;
    if (i + 1 < n) L1[i] = (e[i] - (i >= 1 ? L2[i - 1] * L1[i - 1] * D[i - 1] : 0)) / di;
    if (i + 2 < n) L2[i] = f[i] / di;
  }
  for (let i = 0; i < n; i++) x[i] = b[i] - (i >= 1 ? L1[i - 1] * x[i - 1] : 0) - (i >= 2 ? L2[i - 2] * x[i - 2] : 0);
  for (let i = 0; i < n; i++) x[i] /= D[i];
  for (let i = n - 1; i >= 0; i--) x[i] -= (i + 1 < n ? L1[i] * x[i + 1] : 0) + (i + 2 < n ? L2[i] * x[i + 2] : 0);
  return x;
}

export const STEP = 4;          // px of scroll between samples
export const SMOOTH = 700;      // px: the shortest wavelength the slide keeps where it need not bend more gently
// The most the slide may bend over one sample step, px: its rate relative to the page then changes by at most
// BEND / STEP² per px of scroll, about 3% of the page’s speed per frame at 1000 px/s and 60 Hz, as gentle as a
// fling’s own slowing.
export const BEND = 0.03;
export const TOLERANCE = 0.05;  // px: how far the keyframes may stray from the smooth curve
// Screens: how gently the reading line, in each row, turns from the row's top to the reading line and from there to
// the row's bottom (below).
export const ROW_RAMP = 0.25;
// px: the shortest wavelength the slide keeps where the box's edges hold it (below).
export const KEEP = 1000;

// The follower's offset as a function of scroll position. Exactly level at the reading line, the offset is
// y − f(y), y being the lead position at the reading line and f the anchors' map. That target bends sharply at
// every anchor, which makes the follower lurch. The slide is instead the smoothing spline through it that minimises
//   Σ (t − target)² + Σ λₖ (Δ²t)ₖ²
// with λ stiffened, round by round, around every bend sharper than BEND. Outside the row the offset is fixed: 0
// until the reading point reaches the row (the follower's start stays in view) and height − followerHeight once it
// has passed (its end does).
//
// The follower is the shorter column, and two things must never show on screen: a gap, where it ends short of its
// row's part on screen, and text cut off at an edge of its box that is on screen. So, in a row, the reading line runs
// from the row's top, as that leaves the screen, to its bottom, as that comes on, as it does on the page; and the
// curve is then fitted, as smoothly as it can be, within the offsets that show neither (keepInView).
export function levelCurve(row: RowGeometry, view: View, smooth = SMOOTH): Curve {
  const { top, height, followerHeight, anchors } = row;
  const lo = Math.max(0, top - view.viewport);
  const hi = Math.max(lo + 1, top + height);
  const n = Math.max(3, Math.ceil((hi - lo) / STEP) + 1);
  const s = new Float64Array(n);
  const target = new Float64Array(n);
  const end = height - followerHeight;
  // The reading point rises with scroll, so the samples inside the row are one run, i0..i1.
  let i0 = n;
  let i1 = -1;
  for (let i = 0; i < n; i++) {
    s[i] = lo + (hi - lo) * i / (n - 1);
    let y = readingPoint(s[i], view) - top;
    if (end >= 0) {
      // As on the page (readingPoint), at twice the scroll's speed: 0 as the row's top leaves the screen, the row's
      // height as its bottom comes on.
      const u = s[i] - top + (view.inset ?? 0);
      const k = view.viewport * ROW_RAMP;
      y = -softMin(-softMin(y, 2 * u, k), -(2 * (s[i] - top) - height + 2 * view.viewport), k);
    }
    if (y <= 0) target[i] = 0;
    else if (y >= height) target[i] = end;
    else {
      target[i] = y - followerAt(y, anchors);
      i0 = Math.min(i0, i);
      i1 = i;
    }
  }
  const t = Float64Array.from(target);
  const base = (smooth / (2 * Math.PI * STEP)) ** 4;
  const lambda = new Float64Array(n).fill(base);
  for (let round = 0; round < 20 && i1 >= i0; round++) {
    // Solve for the samples inside the row; the fixed ones outside enter the right-hand side.
    const m = i1 - i0 + 1;
    const d = new Float64Array(m);
    const e = new Float64Array(m);
    const f = new Float64Array(m);
    const b = new Float64Array(m);
    for (let i = i0; i <= i1; i++) {
      d[i - i0] = 1;
      b[i - i0] = target[i];
    }
    const stencil = [1, -2, 1];
    for (let k = Math.max(1, i0 - 1); k <= Math.min(n - 2, i1 + 1); k++) {
      for (let a = 0; a < 3; a++) {
        const ia = k - 1 + a;
        if (ia < i0 || ia > i1) continue;
        for (let c = 0; c < 3; c++) {
          const ic = k - 1 + c;
          const v = lambda[k] * stencil[a] * stencil[c];
          if (ic < i0 || ic > i1) b[ia - i0] -= v * t[ic];
          else if (ic === ia) d[ia - i0] += v;
          else if (ic === ia + 1) e[ia - i0] += v;
          else if (ic === ia + 2) f[ia - i0] += v;
        }
      }
    }
    const x = solvePenta(d, e, f, b);
    for (let i = i0; i <= i1; i++) t[i] = x[i - i0];
    // Stiffen a short stretch around each bend that is too sharp (the bend alone, and it only moves aside), a
    // little each round: stiffening too much at once makes the follower lag far behind at the start of a row.
    const stiffen = new Float64Array(n).fill(1);
    let sharp = 0;
    for (let k = 1; k + 1 < n; k++) {
      const bend = Math.abs(t[k - 1] - 2 * t[k] + t[k + 1]);
      if (bend <= BEND) continue;
      sharp++;
      const by = Math.min(4, bend / BEND);
      for (let j = Math.max(0, k - 8); j <= Math.min(n - 1, k + 8); j++) stiffen[j] = Math.max(stiffen[j], by);
    }
    if (!sharp) break;
    for (let k = 0; k < n; k++) lambda[k] = Math.min(base * 1e4, lambda[k] * stiffen[k]);
  }
  if (end >= 0) keepInView(t, s, row, view);
  // Keyframes: the fewest knots whose straight pieces stay within TOLERANCE of the curve.
  const knots = [0];
  let from = 0;
  let low = -Infinity;
  let high = Infinity;
  for (let j = 1; j < n; j++) {
    const ds = s[j] - s[from];
    const slope = (t[j] - t[from]) / ds;
    if (j > from + 1 && (slope < low || slope > high)) {
      knots.push(j - 1);
      from = j - 1;
      low = -Infinity;
      high = Infinity;
      j--;
      continue;
    }
    low = Math.max(low, (t[j] - TOLERANCE - t[from]) / ds);
    high = Math.min(high, (t[j] + TOLERANCE - t[from]) / ds);
  }
  if (knots.at(-1) !== n - 1) knots.push(n - 1);
  return { lo, hi, s: knots.map(k => s[k]), t: knots.map(k => Math.round(t[k] * 100) / 100) };
}

// The offsets, at scroll position `scroll`, that show neither a gap nor text cut off. In row coordinates, with the
// row on screen from vt (below the controls) to vb:
//   no gap:          offset ≤ vt and offset ≥ vb − followerHeight
//   no text cut off: offset ≥ 0 and ≤ height − followerHeight, but only while that edge of the box is on screen:
//                    past it the bound gives way as fast as the edge leaves (offset ≥ −vt, ≤ end + height − vb)
// Where the follower is shorter than the row's part on screen, no offset avoids a gap; any from vt to
// vb − followerHeight leaves the smallest.
export function inView(scroll: number, row: RowGeometry, view: View): [low: number, high: number] {
  const { top, height, followerHeight } = row;
  const end = height - followerHeight;
  const vt = Math.max(scroll - top + (view.inset ?? 0), 0);
  const vb = Math.min(scroll - top + view.viewport, height);
  const fill = vb - followerHeight;
  const low = Math.max(Math.min(fill, vt), -vt);
  const high = Math.min(Math.max(fill, vt), end + height - vb);
  return [low, Math.max(low, high)];
}

// Fit the curve to the offsets in view: the spline nearest it, of wavelength KEEP, that keeps within them. Each
// round holds every sample that strays past a bound to it, and lets go of one the fit pulls back inside; then what a
// finite hold leaves past a bound (a hundredth of a pixel) is cut back.
function keepInView(t: Float64Array, s: Float64Array, row: RowGeometry, view: View) {
  const n = t.length;
  const low = new Float64Array(n);
  const high = new Float64Array(n);
  let strays = false;
  for (let i = 0; i < n; i++) {
    [low[i], high[i]] = inView(s[i], row, view);
    if (t[i] < low[i] - 0.01 || t[i] > high[i] + 0.01) strays = true;
  }
  if (!strays) return;
  const mu = (KEEP / (2 * Math.PI * STEP)) ** 4;
  const hold = mu * 1e4 + 1e6;
  // The bending term's matrix, μ·ΔᵀΔ: diagonal D, off-diagonals E and F.
  const D = new Float64Array(n);
  const E = new Float64Array(n);
  const F = new Float64Array(n);
  const stencil = [1, -2, 1];
  for (let k = 1; k + 1 < n; k++) {
    for (let a = 0; a < 3; a++) {
      for (let c = a; c < 3; c++) {
        const v = mu * stencil[a] * stencil[c];
        if (c === a) D[k - 1 + a] += v;
        else if (c === a + 1) E[k - 1 + a] += v;
        else F[k - 1 + a] += v;
      }
    }
  }
  const free = Float64Array.from(t);
  const side = new Int8Array(n);  // +1 held at the upper bound, −1 at the lower
  let x = free;
  for (let round = 0; round < 400; round++) {
    const d = new Float64Array(n);
    const b = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const w = side[i] ? hold : 0;
      d[i] = 1 + D[i] + w;
      b[i] = free[i] + (side[i] > 0 ? w * high[i] : side[i] < 0 ? w * low[i] : 0);
    }
    x = solvePenta(d, E, F, b);
    let changed = false;
    for (let i = 0; i < n; i++) {
      if (side[i]) {
        // The fit's own pull at i, without the hold: let go where it points back inside.
        let g = (1 + D[i]) * x[i] - free[i];
        if (i >= 1) g += E[i - 1] * x[i - 1];
        if (i >= 2) g += F[i - 2] * x[i - 2];
        if (i + 1 < n) g += E[i] * x[i + 1];
        if (i + 2 < n) g += F[i] * x[i + 2];
        if ((side[i] > 0 && g > 1e-6) || (side[i] < 0 && g < -1e-6)) {
          side[i] = 0;
          changed = true;
        }
      } else if (x[i] > high[i] + 0.01) {
        side[i] = 1;
        changed = true;
      } else if (x[i] < low[i] - 0.01) {
        side[i] = -1;
        changed = true;
      }
    }
    if (!changed) break;
  }
  for (let i = 0; i < n; i++) t[i] = Math.min(Math.max(x[i], low[i]), high[i]);
}

// The follower's offset at a scroll position: the curve's straight pieces, as a linear CSS animation plays them.
export function curveAt(curve: Curve, scroll: number): number {
  const { s, t } = curve;
  if (scroll <= s[0]) return t[0];
  if (scroll >= s[s.length - 1]) return t[t.length - 1];
  let lo = 0;
  let hi = s.length - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (s[mid] <= scroll) lo = mid;
    else hi = mid;
  }
  return t[lo] + (t[hi] - t[lo]) * (scroll - s[lo]) / (s[hi] - s[lo]);
}

export function levelKeyframes(curve: Curve) {
  const { lo, hi, s, t } = curve;
  // The ends exactly 0 and 100: a stop a hair past 100 in floating point is dropped by CSS.
  const offset = (i: number) => i === 0 ? 0 : i === s.length - 1 ? 100 : 100 * (s[i] - lo) / (hi - lo);
  return { lo, hi, frames: s.map((_, i) => ({ offset: offset(i), translate: t[i] })) };
}

// The follower's edges fade where its text runs on past the clip, so a line cut in half reads as text continuing,
// not as a fault. Each fade's opacity is the hidden length over FADE, capped at 1: the fade comes in over the first
// FADE px of hidden text and is gone when nothing is hidden.
export const FADE = 32;

export function fadeAt(translate: number, height: number, followerHeight: number) {
  const clamp = (x: number) => Math.round(100 * Math.min(1, Math.max(0, x / FADE))) / 100;
  return { top: clamp(-translate), bottom: clamp(translate + followerHeight - height) };
}

// Opacity keyframes for both fades, over the same range as levelKeyframes. Runs of equal opacity keep only their
// ends: most of a row shows no fade, or a full one.
export function fadeKeyframes(curve: Curve, height: number, followerHeight: number) {
  const { lo, hi, s, t } = curve;
  // The slide is straight between knots, so the hidden length is too, and the opacity is straight between the
  // points where the hidden length crosses 0 or FADE: add those points, or a long straight piece would bring the
  // fade in across its whole length instead of over the first FADE px.
  const points: { scroll: number; translate: number }[] = [];
  for (let i = 0; i < s.length; i++) {
    points.push({ scroll: s[i], translate: t[i] });
    if (i === s.length - 1) continue;
    const hidden = [(x: number) => -x, (x: number) => x + followerHeight - height];
    const cuts: number[] = [];
    for (const h of hidden) for (const level of [0, FADE]) {
      const a = h(t[i]) - level, b = h(t[i + 1]) - level;
      if (a * b < 0) cuts.push(a / (a - b));
    }
    for (const f of cuts.sort((x, y) => x - y)) points.push({ scroll: s[i] + f * (s[i + 1] - s[i]), translate: t[i] + f * (t[i + 1] - t[i]) });
  }
  const all = points.map(({ scroll, translate }, i) => ({
    offset: i === 0 ? 0 : i === points.length - 1 ? 100 : 100 * (scroll - lo) / (hi - lo), ...fadeAt(translate, height, followerHeight),
  }));
  const thin = (edge: 'top' | 'bottom') => all
    .filter((f, i) => i === 0 || i === all.length - 1 || f[edge] !== all[i - 1][edge] || f[edge] !== all[i + 1][edge])
    .map(f => ({ offset: f.offset, opacity: f[edge] }));
  return { top: thin('top'), bottom: thin('bottom') };
}

interface WordRange<T> {
  node: T;
  start: number;
  end: number;
  distance: number;  // words between the anchor's index and the match
}

// The share of a chapter's anchors whose word must sit within three words of its index for the anchors to be
// trusted. On the right translation 95–100% do; on another translation of the same chapter 12–20% (Ethics,
// Politics, Categories, Topics and Metaphysics I, 2026-12-05), so anchors made for one translation are never laid
// on another's text (a private build puts Tredennick where the public one has Ross).
export const MATCHED = 0.6;

// The reader curls apostrophes; the anchors' words may have straight ones.
const fold = (word: string) => word.toLowerCase().replace(/’/g, "'");

// Call with one chapter's text nodes in DOM order. Offsets are local to each
// node so the caller can create DOM ranges without inserting elements.
export function resolveWords<T extends { textContent: string | null }>(
  nodes: readonly T[],
  anchors: readonly { word: number; text: string }[],
): (WordRange<T> | null)[] {
  const words = nodes.flatMap(node =>
    [...(node.textContent ?? '').matchAll(/[A-Za-z’'-]+/g)].map(match => ({
      node, start: match.index, end: match.index + match[0].length, text: fold(match[0]),
    })),
  );
  return anchors.map(({ word, text }) => {
    const target = fold(text);
    for (let distance = 0; distance <= 12; distance++) {
      const hit = words[word - distance]?.text === target ? words[word - distance]
        : words[word + distance]?.text === target ? words[word + distance] : null;
      if (hit) return { node: hit.node, start: hit.start, end: hit.end, distance };
    }
    return null;
  });
}
