// Relative speed of the follower (d translate / d scroll) over one row, old vs new, Politics I upright phone.
import fs from 'node:fs';
import { tAt } from '/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns/docs/level-columns/tools/old-level-columns.ts';
import * as LC from '/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns/shared/lib/level-columns.ts';
const geo = JSON.parse(fs.readFileSync('/private/tmp/claude-501/s/034531020683/scratchpad/climb/geo-Pol-1-390x844.json', 'utf8'));
const view = { viewport: geo.vh, maxScroll: geo.docH - geo.vh };
// pick the row with the most English movement
const scored = geo.rows.map((r: any, i: number) => [Math.abs(r.FH - r.H), i]).sort((a: any, b: any) => b[0] - a[0]);
const out: any = {};
for (const [, i] of scored.slice(0, 3)) {
  const r = geo.rows[i]; const row = { top: r.T, height: r.H, followerHeight: r.FH, anchors: r.anchors };
  const c = LC.levelCurve(row, view);
  const step = 800 / 60; const pts = [];
  for (let s = c.lo; s < c.hi; s += step) {
    const o = (tAt(row as any, s + step, geo.vh) - tAt(row as any, s, geo.vh)) / step;
    const n = (LC.curveAt(c, s + step) - LC.curveAt(c, s)) / step;
    pts.push([Math.round(s - c.lo), +o.toFixed(3), +n.toFixed(3)]);
  }
  out[i] = { H: r.H, FH: r.FH, pts };
  const J = (k: number) => Math.max(...pts.slice(1).map((p, j) => Math.abs(p[k] - pts[j][k])));
  console.log('row', i, 'H', Math.round(r.H), 'FH', Math.round(r.FH), 'n', pts.length, 'max jump old', J(1).toFixed(2), 'new', J(2).toFixed(3), 'range old', Math.min(...pts.map(p => p[1])), Math.max(...pts.map(p => p[1])));
}
fs.writeFileSync('/private/tmp/claude-501/s/034531020683/scratchpad/chartdata.json', JSON.stringify(out));
