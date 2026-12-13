// Read a trace and print, per chapter row, each pair at its crossing and the Greek's moves.
// Usage: node report.mjs trace.json [chapter] [--brief]
import { readFileSync } from 'node:fs';
const r = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const only = process.argv[3] && !process.argv[3].startsWith('--') ? process.argv[3] : null;
const brief = process.argv.includes('--brief');
const f = (x, n = 0) => x == null ? '   -' : x.toFixed(n).padStart(6);
const at = (row, s) => {
  const { s: S, t: T } = row;
  if (!S) return 0;
  if (s <= S[0]) return T[0];
  if (s >= S.at(-1)) return T.at(-1);
  let i = 1; while (S[i] < s) i++;
  return T[i - 1] + (T[i] - T[i - 1]) * (s - S[i - 1]) / (S[i] - S[i - 1]);
};
const sum = { pairs: 0, level: 0, held: 0, miss: 0, moves: 0, travel: 0, reversals: 0, stops: 0, sprints: 0, through: 0, back: 0, worst: 0 };
for (const row of r.rows) {
  const L = row.line, lines = [];
  for (const q of row.pairs) {
    if (q.g == null || !q.shown) { lines.push(`   ${q.k.padEnd(9)} e ${f(q.e)}  ${q.shown ? 'no Greek number' : q.over ? 'overprinted' : 'hidden'}`); continue; }
    sum.pairs++;
    const ad = Math.abs(q.d);
    const cls = ad <= 1 ? 'level' : ad <= L + 1 ? 'held ' : 'MISS ';
    if (ad <= 1) sum.level++; else if (ad <= L + 1) sum.held++; else { sum.miss++; sum.worst = Math.max(sum.worst, ad); }
    // the Greek's speed as the pair crosses (1 = with the page)
    const sc = Math.max(0, Math.min(r.max, q.s));
    const v = 1 - (at(row, sc + 2) - at(row, sc - 2)) / 4;
    const moving = Math.abs(v - 1) > 0.05 && q.s > 0 && q.s < r.max;
    if (ad <= 1 && moving) sum.through++;
    const edge = q.s < 0 ? ' (open)' : q.s > r.max ? ' (end)' : '';
    lines.push(`   ${q.k.padEnd(9)} e ${f(q.e)} g ${f(q.g)} need ${f(q.e - q.g)}  t ${f(q.t)}  d ${f(q.d, 1)}  ${cls}${moving ? ` moving ${v.toFixed(2)}×` : ''}${q.open ? ' open' : ''}${edge}`);
  }
  // moves: maximal monotone runs of the curve on the page's scroll range
  const segs = [];
  if (row.s) {
    let cur = null;
    for (let i = 1; i < row.s.length; i++) {
      const s0 = Math.max(0, row.s[i - 1]), s1 = Math.min(r.max, row.s[i]);
      if (s1 <= s0) continue;
      const t0 = at(row, s0), t1 = at(row, s1);
      const v = (t1 - t0) / (s1 - s0);
      if (v > 1.001) sum.back++;
      const kind = Math.abs(t1 - t0) < 0.02 ? 'with' : v > 0 ? 'wait' : 'fast';
      if (!cur || cur.kind !== kind) { cur = { kind, s0, s1, t0, t1, peak: 1 - v }; segs.push(cur); }
      else { cur.s1 = s1; cur.t1 = t1; if (Math.abs(v) > Math.abs(1 - cur.peak)) cur.peak = 1 - v; }
    }
  }
  const moves = segs.filter(s => s.kind !== 'with' && Math.abs(s.t1 - s.t0) >= 1);
  sum.moves += moves.length;
  moves.forEach((m, i) => {
    sum.travel += Math.abs(m.t1 - m.t0);
    if (i && moves[i - 1].kind !== m.kind) sum.reversals++;
    if (m.peak < 0.05) sum.stops++;
    if (m.peak > 2) sum.sprints++;
  });
  if (brief || (only && row.ch !== only)) continue;
  console.log(`\nch ${row.ch}  top ${f(row.top)}  English ${f(row.eh)}  Greek ${f(row.gh)}  box ${f(row.box)}  line ${L.toFixed(1)}`);
  console.log(lines.join('\n'));
  console.log('   moves: ' + moves.map(s =>
    `${s.kind} ${f(s.s0 + r.meet - row.top).trim()}→${f(s.s1 + r.meet - row.top).trim()} (${(s.t1 - s.t0).toFixed(0)}px, peak ${s.peak.toFixed(2)}×)`).join('; '));
}
console.log(`${process.argv[2]}: pairs ${sum.pairs}: level ${sum.level}, held ${sum.held}, MISS ${sum.miss} (worst ${sum.worst.toFixed(0)}px) | level only in passing ${sum.through} | moves ${sum.moves}, travel ${sum.travel.toFixed(0)}px, reversals ${sum.reversals}, dead stops ${sum.stops}, over 2× ${sum.sprints}, backward ${sum.back}`);
