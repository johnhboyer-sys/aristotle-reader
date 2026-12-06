// The slide on real pages: three layouts exported from the reader (Politics I on an upright phone, Categories on a
// desktop, Ethics I sideways; docs/level-columns/tools/export.mjs). The follower's speed relative to the page
// must change gently from frame to frame, the words at the reading line must stay close to level, and the shorter
// follower must leave no avoidable gap on screen and cut no text off at an edge in view.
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
    const all: number[] = [];
    const tall: number[] = [];
    geo.rows.forEach((r, i) => {
      for (let s = Math.max(0, r.T - geo.vh) + 2 * step; s < r.T + r.H; s += step) {
        const [a, b, c] = [s - 2 * step, s - step, s].map(x => curveAt(curves[i], x));
        const change = Math.abs((c - b) - (b - a)) / step;
        all.push(change);
        if (r.H >= 1.5 * geo.vh) tall.push(change);
      }
    });
    expect(all.length).toBeGreaterThan(1000);
    expect(tall.length).toBeGreaterThan(500);
    // The piecewise-linear slide this replaced reached 9.7–22 here. Keeping the shorter follower's box over its row
    // forces quick turns where the box has little room: a row hardly taller than the screen must move its follower by
    // the whole difference in heights in the few px of scroll between its top leaving and its bottom coming on (on
    // the desktop page, 67 px in 105, which no curve does under ~0.3); and a follower a screen shorter than its row
    // must hold still on screen from the moment the row's top leaves. Rows of a screen and a half and more stay
    // under 0.2 at worst, and almost everywhere under 0.033.
    expect(Math.max(...all)).toBeLessThan(0.35);
    expect(Math.max(...tall)).toBeLessThan(0.2);
    expect(tall.filter(x => x > 0.033).length / tall.length).toBeLessThan(0.015);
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
    // Near each end of a row the reading line turns to the row's edge, so the follower's box meets it as it shows.
    expect(errors[Math.floor(errors.length * 0.9)]).toBeLessThan(80);
  });

  it('opens no avoidable gap and cuts no text off on screen', () => {
    let gap = 0, cut = 0, seen = 0;
    geo.rows.forEach((r, i) => {
      const end = r.H - r.FH;
      for (let s = Math.max(0, r.T - geo.vh); s < r.T + r.H; s += 4) {
        const u = s - r.T, vt = Math.max(u, 0), vb = Math.min(u + geo.vh, r.H);
        if (vb <= vt) continue;
        const t = curveAt(curves[i], s);
        seen++;
        gap = Math.max(gap, Math.max(0, t - vt) + Math.max(0, vb - (t + r.FH)) - Math.max(0, (vb - vt) - r.FH));
        cut = Math.max(cut, vt === 0 ? -t : 0, vb === r.H ? t - end : 0);
      }
    });
    expect(seen).toBeGreaterThan(1000);
    expect(gap).toBeLessThan(3);
    expect(cut).toBeLessThan(3);
  });
});
