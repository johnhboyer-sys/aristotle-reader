// Score a slide on geometry exported by export.mjs: jerk while scrolling at several speeds, and levelling error.
// node score.ts geo-*.json base mod      (base = the piecewise-linear slide of cbc455b39a, mod = the current one)
// J = change in the follower's speed relative to the page, between consecutive frames, as a fraction of the page's
// speed; "over" = frames where J > 0.033, the per-frame slowing of an iOS fling.
import fs from 'node:fs';
import { levelKeyframes, READ } from './old-level-columns.ts';


import * as LC from '/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns/shared/lib/level-columns.ts';
type Row = { T: number; H: number; FH: number; anchors: readonly (readonly [number, number])[] };

type Curve = { S: number[]; t: number[] };
const interp = (c: Curve, s: number) => {
  const { S, t } = c; if (s <= S[0]) return t[0]; if (s >= S[S.length - 1]) return t[t.length - 1];
  let lo = 0, hi = S.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (S[m] <= s) lo = m; else hi = m; }
  return t[lo] + (t[hi] - t[lo]) * (s - S[lo]) / (S[hi] - S[lo]);
};
const fAt = (y: number, a: readonly (readonly [number, number])[]) => {
  let lo = 1, hi = a.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (a[m][0] < y) lo = m + 1; else hi = m; }
  const [x0, y0] = a[lo - 1], [x1, y1] = a[lo]; return y0 + (y1 - y0) * (x1 > x0 ? (y - x0) / (x1 - x0) : 0);
};
const q = (a: number[], p: number) => { if (!a.length) return NaN; const s = [...a].sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(s.length * p))]; };

export function curves(geo: any, method: string, L: number, extra: any = {}) {
  const vh = geo.vh, R = vh * READ, sMax = geo.docH - vh;
  return geo.rows.map((r: Row) => {
    if (method === 'base') {
      const k = levelKeyframes({ top: r.T, height: r.H, anchors: r.anchors }, vh);
      return { S: k.frames.map(f => k.lo + f.offset / 100 * (k.hi - k.lo)), t: k.frames.map(f => f.translate) };
    }
    if (method === 'mod') { const c = LC.levelCurve({ top: r.T, height: r.H, followerHeight: r.FH, anchors: r.anchors }, { viewport: vh, maxScroll: sMax }, L || undefined); return { S: c.s, t: c.t }; }
    throw new Error(`unknown method ${method}: base or mod[:smooth]`);
  });
}

export function score(geo: any, cs: Curve[]) {
  const vh = geo.vh, sMax = geo.docH - vh, out: any = { kf: cs.reduce((s, c) => s + c.S.length, 0) };
  const trajs: [string, number[]][] = [];
  for (const [v, fps] of [[200, 60], [800, 60], [2000, 120], [4000, 60]] as const) {
    const a: number[] = []; for (let s = 0; s <= sMax; s += v / fps) a.push(s); trajs.push([`${v}@${fps}`, a]);
  }
  { // flings: 120 Hz, iOS deceleration, from many starts, both directions
    const a: number[] = [];
    for (let s0 = 0; s0 < sMax; s0 += 1500) for (const v0 of [3000, 6000]) {
      let s = s0, v = v0; const seg = [s];
      while (v > 30 && s < sMax) { s += v / 120; v *= 0.998 ** (1000 / 120); seg.push(Math.min(s, sMax)); }
      a.push(NaN, ...seg);
    }
    trajs.push(['fling', a]);
  }
  for (const [name, Ss] of trajs) {
    const J: number[] = [], jabs: number[] = [], par: number[] = [];
    for (let k = 2; k < Ss.length; k++) {
      const [s0, s1, s2] = [Ss[k - 2], Ss[k - 1], Ss[k]];
      if ([s0, s1, s2].some(Number.isNaN) || s2 - s1 < 0.5) continue;
      geo.rows.forEach((r: Row, i: number) => {
        if (r.T - s2 > vh || r.T + r.H - s2 < 0) return;   // not on screen
        const t0 = interp(cs[i], s0), t1 = interp(cs[i], s1), t2 = interp(cs[i], s2);
        const r1 = (t1 - t0) / (s1 - s0), r2 = (t2 - t1) / (s2 - s1);   // relative rate (fraction of page speed)
        J.push(Math.abs(r2 - r1)); jabs.push(Math.abs((t2 - t1) - (t1 - t0) * (s2 - s1) / (s1 - s0))); par.push(Math.abs(r2));
      });
    }
    out[name] = { over: J.filter(x => x > 0.033).length / J.length, J99: q(J, 0.99), Jmax: Math.max(...J), j99: q(jabs, 0.99), jmax: Math.max(...jabs), par50: q(par, 0.5) };
  }
  for (const [lab, frac] of [['err', READ], ['err20', 0.2], ['err55', 0.55], ['err75', 0.75]] as const) {
    const e: number[] = [];
    for (let s = 0; s <= sMax; s += 8) geo.rows.forEach((r: Row, i: number) => {
      const y = s + vh * frac - r.T; if (y <= 0 || y >= r.H) return;
      e.push(Math.abs(interp(cs[i], s) - (y - fAt(y, r.anchors))));
    });
    out[lab] = [q(e, 0.5), q(e, 0.9)];
  }
  // unread English hidden: the row's top below the reading line while t < 0, or its bottom above it while t > end
  let hid = 0;
  for (let s = 0; s <= sMax; s += 8) geo.rows.forEach((r: Row, i: number) => {
    const t = interp(cs[i], s), top = r.T - s, bot = top + r.H;
    if (top > vh * READ && top < vh) hid = Math.max(hid, -t);
    if (bot < vh * READ && bot > 0) hid = Math.max(hid, t - (r.H - r.FH));
  });
  out.hidden = hid;
  return out;
}

if (import.meta.main) {
  const files = process.argv.slice(2).filter(a => a.endsWith('.json'));
  const methods = process.argv.slice(2).filter(a => !a.endsWith('.json'));
  const fmt = (x: number) => (Math.abs(x) >= 10 ? x.toFixed(0) : x.toFixed(2));
  for (const m of methods) {
    const [meth, Ls] = m.split(':'); const agg: any = {};
    for (const f of files) {
      const geo = JSON.parse(fs.readFileSync(f, 'utf8'));
      const s = score(geo, curves(geo, meth, +Ls || 0));
      for (const [k, v] of Object.entries(s)) (agg[k] ||= []).push(v);
    }
    const line = [`${m.padEnd(10)} kf ${agg.kf.reduce((a: number, b: number) => a + b, 0)}`];
    for (const k of ['200@60', '800@60', '2000@120', '4000@60', 'fling']) line.push(`${k} over ${(100 * Math.max(...agg[k].map((x: any) => x.over))).toFixed(2)}% J99 ${fmt(Math.max(...agg[k].map((x: any) => x.J99)))} Jmax ${fmt(Math.max(...agg[k].map((x: any) => x.Jmax)))} jmax ${fmt(Math.max(...agg[k].map((x: any) => x.jmax)))}`);
    for (const k of ['err', 'err20', 'err55', 'err75']) line.push(`${k} ${fmt(q(agg[k].map((x: any) => x[0]), 0.5))}/${fmt(q(agg[k].map((x: any) => x[1]), 0.5))}`);
    line.push(`hidden ${fmt(Math.max(...agg.hidden))} par50 ${fmt(q(agg['800@60'].map((x: any) => x.par50), 0.5))}`);
    console.log(line.join(' | '));
  }
}
