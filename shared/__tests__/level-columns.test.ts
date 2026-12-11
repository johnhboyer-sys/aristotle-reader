import * as levelColumns from '../lib/level-columns';
import { describe, expect, it } from 'vitest';
import { buildAnchors, curveAt, followerBottomRoom, pageEndRoom, fadeAt, fadeKeyframes, EASE, FADE, levelCurve, levelKeyframes, lis, readingPoint, resolveWords, wordLocks, type Curve, type Point } from '../lib/level-columns';

describe('level columns geometry', () => {
  it('finds the increasing follower run in lead order', () => {
    const points: Point[] = [[1, 2], [2, 8], [3, 4], [4, 4], [5, 6]];
    expect(lis(points)).toEqual([[1, 2], [4, 4], [5, 6]]);
    expect(lis([])).toEqual([]);
  });

  it('filters edges and finds the longest run strict in both coordinates', () => {
    expect(buildAnchors([[10, 10], [10, 20], [20, 15], [30, 25], [0, 5], [17, 0], [40, 40]], 40, 40))
      .toEqual([[0, 0], [10, 10], [20, 15], [30, 25], [40, 40]]);
    expect(buildAnchors([], 100, 180)).toEqual([[0, 0], [100, 180]]);
  });

  it('keeps close ticks in the Bekker list and spaces out approximate word locks', () => {
    const anchors = buildAnchors([[400, 1200], [800, 2400]], 900, 4000);
    expect(anchors).toEqual([[0, 0], [400, 1200], [800, 2400], [900, 4000]]);
    expect(wordLocks(anchors)).toEqual([[0, 0], [900, 4000]]);
  });

  it('keeps the unused linear follower interpolation out of the public API', () => {
    expect(levelColumns).not.toHaveProperty('followerAt');
  });

  it('keeps the reading point a third of the way down on short and long pages', () => {
    for (const maxScroll of [0, 100, 400, 960, 1000, 1120, 1280, 20000]) {
      const view = { viewport: 900, maxScroll, inset: 60 };
      for (const scroll of [0, maxScroll / 2, maxScroll]) {
        expect(readingPoint(scroll, view)).toBe(scroll + 300);
      }
    }
  });

  const view = { viewport: 800, read: 1 / 2, maxScroll: 30000 };
  const row = { top: 5000, height: 4000, followerHeight: 6000,
    anchors: [[0, 0], [1000, 1500], [1010, 1900], [2000, 2900], [4000, 6000]] as Point[] };

  it('passes the one pair that disagrees and stays level with the three that agree', () => {
    const pairs: Point[] = [[1000, 1300], [1040, 1040], [1080, 1080], [1600, 1600]];
    const curve = levelCurve({ ...row, pairs }, view);
    expect(curve.locks).toEqual([[0, 0]]);
    for (const [x, y] of pairs.slice(1)) {
      expect(curveAt(curve, row.top + x - view.viewport / 2)).toBeCloseTo(x - y, 8);
    }
  });

  it('does not move for pairs a pixel apart', () => {
    const pairs: Point[] = [[1000, 1000], [1030, 1031], [1060, 1061]];
    const curve = levelCurve({ ...row, pairs }, view);
    expect(curve.locks).toEqual([[0, 0]]);
    expect(Math.max(...curve.t) - Math.min(...curve.t)).toBe(0);
  });

  it('holds the shorter follower still on screen until the next pair catches up', () => {
    const shorter = { top: row.top, height: 4200, followerHeight: 3350, anchors: [
      [0, 0], [1200, 960], [2000, 1560], [2800, 2140], [4200, 3350],
    ] as Point[] };
    const curve = levelCurve(shorter, view);
    const scrollAt = (lead: number) => shorter.top + lead - view.viewport / 2;
    // Lead span 800, follower span 600: lock for 480 px, ease for 120, wait for 80, then ease for 120.
    const lockStart = scrollAt(1200), lockEnd = scrollAt(1680);
    const waitStart = scrollAt(1800), waitEnd = scrollAt(1880);
    const locked = [lockStart, ...curve.s.filter(s => s > lockStart && s < lockEnd), lockEnd]
      .map(s => curveAt(curve, s));
    expect(Math.abs(locked[0] - 240)).toBeLessThanOrEqual(1);
    expect(Math.max(...locked) - Math.min(...locked)).toBeLessThanOrEqual(1);
    const waiting = [waitStart, ...curve.s.filter(s => s > waitStart && s < waitEnd), waitEnd]
      .map(s => curveAt(curve, s) - s);
    expect(Math.max(...waiting) - Math.min(...waiting)).toBeLessThanOrEqual(1);
    expect(Math.abs(curveAt(curve, scrollAt(2000)) - 440)).toBeLessThanOrEqual(1);
  });

  it('uses the taller Greek height and keeps the translation nonpositive', () => {
    const curve = levelCurve(row, view);
    expect(curve.hi).toBe(row.top + row.followerHeight);
    expect(Math.max(...curve.t)).toBe(0);
    expect(curve.locks.length).toBeGreaterThan(0);
  });

  it('opens a shorter Greek column level with the English, with no space above it', () => {
    const first = { top: 200, height: 600, followerHeight: 400,
      anchors: buildAnchors([[300, 200]], 600, 400) };
    const curve = levelCurve(first, { viewport: 900, read: 1 / 2, maxScroll: 5000 });
    expect(curve.locks[0]).toEqual([0, 0]);
    expect(curveAt(curve, 0)).toBe(0);
  });

  it('starts taller Greek level, waits, and brakes inside the box as the bottom enters', () => {
    const geometry = { top: 3000, height: 460, followerHeight: 520, anchors: [], pairs: [[280, 255]] as Point[] };
    const view = { viewport: 390, read: 1 / 2, maxScroll: 10000 };
    const curve = levelCurve(geometry, view);
    const meeting = geometry.top + 280 - 195;
    const bottom = geometry.top + 520 - 390;
    expect(curveAt(curve, geometry.top - 390)).toBe(0);
    expect(curveAt(curve, geometry.top - 195)).toBe(0);
    expect(curveAt(curve, meeting)).toBe(25);
    expect(curveAt(curve, bottom)).toBeCloseTo(0, 8);
    expect(curveAt(curve, bottom + 1)).toBeLessThan(0);
    expect(curve.locks).toEqual([[0, 0], ...geometry.pairs]);
  });

  it('stays still for a displaced English tick between correctly placed neighbours', () => {
    // The last two ticks need 90 px of Greek in 30 px of English: one of them is misplaced.
    const pairs: Point[] = [[200, 200], [400, 400], [660, 600], [690, 690]];
    const geometry = { top: 1000, height: 1600, followerHeight: 1600, anchors: [], pairs };
    const curve = levelCurve(geometry, view);
    expect(curve.locks).toEqual([[0, 0]]);
    expect(Math.max(...curve.t) - Math.min(...curve.t)).toBe(0);

    const crossingSpeed: Point[] = [[200, 200], [400, 400], [660, 660], [690, 750], [950, 950]];
    expect(levelCurve({ ...geometry, pairs: crossingSpeed }, view).locks).toEqual([[0, 0]]);
  });

  it('adds the least bottom room for a reachable late lock and none for an impossible lock', () => {
    const geometry = { top: 1000, height: 600, followerHeight: 600, anchors: [],
      pairs: [[540, 440]] as Point[] };
    const view = { viewport: 390, read: 1 / 2, maxScroll: 5000 };
    const bottomRoom = followerBottomRoom(geometry, view);
    expect(bottomRoom).toBe(100);
    expect(levelCurve({ ...geometry, bottomRoom: bottomRoom - 1 / 64 }, view).locks).toEqual([[0, 0]]);
    expect(levelCurve({ ...geometry, bottomRoom }, view).locks).toEqual([[0, 0], ...geometry.pairs]);
    expect(followerBottomRoom({ ...geometry, pairs: [[590, 25]] }, { ...view, viewport: 200 })).toBe(0);
    expect(levelCurve({ ...geometry, pairs: [[590, 25]] }, { ...view, viewport: 200 }).locks).toEqual([[0, 0]]);
  });

  it('still allows an early return when more room puts the bottom beyond the short easing span', () => {
    // The row starts level, so the Greek has 200 px to fall 241 px behind before the pair.
    const geometry = { top: 1000, height: 800, followerHeight: 800, anchors: [], pairs: [[445, 204]] as Point[] };
    const view = { viewport: 390, read: 1 / 2, maxScroll: 5000 };
    expect(followerBottomRoom(geometry, view)).toBe(0);
    expect(levelCurve({ ...geometry, bottomRoom: 4 }, view).locks).toEqual([[0, 0], ...geometry.pairs]);
  });

  it('drops a lock that cannot approach in time', () => {
    const geometry = { top: 3000, height: 600, followerHeight: 3000, anchors: [],
      pairs: [[40, 2800]] as Point[] };
    const viewport = 390;
    const view = { viewport, read: 1 / 2, maxScroll: 10000 };
    expect(levelCurve(geometry, view).locks).toEqual([[0, 0]]);
  });

  it('opens the naturally aligned first row at zero for heights 500–1000 and length ratios 1–3', () => {
    for (let viewport = 500; viewport <= 1000; viewport++) {
      for (let ratio = 1; ratio <= 3; ratio += 0.25) {
        const row = { top: 180, height: 1000 * ratio, followerHeight: 1000, lineHeight: 30, anchors: [],
          pairs: [[12, 12], [500 * ratio, 500], [800 * ratio, 800]] as Point[] };
        const view = { viewport, read: 1 / 2, maxScroll: 5000 };
        const curve = levelCurve(row, view);
        expect(curveAt(curve, 0)).toBe(0);
        expect(curve.locks).toContain(row.pairs[0]);
        const [x, y] = row.pairs[1];
        expect(curveAt(curve, row.top + x - viewport / 2)).toBeCloseTo(x - y, 8);
      }
    }
  });

  it('keeps the closing pair over an incompatible pair at mid-screen', () => {
    const row = { top: 100, height: 1000, followerHeight: 900, anchors: [],
      pairs: [[50, 50], [650, 650], [800, 700]] as Point[] };
    const view = { viewport: 800, read: 1 / 2, maxScroll: 360 };
    const curve = levelCurve(row, view);
    expect(curve.locks).toEqual([[0, 0], row.pairs[2]]);
    expect(curveAt(curve, 0)).toBe(0);
    expect(curveAt(curve, view.maxScroll)).toBe(100);
  });

  it('adds end room so a close middle lock and the closing pair can both align', () => {
    const row = { top: 1000, height: 700, followerHeight: 600, anchors: [],
      pairs: [[490, 490], [650, 570]] as Point[] };
    const view = { viewport: 400, read: 1 / 2, maxScroll: 1300 };
    const room = pageEndRoom(row, view);
    expect(room).toBeGreaterThan(0);
    expect(room).toBeLessThan(160);
    const curve = levelCurve({ ...row, bottomRoom: room }, { ...view, maxScroll: view.maxScroll + room });
    expect(curve.locks).toEqual([[0, 0], ...row.pairs]);
    expect(curveAt(curve, 1290)).toBeCloseTo(0, 8);
    expect(curveAt(curve, view.maxScroll + room)).toBeCloseTo(80, 8);
  });

  it('uses the later catch-up when it clears the top and bottom', () => {
    const row = { top: 2098.2, height: 1375.40625, followerHeight: 1365.1, anchors: [],
      topAllowance: 3, pairs: [[359.80625, 362.8], [764.80625, 895.3]] as Point[] };
    const view = { viewport: 844, read: 1 / 2, maxScroll: 5000 };
    const curve = levelCurve(row, view);
    expect(curve.locks).toEqual([[0, 0], ...row.pairs]);
    expect(curveAt(curve, row.top)).toBeGreaterThanOrEqual(-3);
    expect(curveAt(curve, row.top + 170)).toBeGreaterThan(-15);
  });

  it('times catch-up to clear both clip edges when neither endpoint timing fits', () => {
    const row = { top: 2000, height: 480, followerHeight: 464, anchors: [],
      topAllowance: 1, pairs: [[120, 80], [400, 440]] as Point[] };
    const view = { viewport: 535, read: 1 / 2, inset: 40, maxScroll: 3541 };
    const curve = levelCurve(row, view);
    expect(curve.locks).toEqual([[0, 0], ...row.pairs]);
    expect(curveAt(curve, row.top - view.inset)).toBeCloseTo(-1, 7);
    expect(curveAt(curve, row.top + 480 - view.viewport)).toBeLessThanOrEqual(16);
  });

  it('puts a ramp knot at the exposed clip edge', () => {
    const row = { top: 2000, height: 637.1, followerHeight: 502.7, anchors: [],
      topAllowance: 3, bottomRoom: 0.5, pairs: [[180.1, 146], [616, 481.1]] as Point[] };
    const view = { viewport: 800, read: 1 / 2, maxScroll: 5000 };
    const curve = levelCurve(row, view);
    expect(curve.s).toContain(row.top);
    expect(curveAt(curve, row.top)).toBeCloseTo(36.116, 3);
  });

  it('meets one of two pairs too close to join, and is moving with the page there', () => {
    // Categories 6a:25 and 6a:30 on the desktop: 100 px of English between them, 201 px of Greek.
    const pairs: Point[] = [[4539.1, 4000.3], [4639.7, 4201.4]];
    const row = { top: 2000, height: 4996.2, followerHeight: 4390.5, anchors: [], pairs };
    const view = { viewport: 800, read: 1 / 2, maxScroll: 10000 };
    const curve = levelCurve(row, view);
    expect(curve.locks).toHaveLength(2);
    const [x, y] = curve.locks[1];
    const meeting = row.top + x - view.viewport / 2;
    expect(curveAt(curve, meeting)).toBeCloseTo(x - y, 7);
    expect(curveAt(curve, meeting - 0.5)).toBeCloseTo(x - y, 1);
    expect(curveAt(curve, meeting + 10)).toBeCloseTo(x - y, 7);
  });

  const lined = { top: 5000, height: 4400, followerHeight: 4000, lineHeight: 30, anchors: [] as Point[] };
  // The locks that end a move: a pair already level needs none.
  const moves = ({ locks }: Curve) => locks.filter(([x, y], i) => i && x - y !== locks[i - 1][0] - locks[i - 1][1]);
  const third = { viewport: 900, maxScroll: 30000 };
  const steps = (needs: number[]): Point[] => needs.map((need, i) => [400 + 300 * i, 400 + 300 * i - need]);

  it('does not swing for a lone pair, however far off, unless told to', () => {
    for (const lone of [40, 70, 200]) {
      const pairs = steps([0, lone, 0, 0]);
      const curve = levelCurve({ ...lined, pairs }, third);
      expect(moves(curve)).toEqual([]);
      expect(Math.max(...curve.t) - Math.min(...curve.t)).toBe(0);
      expect(moves(levelCurve({ ...lined, pairs }, { ...third, swing: true }))).toEqual([pairs[1], pairs[2]]);
    }
  });

  it('follows two pairs that agree, out and back', () => {
    const pairs = steps([0, 70, 70, 0, 0]);
    expect(moves(levelCurve({ ...lined, pairs }, third))).toEqual([pairs[1], pairs[3]]);
  });

  it('meets a last pair that is over a line off, and holds one within a line', () => {
    const far = steps([0, 0, 70]);
    expect(moves(levelCurve({ ...lined, pairs: far }, third))).toEqual([far[2]]);
    const near = steps([0, 0, 30]);
    expect(moves(levelCurve({ ...lined, pairs: near }, third))).toEqual([]);
  });

  it('climbs in few moves, each ending level, with the pairs between held within a line', () => {
    const pairs = steps([0, 25, 50, 75, 100, 125, 150]);
    const curve = levelCurve({ ...lined, pairs }, third);
    expect(moves(curve).length).toBeLessThanOrEqual(3);
    for (const [x, y] of pairs) {
      const shift = curveAt(curve, lined.top + x - readingPoint(0, third));
      expect(Math.abs(shift - (x - y))).toBeLessThanOrEqual(31);
    }
  });

  it('is moving with the page as each lock crosses, and stays so until the next approach', () => {
    const pairs = steps([0, 70, 140, 210, 210, 300]);
    const curve = levelCurve({ ...lined, pairs }, third);
    expect(moves(curve)).toEqual([pairs[1], pairs[2], pairs[3], pairs[5]]);
    for (const [x, y] of curve.locks) {
      const meeting = lined.top + x - readingPoint(0, third);
      expect(curveAt(curve, meeting)).toBeCloseTo(x - y, 8);
      expect(curveAt(curve, meeting - 0.5)).toBeCloseTo(x - y, 1);
      expect(curveAt(curve, meeting + 0.5)).toBeCloseTo(x - y, 1);
    }
    // A wait is as late as it can be: 30 px past a lock the Greek has not moved.
    const [x, y] = pairs[1];
    expect(curveAt(curve, lined.top + x + 30 - readingPoint(0, third))).toBe(x - y);
  });

  it('holds the Greek still within a line and locks a pair past it exactly', () => {
    const view = { viewport: 900, maxScroll: 30000 };
    const row = { top: 5000, height: 2000, followerHeight: 2000, lineHeight: 30, anchors: [] as Point[] };
    const at = (curve: Curve, x: number) => curveAt(curve, row.top + x - readingPoint(0, view));
    // Up, down, up by less than a line: no lock, no motion.
    const calm: Point[] = [[200, 190], [400, 410], [600, 592]];
    const still = levelCurve({ ...row, pairs: calm }, view);
    expect(still.locks).toEqual([[0, 0]]);
    expect(Math.max(...still.t) - Math.min(...still.t)).toBe(0);
    // 100 px off: the Greek moves the whole 100 px, level at the pair. The pair
    // passed on the way (20 px off) is held: nothing moves until the approach.
    const far = levelCurve({ ...row, pairs: [[300, 280], [900, 800]] }, view);
    expect(far.locks).toEqual([[0, 0], [900, 800]]);
    expect(at(far, 300)).toBeCloseTo(0, 8);
    expect(at(far, 900)).toBeCloseTo(100, 8);
    // A lone tick between two that agree is not followed.
    const lone = levelCurve({ ...row, pairs: [[300, 300], [310, 1000], [600, 600]] }, view);
    expect(lone.locks).toEqual([[0, 0]]);
  });

  it('plays the same curve as keyframes and as the script', () => {
    const curve = levelCurve(row, view);
    const { lo, hi, frames } = levelKeyframes(curve);
    expect([lo, hi]).toEqual([curve.lo, curve.hi]);
    expect(frames[0].offset).toBe(0);
    expect(frames.at(-1)?.offset).toBeCloseTo(100, 10);
    frames.forEach(({ offset, translate }, i) => {
      expect(curveAt(curve, lo + offset / 100 * (hi - lo))).toBeCloseTo(translate, 6);
      if (i) expect(offset).toBeGreaterThan(frames[i - 1].offset);
    });
    // few enough to keep the style sheet small
    expect(frames.length).toBeLessThan((hi - lo) / 8);
  });
});

