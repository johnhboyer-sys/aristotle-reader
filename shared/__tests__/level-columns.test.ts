import { describe, expect, it } from 'vitest';
import { buildAnchors, curveAt, fadeAt, fadeKeyframes, FADE, followerAt, levelCurve, levelKeyframes, lis, readingPoint, resolveWords, READ, type Curve, type Point } from '../lib/level-columns';

describe('level columns geometry', () => {
  it('finds the increasing follower run in lead order', () => {
    const points: Point[] = [[1, 2], [2, 8], [3, 4], [4, 4], [5, 6]];
    expect(lis(points)).toEqual([[1, 2], [4, 4], [5, 6]]);
    expect(lis([])).toEqual([]);
  });

  it('filters edges, removes equal coordinates and pins both ends', () => {
    expect(buildAnchors([[20, 80], [10, 10], [10, 20], [0, 5], [30, 1], [17, 0], [15, 31]], 30, 31))
      .toEqual([[0, 0], [10, 10], [30, 31]]);
    expect(buildAnchors([], 100, 180)).toEqual([[0, 0], [100, 180]]);
  });

  it('interpolates the follower position between anchors', () => {
    const anchors: Point[] = [[0, 0], [20, 50], [120, 70]];
    expect(followerAt(0, anchors)).toBe(0);
    expect(followerAt(10, anchors)).toBe(25);
    expect(followerAt(70, anchors)).toBe(60);
    expect(followerAt(120, anchors)).toBe(70);
  });

  it('reads at the reading line mid-page and at the screen ends at the ends of the page', () => {
    const view = { viewport: 1000, maxScroll: 20000 };
    expect(readingPoint(0, view)).toBeLessThanOrEqual(0);
    expect(readingPoint(5000, view)).toBeCloseTo(5000 + 1000 * READ, 6);
    expect(readingPoint(20000, view)).toBeGreaterThanOrEqual(21000);
    for (let s = 0; s < 20000; s += 50) expect(readingPoint(s + 50, view)).toBeGreaterThan(readingPoint(s, view));
  });

  // A long row whose English runs half again as long as the Greek, with a sharp bend in the middle.
  const view = { viewport: 800, maxScroll: 30000 };
  const row = { top: 5000, height: 4000, followerHeight: 6000,
    anchors: [[0, 0], [1000, 1500], [1010, 1900], [2000, 2900], [4000, 6000]] as Point[] };
  const sample = (curve: Curve) => {
    const out: number[] = [];
    for (let s = curve.lo; s <= curve.hi; s += 4) out.push(curveAt(curve, s));
    return out;
  };

  it('changes the follower’s speed gradually even where the anchors bend sharply', () => {
    const t = sample(levelCurve(row, view));
    let worst = 0;
    // the follower's rate relative to the page, per 16 px of scroll (a fast frame at 60 Hz is ~16-60 px)
    for (let i = 8; i < t.length; i += 4) {
      const before = (t[i - 4] - t[i - 8]) / 16, after = (t[i] - t[i - 4]) / 16;
      worst = Math.max(worst, Math.abs(after - before));
    }
    expect(worst).toBeGreaterThan(0);
    // BEND allows 3% per 16 px; the keyframes' straight pieces add a little. Piecewise-linear levelling made it 1.6.
    expect(worst).toBeLessThan(0.04);
  });

  it('stays close to level at the reading line away from the row ends', () => {
    // English half again as long, unevenly: the ratio wanders between 1.2 and 1.8 every 150 px of Greek.
    const uneven = { ...row, anchors: Array.from({ length: 27 }, (_, i) =>
      [i * 150, i * 225 + (i % 2 ? 45 : 0)] as Point).concat([[4000, 6000]]) };
    const curve = levelCurve(uneven, view);
    const errors: number[] = [];
    for (let s = row.top + 400; s < row.top + row.height - 1200; s += 10) {
      const y = s + view.viewport * READ - row.top;
      errors.push(Math.abs(curveAt(curve, s) - (y - followerAt(y, uneven.anchors))));
    }
    errors.sort((a, b) => a - b);
    expect(errors.length).toBeGreaterThan(100);
    expect(errors[errors.length >> 1]).toBeLessThan(15);
  });

  it('never hides the follower’s start before it is read, nor its end after', () => {
    const curve = levelCurve(row, view);
    const end = row.height - row.followerHeight;
    let checked = 0;
    for (let s = curve.lo; s <= curve.hi; s += 4) {
      const y = readingPoint(s, view) - row.top;
      if (y <= 0) { expect(curveAt(curve, s)).toBeGreaterThanOrEqual(-0.2); checked++; }
      if (y >= row.height) { expect(curveAt(curve, s)).toBeLessThanOrEqual(end + 0.2); checked++; }
    }
    expect(checked).toBeGreaterThan(100);
    expect(curveAt(curve, curve.hi)).toBeCloseTo(end, 1);
  });

  it('shows a short row on the first screen whole: from its start at the top of the page to its end', () => {
    // 900 px screen, the row at 200 px, its Greek 300 px tall and its English 450.
    const first = { top: 200, height: 300, followerHeight: 450, anchors: [[0, 0], [300, 450]] as Point[] };
    const curve = levelCurve(first, { viewport: 900, maxScroll: 5000 });
    expect(curve.lo).toBe(0);
    expect(curveAt(curve, 0)).toBeCloseTo(0, 1);
    expect(curveAt(curve, curve.hi)).toBeCloseTo(-150, 1);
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
  it('shows each fade only while text is hidden past that edge', () => {
    // A follower 1000 px tall clipped to 600: offsets run from 0 (bottom hidden) to −400 (top hidden).
    expect(fadeAt(0, 600, 1000)).toEqual({ top: 0, bottom: 1 });
    expect(fadeAt(-400, 600, 1000)).toEqual({ top: 1, bottom: 0 });
    expect(fadeAt(-200, 600, 1000)).toEqual({ top: 1, bottom: 1 });
    expect(fadeAt(-FADE / 2, 600, 1000).top).toBe(0.5);
    expect(fadeAt(-390, 600, 1000).bottom).toBeCloseTo(10 / FADE, 2);
  });

  it('keeps only the ends of equal runs, over the slide’s range', () => {
    const curve: Curve = { lo: 0, hi: 400, s: [0, 100, 200, 300, 400], t: [0, 0, -200, -400, -400] };
    const { top, bottom } = fadeKeyframes(curve, 600, 1000);
    expect(top.map(f => f.opacity)).toEqual([0, 0, 1, 1]);
    // full where 32 px are hidden, 29% of the way (not at the next knot, 50%)
    expect(top.map(f => f.offset)).toEqual([0, 25, 29, 100]);
    expect(bottom.map(f => f.opacity)).toEqual([1, 1, 0, 0]);
  });
});

describe('short pages', () => {
  it('reads from the page’s top at scroll 0 to its end at the last scroll position', () => {
    for (const maxScroll of [100, 400, 1000]) {
      const view = { viewport: 800, maxScroll };
      expect(readingPoint(0, view)).toBeLessThan(1);   // the blend (1.2-1.6 screens) leaves under a pixel
      expect(readingPoint(maxScroll, view)).toBeCloseTo(maxScroll + 800, 0);
    }
    expect(readingPoint(0, { viewport: 800, maxScroll: 0 })).toBe(0);
  });

  it('ends its keyframes at exactly 0% and 100%', () => {
    const curve = levelCurve({ top: 300, height: 777.7, followerHeight: 901.3, anchors: [[0, 0], [400, 500], [777.7, 901.3]] }, { viewport: 811, maxScroll: 3000.3 });
    const { frames } = levelKeyframes(curve);
    expect(frames[0].offset).toBe(0);
    expect(frames.at(-1)!.offset).toBe(100);
  });
});

describe('review round 2', () => {
  it('brings a fade in over FADE px of hidden text even on a long straight piece', () => {
    // one straight piece from 0 to −800: the top fade is full once 32 px are hidden, 4% of the way along
    const curve: Curve = { lo: 0, hi: 1000, s: [0, 1000], t: [0, -800] };
    const { top } = fadeKeyframes(curve, 600, 1400);
    const full = top.find(f => f.opacity === 1)!;
    expect(full.offset).toBeCloseTo(4, 5);
  });

  it('moves the reading point by under a pixel when the page grows a pixel across the blend', () => {
    for (const ratio of [1.2, 1.4, 1.6]) {
      const a = { viewport: 1000, maxScroll: ratio * 1000 }, b = { viewport: 1000, maxScroll: ratio * 1000 + 1 };
      for (const scroll of [0, 400, 800, 1200]) expect(Math.abs(readingPoint(scroll, a) - readingPoint(scroll, b))).toBeLessThan(1.5);
    }
  });

  it('keeps the reading point rising with the scroll through the blend', () => {
    for (const ratio of [1.1, 1.3, 1.5, 1.7]) {
      const view = { viewport: 800, maxScroll: ratio * 800 };
      let last = -Infinity;
      for (let scroll = 0; scroll <= view.maxScroll; scroll += 4) {
        const y = readingPoint(scroll, view);
        expect(y).toBeGreaterThan(last);
        last = y;
      }
    }
  });
});

describe.each([0, 60])('the shorter follower covers its row on screen (controls %i px)', inset => {
  // A row taller than the screen whose follower is shorter, with a stretch where the follower runs well ahead of the
  // lead: wherever the follower can span the row's part on screen, no gap opens there, and no text is cut off at an
  // edge of its box that is on screen.
  const H = 2400, FH = 1500, vh = 800, top = 3000, end = H - FH;
  const anchors: [number, number][] = [[0, 0], [600, 200], [1200, 900], [1800, 1100], [H, FH]];
  const view = { viewport: vh, maxScroll: 20000, inset };
  const curve = levelCurve({ top, height: H, followerHeight: FH, anchors }, view);
  // what shows on screen at a scroll position for a given offset: the avoidable gap and the text cut off, px
  const faults = (offset: number, scroll: number) => {
    const u = scroll - top;
    const vt = Math.max(u + inset, 0), vb = Math.min(u + vh, H);
    const gap = Math.max(0, offset - vt) + Math.max(0, vb - (offset + FH));
    const cut = Math.max(vt === 0 ? -offset : 0, vb === H ? offset - end : 0, 0);
    return { gap: gap - Math.max(0, (vb - vt) - FH), cut, shown: vb > vt };
  };

  it('leaves no avoidable gap and cuts no text off on screen', () => {
    let gap = 0, cut = 0;
    for (let scroll = curve.lo; scroll <= curve.hi; scroll += 2) {
      const f = faults(curveAt(curve, scroll), scroll);
      if (!f.shown) continue;
      gap = Math.max(gap, f.gap);
      cut = Math.max(cut, f.cut);
    }
    expect(gap).toBeLessThan(2);
    expect(cut).toBeLessThan(2);
  });

  it('finds gaps in the plain alignment it improves on (the check can fail)', () => {
    let gap = 0;
    for (let scroll = curve.lo; scroll <= curve.hi; scroll += 2) {
      const y = scroll + vh * READ - top;
      const offset = y <= 0 ? 0 : y >= H ? end : y - followerAt(y, anchors);
      const f = faults(offset, scroll);
      if (f.shown) gap = Math.max(gap, f.gap);
    }
    expect(gap).toBeGreaterThan(50);
  });
});
