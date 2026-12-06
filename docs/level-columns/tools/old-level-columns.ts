export type Point = readonly [lead: number, follower: number];

// As in the reader mock, the input is sorted by lead position. Find the
// longest strictly increasing run in follower positions.
export function lis(points: readonly Point[]): Point[] {
  const tails: number[] = [];
  const previous: number[] = [];
  points.forEach((point, index) => {
    let lo = 0;
    let hi = tails.length;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (points[tails[mid]][1] < point[1]) lo = mid + 1;
      else hi = mid;
    }
    previous[index] = lo ? tails[lo - 1] : -1;
    tails[lo] = index;
  });
  const run: Point[] = [];
  for (let index = tails.at(-1) ?? -1; index >= 0; index = previous[index]) {
    run.push(points[index]);
  }
  return run.reverse();
}

export function buildAnchors(points: readonly Point[], height: number, followerHeight: number): Point[] {
  const interior = points
    .filter(([x, y]) => x > 0 && x < height && y > 0 && y < followerHeight)
    .sort(([ax, ay], [bx, by]) => ax - bx || ay - by);
  const anchors: Point[] = [[0, 0]];
  for (const point of lis(interior)) {
    const [x, y] = anchors[anchors.length - 1];
    if (point[0] > x && point[1] > y) anchors.push(point);
  }
  anchors.push([height, followerHeight]);
  return anchors;
}

export function followerOffset(y: number, anchors: readonly Point[]): number {
  let lo = 1;
  let hi = anchors.length - 1;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (anchors[mid][0] < y) lo = mid + 1;
    else hi = mid;
  }
  const [x0, y0] = anchors[lo - 1];
  const [x1, y1] = anchors[lo];
  const followerY = y0 + (y1 - y0) * (x1 > x0 ? (y - x0) / (x1 - x0) : 0);
  return y - followerY;
}

export const READ = 0.36;

export function readingLine(line: number, top: number, height: number, viewport: number): number {
  const bottom = top + height;
  const rampStart = 2 * viewport - line;
  const effective = bottom >= rampStart ? line : bottom >= viewport ? line + (rampStart - bottom) : bottom;
  return Math.max(0, Math.min(height, effective - top));
}

interface RowGeometry {
  top: number;
  height: number;
  anchors: readonly Point[];
}

export function yAt(row: RowGeometry, scroll: number, viewport: number): number {
  return readingLine(viewport * READ, row.top - scroll, row.height, viewport);
}

export function tAt(row: RowGeometry, scroll: number, viewport: number): number {
  return followerOffset(yAt(row, scroll, viewport), row.anchors);
}

export function levelKeyframes(row: RowGeometry, viewport: number) {
  const { top, height, anchors } = row;
  const line = viewport * READ;
  const lo = Math.max(0, top - viewport);
  const hi = top + height;
  const rampStart = hi - 2 * viewport + line;
  const rampEnd = hi - viewport;
  const startsMoving = top - line;
  const breaks = new Set([lo, hi, rampStart, rampEnd, startsMoving]);
  // For short rows the ramp begins while y is still clamped to zero.
  if (rampStart < startsMoving) breaks.add(top + height / 2 - viewport);

  const firstY = yAt(row, lo, viewport);
  const lastY = yAt(row, hi, viewport);
  // The ramp points already account for the first and last anchors.
  for (let i = 1; i < anchors.length - 1; i++) {
    const [leadY] = anchors[i];
    if (firstY >= leadY || lastY < leadY) continue;
    let left = lo;
    let right = hi;
    for (let step = 0; step < 40; step++) {
      const mid = (left + right) / 2;
      if (yAt(row, mid, viewport) < leadY) left = mid;
      else right = mid;
    }
    breaks.add(right);
  }

  const frames = [...breaks].filter(scroll => scroll >= lo && scroll <= hi)
    .sort((a, b) => a - b)
    .map(scroll => ({ offset: 100 * ((scroll - lo) / (hi - lo)), translate: tAt(row, scroll, viewport) }));
  return { lo, hi, frames };
}

interface WordRange<T> {
  node: T;
  start: number;
  end: number;
}

// Call with one chapter's text nodes in DOM order. Offsets are local to each
// node so the caller can create DOM ranges without inserting elements.
export function resolveWords<T extends { textContent: string | null }>(
  nodes: readonly T[],
  anchors: readonly { word: number; text: string }[],
): (WordRange<T> | null)[] {
  const words = nodes.flatMap(node =>
    [...(node.textContent ?? '').matchAll(/[A-Za-z’'-]+/g)].map(match => ({
      node, start: match.index, end: match.index + match[0].length, text: match[0].toLowerCase(),
    })),
  );
  return anchors.map(({ word, text }) => {
    const target = text.toLowerCase();
    for (let distance = 0; distance <= 12; distance++) {
      const hit = words[word - distance]?.text === target ? words[word - distance]
        : words[word + distance]?.text === target ? words[word + distance] : null;
      if (hit) return { node: hit.node, start: hit.start, end: hit.end };
    }
    return null;
  });
}