describe('resolveWords', () => {
  it('counts across text nodes and returns node-local offsets', () => {
    const first = { textContent: '“One,” TWO!' };
    const second = { textContent: ' three-part don’t four\'s' };
    expect(resolveWords([first, second], [
      { word: 1, text: 'two' }, { word: 2, text: 'THREE-PART' },
      { word: 3, text: "don't" }, { word: 4, text: 'four’s' },
    ])).toEqual([
      { node: first, start: 7, end: 10, distance: 0 }, { node: second, start: 1, end: 11, distance: 0 },
      { node: second, start: 12, end: 17, distance: 0 }, { node: second, start: 18, end: 24, distance: 0 },
    ]);
  });

  it('selects the nearest match up to twelve words away', () => {
    const node = { textContent: `near ${'x '.repeat(11)}edge near far` };
    expect(resolveWords([node], [
      { word: 11, text: 'near' }, { word: 0, text: 'edge' },
      { word: 0, text: 'far' }, { word: 4, text: 'missing' },
    ])).toEqual([{ node, start: 32, end: 36, distance: 2 }, { node, start: 27, end: 31, distance: 12 }, null, null]);
  });
});

describe('fades', () => {
  it('fades only the top, starting after the first-line allowance', () => {
    expect(fadeAt(-3, 600, 3)).toBe(0);
    expect(fadeAt(-3 - FADE / 2, 600, 3)).toBe(0.5);
    expect(fadeAt(-3 - FADE, 600, 3)).toBe(1);
  });

  it('caps the fade at a quarter of a short clip', () => {
    const curve: Curve = { lo: 0, hi: 100, s: [0, 100], t: [0, -40], locks: [] };
    expect(fadeAt(-10, 40)).toBe(1);
    expect(fadeKeyframes(curve, 40).find(frame => frame.opacity === 1)?.offset).toBe(25);
  });

  it('keeps only the ends of equal runs, over the slide’s range', () => {
    const curve: Curve = { lo: 0, hi: 400, s: [0, 100, 200, 300, 400], t: [0, 0, -200, -400, -400], locks: [] };
    const top = fadeKeyframes(curve, 600);
    expect(top.map(f => f.opacity)).toEqual([0, 0, 1, 1]);
    expect(top.map(f => f.offset)).toEqual([0, 25, 29, 100]);
  });
});

