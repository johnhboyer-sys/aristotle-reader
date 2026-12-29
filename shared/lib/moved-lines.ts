// Lines a translation prints out of the order of their numbers. Ross's
// Metaphysics puts 1029b3-12 before 1029b1, and 1070a20 before 1070a12; the
// segment's English says so in `moved` (the manifest's `moved_lines`), and
// whatever reads a place off the English numbers counts places in this order.
import type { GreekLine, Segment } from './data';

type Lines = Pick<Segment, 'greek' | 'english'>;
type Placed = Pick<Segment, 'column' | 'english'>;

/** Added to the number of a line printed in another column's English, to keep
 * it apart from that column's own lines (FOREIGN in pipeline refs.py). */
export const FOREIGN = 1000;
export const tickLine = (t: { n: number; column?: string }): number => t.n + (t.column ? FOREIGN : 0);
/** The column the foreign lines in a segment's English belong to. */
export const foreignColumn = (seg: Lines): string | undefined => seg.english?.moved?.find(r => r.column)?.column;
/** Where a line of the segment is printed when that is another column. */
export const awayColumn = (seg: Lines, line: number): string | undefined =>
  seg.english?.away?.find(r => line >= r.from && line <= r.to)?.column;

/** The run a line of the segment is printed in when that is another column, and the number it goes by there.
 * Where the number just past a run stands twice, its first half stands with the run and went with it: Ross's
 * 227a7-10 has the start of line 10, and the English 10 of 227a is the second half's. */
export function awayLine(seg: Lines, line: Pick<GreekLine, 'n' | 'sub' | 'again'>): { column: string; n: number; run: object } | undefined {
  const again = (line.again ?? 1) > 1;
  for (const run of seg.english?.away ?? []) {
    if (line.n >= run.from && line.n <= run.to) return { column: run.column, n: line.n, run };
    if (line.n !== run.to + 1 || line.sub || again) continue;
    const at = seg.greek.findIndex(l => l.n === line.n);
    if (seg.greek[at - 1]?.n === run.to && seg.greek.some(l => l.n === line.n && l.again)) return { column: run.column, n: run.to, run };
  }
  return undefined;
}

/** For a line inside a moved run that has no number of its own in the English (1456a7 of Fyfe's 1456a7-10): the
 * run's number to go to, the last at or before it, else the first after. Null for a line that is not moved. */
export function runTick(segs: readonly Placed[], column: string, line: number): number | null {
  const holds = (r: { from: number; to: number }) => line >= r.from && line <= r.to;
  for (const seg of segs) for (const run of seg.english?.moved ?? []) {
    if ((run.column ?? seg.column) !== column || !holds(run)) continue;
    const ticks = (seg.english?.bekker ?? []).filter(t => t.column === run.column && t.n >= run.from && t.n <= run.to).map(t => t.n);
    return ticks.filter(n => n <= line).at(-1) ?? ticks.find(n => n > line) ?? null;
  }
  return null;
}

/** The column's line numbers in the order its primary translation prints them,
 * or null where nothing is moved and the numbers are the order. An empty
 * `moved` marks a column whose Greek is the side out of order. Another
 * column's lines are FOREIGN + n; lines printed elsewhere are left out. */
export function printedOrder(seg: Lines): number[] | null {
  const runs = seg.english?.moved;
  if (!runs) return null;
  let order = [...new Set(seg.greek.map(l => l.n))].sort((a, b) => a - b)
    .filter(n => !awayColumn(seg, n));
  for (const { from, to, before, column } of runs) {
    const own = (n: number) => !column && n >= from && n <= to;
    const run = column ? Array.from({ length: to - from + 1 }, (_, i) => FOREIGN + from + i) : order.filter(own);
    const rest = order.filter(n => !own(n));
    const at = before === undefined ? rest.length : rest.indexOf(before);
    if (at >= 0) order = [...rest.slice(0, at), ...run, ...rest.slice(at)];
  }
  return order;
}

/** Where a line stands in that order: its number where nothing is moved. */
export function placeIn(order: number[] | null): (n: number) => number {
  if (!order) return n => n;
  const at = new Map(order.map((n, i) => [n, i]));
  return n => at.get(n) ?? order.length;
}

/** The ticks down a column's English by place in that order. Moved lines can
 * leave a column no number at its head (1315a opens at line 2), or another
 * column's number last (1456a10 in 1455b): the head and the end are places
 * there too, so the words by them are not read as the nearest number's. */
export function placedTicks(order: number[] | null, ticks: { n: number; offset: number; column?: string }[], length: number) {
  const place = placeIn(order);
  const placed = ticks.map(t => ({ n: place(tickLine(t)), offset: t.offset }));
  if (!order || !ticks.length) return placed;
  if (placed[0].n > 0 && placed[0].offset > 0) placed.unshift({ n: 0, offset: 0 });
  if (ticks.at(-1)!.column) placed.push({ n: order.length, offset: length });
  return placed;
}

/** The index of line `n` in a column's Greek as printed: the line itself
 * (1029b runs 3-12, 1, 2, 13), else the first past it, else the end. */
export function lineIndex(greek: Pick<GreekLine, 'n'>[], n: number): number {
  const own = greek.findIndex(l => l.n === n);
  const i = own >= 0 ? own : greek.findIndex(l => l.n > n);
  return i < 0 ? greek.length : i;
}

type Run = { column: string; from: number; to: number };
/** The chapter that holds a line though its number says another: a line of its `tail`, which ends it though the next
 * one opens at a lower number (1029b5 is in VII.3; VII.4 opens at 1029b1), or of its `back`, which follows its
 * opening with a lower number (243a11 is in Physics VII.2, which opens at 243a32). */
export function tailChapter<C extends { tail?: Run; back?: Run }>(chapters: readonly C[], column: string, line: number): C | undefined {
  return chapters.find(({ tail, back }) => [tail, back].some(run => run && run.column === column && line >= run.from && line <= run.to));
}
