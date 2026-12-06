// The slide on real pages: three layouts exported from the reader (Politics I on an upright phone, Categories on a
// desktop, Ethics I sideways; docs/level-columns/tools/export.mjs). The follower's speed relative to the page
// must change gently from frame to frame, and the words at the reading line must stay close to level.
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { curveAt, followerAt, levelCurve, READ, type Point } from '../lib/level-columns';

interface Geo { vh: number; docH: number; rows: { T: number; H: number; FH: number; anchors: Point[] }[] }
const dir = join(__dirname, 'fixtures', 'level-geo');
const pages = readdirSync(dir).filter(f => f.endsWith('.json'))
  .map(f => [f, JSON.parse(readFileSync(join(dir, f), 'utf8')) as Geo] as const);

describe.each(pages)('level columns on %s', (_, geo) => {
  const view = { viewport: geo.vh, maxScroll: geo.docH - geo.vh };
  const curves = geo.rows.map(r => levelCurve({ top: r.T, height: r.H, followerHeight: r.FH, anchors: r.anchors }, view));

  it('changes the follower’s speed by at most a few percent a frame at 800 px/s, 60 Hz', () => {
    const step = 800 / 60;
    const changes: number[] = [];
    geo.rows.forEach((r, i) => {
      for (let s = Math.max(0, r.T - geo.vh) + 2 * step; s < r.T + r.H; s += step) {
        const [a, b, c] = [s - 2 * step, s - step, s].map(x => curveAt(curves[i], x));
        changes.push(Math.abs((c - b) - (b - a)) / step);
      }
    });
    expect(changes.length).toBeGreaterThan(1000);
    // The piecewise-linear slide this replaced reached 9.7–22 here; the smooth one 0.03–0.12 (short desktop rows).
    expect(Math.max(...changes)).toBeLessThan(0.15);
    const over = changes.filter(x => x > 0.033).length / changes.length;
    expect(over).toBeLessThan(0.01);
  });

  it('keeps the words at the reading line within ~15 px at the median', () => {
    const errors: number[] = [];
    for (let s = 0; s <= view.maxScroll; s += 8) geo.rows.forEach((r, i) => {
      const y = s + geo.vh * READ - r.T;
      if (y > 0 && y < r.H) errors.push(Math.abs(curveAt(curves[i], s) - (y - followerAt(y, r.anchors))));
    });
    errors.sort((a, b) => a - b);
    expect(errors.length).toBeGreaterThan(1000);
    expect(errors[errors.length >> 1]).toBeLessThan(20);
    expect(errors[Math.floor(errors.length * 0.9)]).toBeLessThan(60);
  });
});