describe('short pages', () => {
  it('ends its keyframes at exactly 0% and 100%', () => {
    const curve = levelCurve({ top: 300, height: 777.7, followerHeight: 901.3, anchors: [[0, 0], [400, 500], [777.7, 901.3]] }, { viewport: 811, read: 1 / 2, maxScroll: 3000.3 });
    const { frames } = levelKeyframes(curve);
    expect(frames[0].offset).toBe(0);
    expect(frames.at(-1)!.offset).toBe(100);
  });
});

describe('review round 2', () => {
  it('brings a fade in over FADE px of hidden text even on a long straight piece', () => {
    // one straight piece from 0 to −800: the top fade is full once 32 px are hidden, 4% of the way along
    const curve: Curve = { lo: 0, hi: 1000, s: [0, 1000], t: [0, -800], locks: [] };
    const top = fadeKeyframes(curve, 600);
    const full = top.find(f => f.opacity === 1)!;
    expect(full.offset).toBeCloseTo(4, 5);
  });

});

describe.each([0, 60])('a shorter follower at inset %i', inset => {
  it('keeps the visible clip edges clear and allows a lock past an offscreen edge', () => {
    const row = { top: 3000, height: 2400, followerHeight: 1500,
      anchors: buildAnchors([[300, 340], [600, 680], [1400, 810], [2200, 1300]], 2400, 1500) };
    const view = { viewport: 800, read: 1 / 2, maxScroll: 20000, inset };
    const curve = levelCurve(row, view);
    const at = (x: number) => curveAt(curve, row.top + x - 400);
    expect(at(300)).toBe(0);
    expect(at(600)).toBeCloseTo(-80, 8);
    expect(at(1400)).toBeCloseTo(590, 8);
    expect(at(2200)).toBe(900);
    for (let x = -400; x <= 2800; x++) {
      if (x <= 400 - inset) expect(at(x)).toBeGreaterThanOrEqual(-1e-8);
      if (x >= 2000) expect(at(x)).toBeLessThanOrEqual(900 + 1e-8);
    }
  });
});

