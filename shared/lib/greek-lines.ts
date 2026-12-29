// A segment's Greek as the index counts it: token places, lines, and the
// sections a match runs on into. Moved here from the results page so the
// row table (lib/row-table) counts with the same code that draws the rows.
import type { GreekLine, Segment, Token } from './data';

type Lines = Pick<Segment, 'greek'>;

// The identity of one Bekker line, as the reader's anchor ids and citations
// spell it: the suffix belongs to the line, so 244b5 and 244b5a are two lines
// and not one written twice. A number that does stand twice (Physics 227a10)
// keeps its plain address for the first, which every old link means; the second
// is 227a10~2. Only an address carries that: a citation is 227a10 for both.
export function lineRef(n: number, sub?: string, again?: number): string {
  return `${n}${sub ?? ''}${again ? `~${again}` : ''}`;
}
/** What tells a line from every other of its column: number, letter, and standing. */
export type LineName = Pick<GreekLine, 'n' | 'sub' | 'again'>;
export const sameLine = (a: LineName, b: LineName): boolean =>
  a.n === b.n && (a.sub ?? '') === (b.sub ?? '') && (a.again ?? 1) === (b.again ?? 1);

/** A segment's Greek tokens in the order the index counts them. */
export const segTokens = (seg: Lines): Token[] => seg.greek.flatMap(line => line.tokens);

/** The Greek line of the token at index `pos` within a segment. A proximity
 * measure only: the citation is formatted through the work's scheme, which
 * for Stephanus prints the section alone. */
export function lineOfPosition(seg: Lines, pos: number): number {
  let count = 0;
  for (const line of seg.greek) {
    if (pos < count + line.tokens.length) return line.n;
    count += line.tokens.length;
  }
  return seg.greek[seg.greek.length - 1]?.n ?? 1;
}

// The line of the token at `pos`, undefined past the last line.
function lineAt<L extends { tokens: unknown[] }>(greek: L[], pos: number): L | undefined {
  let left = pos;
  for (const l of greek) { if (left < l.tokens.length) return l; left -= l.tokens.length; }
  return undefined;
}

/** The lettered line's suffix of the token at `pos` ("5a" → "a"), undefined
 * for a plain line or a place past the last line. */
export const subOfPosition = (seg: Lines, pos: number): string | undefined => lineAt(seg.greek, pos)?.sub;

/** Which standing of its number the line of the token at `pos` is: 1, or 2 for
 * the second 227a10 (GreekLine.again). */
export const standingOfPosition = (seg: Lines, pos: number): number => lineAt(seg.greek, pos)?.again ?? 1;

/** Each line's tokens in that order: its number, suffix and standing (lineRef)
 * → [first, past last). */
export function lineTokens(seg: Lines): Map<string, [number, number]> {
  const out = new Map<string, [number, number]>();
  let at = 0;
  for (const line of seg.greek) { out.set(lineRef(line.n, line.sub, line.again), [at, at + line.tokens.length]); at += line.tokens.length; }
  return out;
}

/** The sections after `seg` in its book that a match `last` words on from
 * its first reaches into, `reach` words more: none for a match inside it. */
export function sectionsAfter<S extends Lines>(segments: S[], seg: S, last: number, reach: number): S[] {
  let n = segTokens(seg).length;
  const out: S[] = [];
  for (let k = segments.indexOf(seg) + 1; k > 0 && k < segments.length && n <= last + reach; k++) {
    out.push(segments[k]);
    n += segTokens(segments[k]).length;
  }
  return last < segTokens(seg).length ? [] : out;
}
