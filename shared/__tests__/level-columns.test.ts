import { describe, expect, it } from 'vitest';
import { buildAnchors, followerOffset, levelKeyframes, lis, readingLine, resolveWords, tAt, yAt, READ, type Point } from '../lib/level-columns';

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
    expect(followerOffset(0, anchors)).toBe(0);
    expect(followerOffset(10, anchors)).toBe(-15);
    expect(followerOffset(20, anchors)).toBe(-30);
    expect(followerOffset(70, anchors)).toBe(10);
    expect(followerOffset(120, anchors)).toBe(50);
  });

  it('ramps to the row end and clamps above and below the row', () => {
    const line = 36, viewport = 100, height = 200;
    expect(readingLine(line, 80, height, viewport)).toBe(0);
    expect(readingLine(line, -20, height, viewport)).toBe(56);
    expect(readingLine(line, -36, height, viewport)).toBe(72);
    expect(readingLine(line, -60, height, viewport)).toBe(120);
    expect(readingLine(line, -100, height, viewport)).toBe(200);
    expect(readingLine(line, -300, height, viewport)).toBe(200);
  });

  it.each([
    { top: 500, height: 300 },
    { top: 500, height: 60 },
    { top: 20, height: 300 },
  ])('reproduces the script slide as keyframes for a row at $top with height $height', ({ top, height }) => {
    const viewport = 100;
    const anchors: Point[] = [[0, 0], [height / 5, 10], [height / 2, 80], [height, 120]];
    const row = { top, height, anchors };
    const { lo, hi, frames } = levelKeyframes(row, viewport);
    const scriptY = (scroll: number) => readingLine(viewport * READ, top - scroll, height, viewport);
    const scriptOffset = (scroll: number) => followerOffset(scriptY(scroll), anchors);
    expect(lo).toBe(Math.max(0, top - viewport));
    expect(hi).toBe(top + height);
    expect(frames[0].offset).toBe(0);
    expect(frames.at(-1)?.offset).toBe(100);
    frames.forEach(({ offset, translate }, i) => {
      const scroll = lo + offset / 100 * (hi - lo);
      expect(yAt(row, scroll, viewport)).toBe(scriptY(scroll));
      expect(tAt(row, scroll, viewport)).toBe(scriptOffset(scroll));
      expect(translate).toBeCloseTo(scriptOffset(scroll), 8);
      if (i === 0) return;
      const previous = frames[i - 1];
      expect(offset).toBeGreaterThan(previous.offset);
      const middleScroll = lo + (previous.offset + offset) / 200 * (hi - lo);
      expect((previous.translate + translate) / 2).toBeCloseTo(scriptOffset(middleScroll), 8);
    });
  });
});

describe('resolveWords', () => {
  it('counts across text nodes and returns node-local offsets', () => {
    const first = { textContent: '“One,” TWO!' };
    const second = { textContent: ' three-part don’t four\'s' };
    expect(resolveWords([first, second], [
      { word: 1, text: 'two' }, { word: 2, text: 'THREE-PART' },
      { word: 3, text: 'don’t' }, { word: 4, text: "four's" },
    ])).toEqual([
      { node: first, start: 7, end: 10 }, { node: second, start: 1, end: 11 },
      { node: second, start: 12, end: 17 }, { node: second, start: 18, end: 24 },
    ]);
  });

  it('selects the nearest match up to twelve words away', () => {
    const node = { textContent: `near ${'x '.repeat(11)}edge near far` };
    expect(resolveWords([node], [
      { word: 11, text: 'near' }, { word: 0, text: 'edge' },
      { word: 0, text: 'far' }, { word: 4, text: 'missing' },
    ])).toEqual([{ node, start: 32, end: 36 }, { node, start: 27, end: 31 }, null, null]);
  });
});