describe('the glide (?lcglide)', () => {
  // A point at lead x that needs the Greek moved by `need`.
  const at = (x: number, need: number): Point => [x, x - need];
  const tAt = (knots: Point[], x: number) => {
    const k = knots.findIndex(([kx]) => kx >= x);
    if (k <= 0) return knots[Math.max(0, k)][1];
    const [x0, t0] = knots[k - 1], [x1, t1] = knots[k];
    return x1 === x0 ? t1 : t0 + (t1 - t0) * (x - x0) / (x1 - x0);
  };
  const slopes = (knots: Point[]) => knots.slice(1).flatMap(([x, t], i) =>
    x > knots[i][0] ? [(t - knots[i][1]) / (x - knots[i][0])] : []);
  const bends = (knots: Point[]) => slopes(knots).filter((s, i, all) => i && Math.abs(s - all[i - 1]) > 1e-9).length;

  const wavy = Array.from({ length: 30 }, (_, k) => at(k * 90, 200 * Math.sin(k / 3) - 4 * k + (k % 3) * 9));

  it.each([0, 13, 40])('keeps every point within %i px as it crosses', tol => {
    const knots = levelColumns.glide(wavy, tol)!;
    wavy.forEach(([x, y], k) => {
      const slack = k === 0 || k === wavy.length - 1 ? 0 : tol;
      expect(Math.abs(tAt(knots, x) - (x - y))).toBeLessThanOrEqual(slack + 1e-9);
    });
  });

  it('never moves the Greek backward or faster than 3× the page', () => {
    const wild = Array.from({ length: 40 }, (_, k) => at(k * 37, ((k * 7919) % 400) - 200));
    for (const tol of [0, 13]) {
      for (const s of slopes(levelColumns.glide(wild, tol)!)) {
        expect(s).toBeLessThanOrEqual(1 + 1e-9);
        expect(s).toBeGreaterThanOrEqual(-2 - 1e-9);
      }
    }
  });

  it('runs straight through every point at tol 0', () => {
    const knots = levelColumns.glide(wavy, 0)!;
    for (const [x, y] of wavy) expect(knots).toContainEqual([x, expect.closeTo(x - y, 9)]);
    for (const [x] of knots) expect(wavy.some(point => point[0] === x)).toBe(true);
  });

  it('makes one straight glide through points that jitter less than tol about a line', () => {
    const line = Array.from({ length: 25 }, (_, k) => at(k * 50, -0.4 * k * 50 + (k && k < 24 ? ((k * 37) % 25) - 12 : 0)));
    const knots = levelColumns.glide(line, 13)!;
    expect(bends(knots)).toBe(0);
    expect(tAt(knots, 600)).toBeCloseTo(-240, 9);
  });

  it('plays the glide between the first and last lock when the view asks for it', () => {
    const view = { viewport: 800, read: 1 / 2, maxScroll: 30000 };
    const pairs: Point[] = Array.from({ length: 12 }, (_, k) => [300 * k + 200, 300 * k + 200 - 60 * Math.sin(k)]);
    const row = { top: 5000, height: 4000, followerHeight: 4000, anchors: buildAnchors(pairs, 4000, 4000), pairs };
    const curve = levelCurve(row, { ...view, glide: 0 });
    const [start, end] = [curve.locks[0][0], curve.locks.at(-1)![0]];
    expect(end - start).toBeGreaterThan(2000);
    for (const [x, y] of pairs) {
      if (x >= start && x <= end) expect(curveAt(curve, row.top + x - 400)).toBeCloseTo(x - y, 6);
    }
    expect(levelCurve(row, view).t).not.toEqual(curve.t);
  });

  it('misses a point it cannot reach within the speed limits, and keeps the limits', () => {
    // Needs +300 px over 100 px of scroll: the Greek would have to run backward.
    const knots = levelColumns.glide([at(0, 0), at(100, 300), at(1000, 0)], 0)!;
    expect(tAt(knots, 100)).toBeCloseTo(100, 9);
    expect(tAt(knots, 1000)).toBe(0);
    for (const s of slopes(knots)) expect(s >= -2 - 1e-9 && s <= 1 + 1e-9).toBe(true);
  });
});
