// Lines a translation prints out of the order of their numbers. Ross's
// Metaphysics puts 1029b3-12 before 1029b1, and 1070a20 before 1070a12; the
// segment's English says so in `moved` (the manifest's `moved_lines`), and
// whatever reads a place off the English numbers counts places in this order.
import type { GreekLine, Segment } from './data';

type Lines = Pick<Segment, 'greek' | 'english'>;

/** The column's line numbers in the order its primary translation prints them,
 * or null where nothing is moved and the numbers are the order. An empty
 * `moved` marks a column whose Greek is the side out of order. */
export function printedOrder(seg: Lines): number[] | null {
  const runs = seg.english?.moved;
  if (!runs) return null;
  let order = [...new Set(seg.greek.map(l => l.n))].sort((a, b) => a - b);
  for (const { from, to, before } of runs) {
    const rest = order.filter(n => n < from || n > to);
    const at = rest.indexOf(before);
    if (at >= 0) order = [...rest.slice(0, at), ...order.filter(n => n >= from && n <= to), ...rest.slice(at)];
  }
  return order;
}

/** Where a line stands in that order: its number where nothing is moved. */
export function placeIn(order: number[] | null): (n: number) => number {
  if (!order) return n => n;
  const at = new Map(order.map((n, i) => [n, i]));
  return n => at.get(n) ?? order.length;
}

/** The index of line `n` in a column's Greek as printed: the line itself
 * (1029b runs 3-12, 1, 2, 13), else the first past it, else the end. */
export function lineIndex(greek: Pick<GreekLine, 'n'>[], n: number): number {
  const own = greek.findIndex(l => l.n === n);
  const i = own >= 0 ? own : greek.findIndex(l => l.n > n);
  return i < 0 ? greek.length : i;
}

/** The chapter whose `tail` holds a line: lines that end a chapter though the
 * next one opens at a lower number (1029b5 is in VII.3; VII.4 opens at 1029b1). */
export function tailChapter<C extends { tail?: { column: string; from: number; to: number } }>(
  chapters: readonly C[], column: string, line: number,
): C | undefined {
  return chapters.find(({ tail }) => tail && tail.column === column && line >= tail.from && line <= tail.to);
}
