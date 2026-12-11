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
    .sort(([ax, ay], [bx, by]) => ax - bx || by - ay);
  // Descending follower positions at equal lead positions keep the LIS strict in both columns.
  return [[0, 0], ...lis(interior), [height, followerHeight]];
}

// The Greek moves with the English at a lock when the surrounding spans allow it.
// Between locks it can slow to a stop or speed up to catch up.
export const EASE = 120;  // px of scroll over which the Greek's speed changes
// Word matches are approximate. Space them out so a dense run of word matches
// cannot make the Greek lurch when the row has no Bekker pairs.
export function wordLocks(anchors: readonly Point[]): Point[] {
  const locks = [anchors[0]];
  const fits = ([x, y]: Point, [previousX, previousY]: Point) =>
    x - previousX >= 3 * EASE && y - previousY <= 3 * (x - previousX);
  for (const point of anchors.slice(1, -1)) {
    if (fits(point, locks[locks.length - 1])) locks.push(point);
  }
  const end = anchors[anchors.length - 1];
  while (locks.length > 1 && !fits(end, locks[locks.length - 1])) locks.pop();
  locks.push(end);
  return locks;
}

export const FRAME_SCROLL = 800 / 60;
const MAX_SPEED = 3;
const CATCH_UP = 0.25;

interface Span {
  ramp: number;
  run: number;
  lock: number;
  delta: number;
}

function distanceAt(u: number, { ramp, run, lock, delta }: Span) {
  const v = u - lock;
  if (v <= 0 || delta === 0) return 0;
  const speed = delta / run;
  if (v < ramp) return speed * v * v / (2 * ramp);
  if (v < run) return speed * (v - ramp / 2);
  return delta - speed * Math.max(0, run + ramp - v) ** 2 / (2 * ramp);
}

// A span starts and ends at page speed. Its fastest possible transition
// ramps to the speed cap (or the triangular peak) and brakes at the same rate.
function fitSpan(lead: number, delta: number, acceleration: number, fastest = false): Span | null {
  const travel = Math.abs(delta);
  if (!travel) return { ramp: 0, run: 0, lock: lead, delta };
  const peak = Math.min(delta < 0 ? MAX_SPEED - 1 : 1, Math.sqrt(travel * acceleration));
  const quickestRamp = peak / acceleration;
  const quickestRun = travel / peak;
  if (quickestRamp + quickestRun > lead + 1e-8) return null;
  if (fastest) return { ramp: quickestRamp, run: quickestRun, lock: Math.max(0, lead - quickestRamp - quickestRun), delta };

  // Keep the lock as long as possible: the move ends as the next pair meets.
  // A catch-up runs a quarter above page speed when the span has the room,
  // and faster when it has not. Prefer the usual 120 px ease.
  const ramp = Math.max(quickestRamp, Math.min(EASE, lead / 2, lead - quickestRun));
  const run = Math.max(ramp, quickestRun, delta > 0 ? 0 : Math.min(lead - ramp, travel / CATCH_UP));
  return { ramp, run, lock: Math.max(0, lead - ramp - run), delta };
}

// The reading line sits this far down the screen.
export const READ = 1 / 3;

export interface LevelOptions {
  read?: number;
  swing?: boolean;  // meet a lone pair by moving out and back
  glide?: number;   // glide evenly from the first lock to the last, each pair within this many px
}

export interface View extends LevelOptions {
  viewport: number;   // screen height, px
  maxScroll: number;  // the page's largest scroll position, px
  inset?: number;     // px: the controls over the top of the screen, where they stay put
}

export function readingPoint(scroll: number, view: Pick<View, 'viewport' | 'read'>): number {
  return scroll + view.viewport * (view.read ?? READ);
}

export interface RowGeometry {
  top: number;             // the follower box's top in document px
  height: number;          // the lead column's height
  followerHeight: number;  // the follower's natural height
  bottomRoom?: number;     // space added below both columns
  topAllowance?: number;   // half-leading of the first Greek line
  lineHeight?: number;     // one Greek line, px: the tolerance, and the first line's extent
  anchors: readonly Point[];
  pairs?: readonly Point[]; // raw Bekker pairs, before matching their orders
}

export interface Curve {
  lo: number;   // scroll positions where the row enters and leaves the screen
  hi: number;
  s: number[];  // knots: scroll position ...
  t: number[];  // ... and the follower's offset there
  locks: readonly Point[];
}

const EDGE_EPSILON = 1e-8;
const TOLERANCE = 0.007; // Maximum px error when drawing a quadratic ramp with straight keyframes.
export const MAX_TOP_ALLOWANCE = 6;

export function levelBoxHeight(row: Pick<RowGeometry, 'height' | 'followerHeight' | 'bottomRoom'>) {
  return Math.max(row.height, row.followerHeight) + (row.bottomRoom ?? 0);
}

const offset = ([x, y]: Point) => x - y;
const ordered = (a: Point, b: Point) => b[0] > a[0] && b[1] >= a[1];

function spanAcceleration(lead: number) {
  // Leave room for the second difference of the straight keyframes.
  const limit = lead >= 2 * EASE ? 0.15 : 0.35;
  return (limit - 4 * TOLERANCE / FRAME_SCROLL) / FRAME_SCROLL;
}

function lockGeometry(row: RowGeometry, view: View, boundBottom = true) {
  const middle = readingPoint(0, view);
  const origin = row.top - middle;
  const lo = Math.max(0, row.top - view.viewport);
  const box = levelBoxHeight(row);
  const hi = Math.max(lo + 1, row.top + box);
  const topLeaves = middle - (view.inset ?? 0);
  const bottomEnters = boundBottom && row.top + box - view.viewport <= view.maxScroll
    ? box - (view.viewport - middle) : Infinity;
  const allowance = Math.min(MAX_TOP_ALLOWANCE, Math.max(0, row.topAllowance ?? 0));
  const ceiling = box - row.followerHeight;
  const clippedEdge = (point: Point) => {
    if (point[0] <= topLeaves && offset(point) < -allowance - EDGE_EPSILON) return 'top';
    if (point[0] >= bottomEnters && offset(point) > ceiling + EDGE_EPSILON) return 'bottom';
    return null;
  };

  const transition = (a: Point, b: Point): Span | null => {
    const lead = b[0] - a[0];
    if (!ordered(a, b)) return null;
    const acceleration = spanAcceleration(lead);
    const delta = offset(b) - offset(a);
    const span = fitSpan(lead, delta, acceleration);
    if (!span || delta >= 0) return span;

    const clearsTop = (motion: Span) => a[0] >= topLeaves ||
      offset(a) + distanceAt(topLeaves - a[0], motion) >= -allowance - EDGE_EPSILON;
    const clearsBottom = (motion: Span) => b[0] <= bottomEnters ||
      offset(a) + distanceAt(bottomEnters - a[0], motion) <= ceiling + EDGE_EPSILON;
    if (clearsTop(span) && clearsBottom(span)) return span;
    // Spread over the whole span, the catch-up is furthest along when the bottom appears.
    const spread = { ...span, run: lead - span.ramp, lock: 0 };
    if (clearsTop(spread) && clearsBottom(spread)) return spread;
    const latest = fitSpan(lead, delta, acceleration, true)!;
    if (!clearsTop(latest)) return null;
    if (clearsBottom(latest)) return latest;
    const earliest = { ...latest, lock: 0 };
    if (!clearsBottom(earliest)) return null;

    // Delay the fastest transition just enough to clear the top. This gives
    // it the most time to get back inside the box as the bottom comes into view.
    let low = 0, high = latest.lock;
    for (let i = 0; i < 48; i++) {
      const lock = (low + high) / 2;
      if (clearsTop({ ...latest, lock })) high = lock;
      else low = lock;
    }
    const delayed = { ...latest, lock: high };
    return clearsBottom(delayed) ? delayed : null;
  };

  const entryStart = (point: Point) => {
    const x = lo - origin;
    const translate = x > topLeaves || offset(point) >= -allowance ? offset(point) : -allowance;
    return { start: [x, x - translate] as Point, translate };
  };

  const entry = (point: Point) => {
    const { start, translate } = entryStart(point);
    if (translate === offset(point)) return { count: 1, start, span: null };
    const span = transition(start, point);
    return { count: Number(!!span), start, span };
  };

  const exit = (point: Point) => {
    if (offset(point) <= ceiling || bottomEnters === Infinity) return null;
    const available = bottomEnters - point[0];
    if (available <= 0) return false;
    // With more room, a short return can still finish before the bottom
    // appears. Keep that option when the new deadline allows a long span.
    const shortLimit = 2 * EASE - EDGE_EPSILON;
    const durations = available >= 2 * EASE ? [available, shortLimit] : [available];
    for (const duration of durations) {
      const x = point[0] + duration;
      const target: Point = [x, x - ceiling];
      const span = transition(point, target);
      if (span) return { target, span };
    }

    // The Greek can still be easing when the bottom comes into view.
    // Reach the edge at speed, then brake inside the box.
    const travel = offset(point) - ceiling;
    for (const limit of [shortLimit, Infinity]) {
      const acceleration = spanAcceleration(limit);
      const speed = Math.min(MAX_SPEED - 1, Math.sqrt(2 * travel * acceleration));
      const ramp = speed / acceleration;
      const run = travel / speed + ramp / 2;
      const lock = Math.min(available - run, limit - run - ramp);
      const settle = point[0] + lock + run + ramp;
      if (lock < 0 || origin + settle >= hi) continue;
      const motion = { lock, ramp, run, delta: -travel - speed * ramp / 2 };
      if (point[0] < topLeaves &&
        offset(point) + distanceAt(topLeaves - point[0], motion) < -allowance - EDGE_EPSILON) continue;
      return { target: [settle, settle - offset(point) - motion.delta] as Point, span: motion };
    }
    return false;
  };

  return { origin, lo, hi, topLeaves, bottomEnters, ceiling, allowance, clippedEdge, transition, entryStart, entry, exit };
}

interface Gate {
  x: number;
  lo: number; hi: number;        // where the point wants the Greek
  floor: number; top: number;    // where it must be
}

// The even design. From the first point to the last the Greek glides on the
// shortest path that keeps each point within tol of level as it crosses: a
// taut string through a window at each point. The ends are exact. The path
// never moves the Greek backward or past 3×, and a point those limits put out
// of reach is missed by as little as they allow. Returns [lead, translate]
// knots, or null when the visible edges cannot be kept.
export function glide(points: readonly Point[], tol: number, {
  topLeaves = -Infinity, allowance = 0, bottomEnters = Infinity, ceiling = Infinity,
} = {}): Point[] | null {
  const first = points[0][0], last = points.at(-1)![0];
  const gates: Gate[] = points.map((point, k) => {
    const need = offset(point), slack = k && k < points.length - 1 ? tol : 0;
    const exact = !k || k === points.length - 1;
    return { x: point[0], lo: need - slack, hi: need + slack, floor: exact ? need : -Infinity, top: exact ? need : Infinity };
  });
  // The visible edges bind from where they are crossed, so the path is checked there too.
  if (topLeaves > first && topLeaves < last) gates.push({ x: topLeaves, lo: -Infinity, hi: Infinity, floor: -Infinity, top: Infinity });
  if (bottomEnters > first && bottomEnters < last) gates.push({ x: bottomEnters, lo: -Infinity, hi: Infinity, floor: -Infinity, top: Infinity });
  gates.sort((a, b) => a.x - b.x);
  for (const gate of gates) {
    if (gate.x <= topLeaves) gate.floor = Math.max(gate.floor, -allowance);
    if (gate.x >= bottomEnters) gate.top = Math.min(gate.top, ceiling);
  }
  // Between gates dx apart the translate may rise by dx (the Greek stops) or fall by 2dx (3×).
  const n = gates.length;
  for (let k = n - 2; k >= 0; k--) {
    const dx = gates[k + 1].x - gates[k].x;
    gates[k].floor = Math.max(gates[k].floor, gates[k + 1].floor - dx);
    gates[k].top = Math.min(gates[k].top, gates[k + 1].top + (MAX_SPEED - 1) * dx);
  }
  for (let k = 1; k < n; k++) {
    const dx = gates[k].x - gates[k - 1].x;
    gates[k].floor = Math.max(gates[k].floor, gates[k - 1].floor - (MAX_SPEED - 1) * dx);
    gates[k].top = Math.min(gates[k].top, gates[k - 1].top + dx);
  }
  if (gates.some(gate => gate.floor > gate.top + EDGE_EPSILON)) return null;

  // Narrow each window to what the points before it allow, missing a point only when the limits force it ...
  const lo = gates.map(gate => gate.floor), hi = gates.map(gate => gate.top);
  for (let k = 0; k < n; k++) {
    const dx = k ? gates[k].x - gates[k - 1].x : 0;
    const reachLo = k ? Math.max(lo[k], lo[k - 1] - (MAX_SPEED - 1) * dx) : lo[k];
    const reachHi = k ? Math.min(hi[k], hi[k - 1] + dx) : hi[k];
    const { lo: want, hi: wantHi } = gates[k];
    lo[k] = Math.min(Math.max(want, reachLo), reachHi);
    hi[k] = Math.max(Math.min(wantHi, reachHi), lo[k]);
  }
  // ... and to what the points after it allow.
  for (let k = n - 2; k >= 0; k--) {
    const dx = gates[k + 1].x - gates[k].x;
    lo[k] = Math.max(lo[k], lo[k + 1] - dx);
    hi[k] = Math.min(hi[k], hi[k + 1] + (MAX_SPEED - 1) * dx);
  }

  // The taut string: from each bend, go straight while one line still fits every window ahead.
  const t = new Array<number>(n);
  t[0] = lo[0];
  for (let a = 0; a < n - 1;) {
    let up = Infinity, down = -Infinity, upAt = n - 1, downAt = n - 1, bend = n - 1;
    t[n - 1] = lo[n - 1];
    for (let k = a + 1; k < n; k++) {
      const dx = gates[k].x - gates[a].x;
      if (dx <= 0) continue;
      const high = (hi[k] - t[a]) / dx, low = (lo[k] - t[a]) / dx;
      if (low > up) { bend = upAt; t[bend] = hi[bend]; break; }
      if (high < down) { bend = downAt; t[bend] = lo[bend]; break; }
      if (high < up) { up = high; upAt = k; }
      if (low > down) { down = low; downAt = k; }
    }
    for (let k = a + 1; k < bend; k++) {
      t[k] = t[a] + (t[bend] - t[a]) * (gates[k].x - gates[a].x) / (gates[bend].x - gates[a].x || 1);
    }
    a = bend;
  }
  return gates.map((gate, k) => [gate.x, t[k]]);
}

// Round up to a layout unit so the browser supplies at least the required room.
function minimumRoom(viewport: number, fits: (room: number) => boolean) {
  if (fits(0)) return 0;
  if (!fits(viewport)) return 0;
  const units = 64;
  let low = 0, high = Math.ceil(viewport * units);
  while (high - low > 1) {
    const mid = Math.floor((low + high) / 2);
    if (fits(mid / units)) high = mid;
    else low = mid;
  }
  return Math.min(viewport, high / units);
}

// A pair above the reading line when the page opens is level at the open;
// one still below it at the page's end is level there.
function placeLock(point: Point, origin: number, maxScroll: number): Point {
  const x = Math.max(-origin, Math.min(maxScroll - origin, point[0]));
  return x === point[0] ? point : [x, x - offset(point)];
}

// The first Greek line and the first English line are a pair, so the row
// starts level: a real pair on both first lines, or one implied at the top.
function firstLinePair(sorted: readonly Point[], row: RowGeometry, { clippedEdge, exit }: ReturnType<typeof lockGeometry>): Point {
  const line = row.lineHeight ?? 0;
  const allowance = Math.min(MAX_TOP_ALLOWANCE, Math.max(0, row.topAllowance ?? 0));
  return sorted.find(point => point[0] < line && point[1] < line && offset(point) >= -allowance &&
    !clippedEdge(point) && exit(point) !== false) ?? [0, 0];
}

// The Greek moves only to meet a pair exactly, and it is moving with the page
// again as that pair crosses the reading line. Which pairs it meets is a
// cheapest path, priced in pairs missed and moves made.
const MOVE = 1;        // a move: few moves, each ending level
const TRAVEL = 0.0015; // and each pixel it covers
const TURN = 1;        // a move against the one before it
const MISS = 2.5;      // a pair more than a line off as it crosses
const HELD = 0.1;      // each line a pair is off, up to three: within a line is the data's own precision
const REACH = 96;      // the pairs one span may pass over

// A lone pair that disagrees with both neighbours costs less to miss than the move out and
// the move back: its number is taken as misplaced, and the Greek does not swing for it.
function chooseLocks(points: readonly Point[], row: RowGeometry, end: number, { clippedEdge, exit, transition }: ReturnType<typeof lockGeometry>, swing = false) {
  const line = row.lineHeight ?? 0;  // unknown: no pair is held
  const need = points.map(offset);
  // The pairs still on screen when the page ends stay in view, so they count double.
  const off = (error: number, k: number) => error <= 1 ? 0 :
    (HELD * Math.min(3, error / line) + (error > line + 1 ? MISS : 0)) * (points[k][0] >= end ? 2 : 1);
  // Every lock ends a move, and a path's cost depends on which way that move went: up, none yet, down.
  const cost = points.map(() => [Infinity, Infinity, Infinity]);
  const previous = points.map(() => [[-1, 1], [-1, 1], [-1, 1]]);
  cost[0][1] = 0;
  for (let j = 1; j < points.length; j++) {
    if (clippedEdge(points[j])) continue;
    // Furthest first: of equal paths, the one with the fewest locks.
    for (let i = Math.max(0, j - REACH); i < j; i++) {
      if (Math.min(...cost[i]) === Infinity) continue;
      const span = transition(points[i], points[j]);
      if (!span) continue;
      const delta = need[j] - need[i];
      let passed = delta ? MOVE + TRAVEL * Math.abs(delta) : 0;
      for (let k = i + 1; k < j; k++)
        passed += off(Math.abs(need[k] - need[i] - distanceAt(points[k][0] - points[i][0], span)), k);
      for (const from of [0, 1, 2]) {
        const to = delta ? Math.sign(delta) + 1 : from;
        const turn = swing || from === 1 || from === to ? 0 : TURN;
        if (cost[i][from] + passed + turn < cost[j][to]) {
          cost[j][to] = cost[i][from] + passed + turn;
          previous[j][to] = [i, from];
        }
      }
    }
  }
  let last = [0, 1], least = Infinity;
  for (let j = 0; j < points.length; j++) {
    const direction = cost[j].indexOf(Math.min(...cost[j]));
    if (cost[j][direction] === Infinity || exit(points[j]) === false) continue;
    let total = cost[j][direction];
    for (let k = j + 1; k < points.length && total < least; k++) total += off(Math.abs(need[k] - need[j]), k);
    if (total < least) {
      least = total;
      last = [j, direction];
    }
  }
  const locks: Point[] = [];
  for (let [j, direction] = last; j >= 0; [j, direction] = previous[j][direction]) locks.push(points[j]);
  return locks.reverse();
}

// Every span between the locks starts and ends at page speed, inside the row's visible edges.
function joins(locks: readonly Point[], { clippedEdge, entry, exit, transition }: ReturnType<typeof lockGeometry>) {
  return !!locks.length && !!entry(locks[0]).count && exit(locks.at(-1)!) !== false &&
    locks.every((point, i) => !clippedEdge(point) && (!i || !!transition(locks[i - 1], point)));
}

function rowLocks(row: RowGeometry, view: View, boundBottom = true) {
  const geometry = lockGeometry(row, view, boundBottom);
  const sorted = (row.pairs ?? row.anchors.slice(1, -1)).slice().sort(([x, y], [xx, yy]) => x - xx || y - yy);
  const first = firstLinePair(sorted, row, geometry);
  const sources = new Map<Point, Point>();
  const points = [first, ...sorted.filter(point => point !== first && point[0] >= first[0])].map(point => {
    const placed = placeLock(point, geometry.origin, view.maxScroll);
    sources.set(placed, point);
    return placed;
  });
  const locks = chooseLocks(points, row, view.maxScroll - geometry.origin, geometry, view.swing);
  // With a glide, the Greek glides through every pair from the first lock to the last; it keeps today's entry and exit.
  const glided = view.glide === undefined || locks.length < 2 ? null
    : glide(points.slice(points.indexOf(locks[0]), points.indexOf(locks.at(-1)!) + 1), view.glide, geometry);
  // The curve is timed by the placed points; callers see the pairs they stand for.
  return { locks, curve: { ...makeCurve(locks, geometry, glided), locks: locks.map(point => sources.get(point)!) } };
}

export function followerBottomRoom(row: RowGeometry, view: View): number {
  const { locks } = rowLocks(row, view, false);
  return minimumRoom(view.viewport, bottomRoom => joins(locks, lockGeometry({ ...row, bottomRoom }, view)));
}

export function pageEndRoom(row: RowGeometry, view: View): number {
  const origin = row.top - readingPoint(0, view);
  if (!row.pairs?.some(([x]) => origin + x > view.maxScroll)) return 0;
  const originalRoom = row.bottomRoom ?? 0;
  const target = rowLocks(row, { ...view, maxScroll: Infinity }).curve.locks;
  return Math.ceil(minimumRoom(view.viewport, room => {
    const expanded = { ...row, bottomRoom: originalRoom + room };
    const expandedView = { ...view, maxScroll: view.maxScroll + room };
    // Locks that end the page together must agree: one translation serves them all.
    const locks: Point[] = [];
    for (const point of target) {
      const placed = placeLock(point, origin, expandedView.maxScroll);
      const last = locks.at(-1);
      if (last?.[0] !== placed[0]) locks.push(placed);
      else if (Math.abs(offset(last) - offset(placed)) > 1) return false;
    }
    return joins(locks, lockGeometry(expanded, expandedView));
  }));
}

function makeCurve(locks: readonly Point[], geometry: ReturnType<typeof lockGeometry>, glided: readonly Point[] | null = null) {
  const { origin, lo, hi, topLeaves, bottomEnters, transition, entry, exit } = geometry;
  const first = locks[0], last = locks.at(-1);
  const start = first && entry(first);
  const s: number[] = [lo];
  const t: number[] = [start ? offset(start.start) : 0];
  const add = (x: number, translate: number) => {
    const scroll = origin + x;
    const distance = scroll - s[s.length - 1];
    // Coincident ramps can produce nearly identical knots. Merging those
    // avoids magnifying coordinate rounding when CSS interpolates the curve.
    if (distance <= 1e-5 || scroll >= hi - 1e-5) return;
    const previous = t[t.length - 1];
    s.push(scroll);
    t.push(Math.max(previous - (MAX_SPEED - 1) * distance, Math.min(previous + distance, translate)));
  };

  const addRamp = (x: number, length: number, translate: number, start: number, end: number) => {
    const count = Math.ceil(Math.sqrt(Math.abs(end - start) * length / (8 * TOLERANCE)));
    const breaks = [0, length];
    for (let j = 1; j < count; j++) breaks.push(length * j / count);
    for (const edge of [topLeaves, bottomEnters]) {
      if (x < edge && edge < x + length) breaks.push(edge - x);
    }
    breaks.sort((a, b) => a - b);
    for (const u of breaks) add(x + u, translate + u * (1 - start - (end - start) * u / (2 * length)));
  };

  const addSpan = (a: Point, point: Point, span: Span | null) => {
    if (span?.ramp) {
      const { lock, ramp, run, delta } = span;
      const speed = delta / run;
      addRamp(a[0] + lock, ramp, offset(a), 1, 1 - speed);
      addRamp(a[0] + lock + run, ramp, offset(a) + speed * (run - ramp / 2), 1 - speed, 1);
    }
    add(point[0], offset(point));
  };

  if (first && start) addSpan(start.start, first, start.span);
  if (glided) for (const [x, translate] of glided.slice(1)) add(x, translate);
  else for (let i = 1; i < locks.length; i++) addSpan(locks[i - 1], locks[i], transition(locks[i - 1], locks[i]));
  const ending = last && exit(last);
  if (ending) addSpan(last, ending.target, ending.span);
  s.push(hi);
  t.push(t[t.length - 1]);
  return { lo, hi, s, t, locks };
}

export function levelCurve(row: RowGeometry, view: View): Curve {
  return rowLocks(row, view).curve;
}

// The follower's offset at a scroll position: the curve's straight pieces, as a linear CSS animation plays them.
export function curveAt(curve: Curve, scroll: number): number {
  const { s, t } = curve;
  if (scroll <= s[0]) return t[0];
  if (scroll >= s[s.length - 1]) return t[t.length - 1];
  let lo = 0;
  let hi = s.length - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (s[mid] <= scroll) lo = mid;
    else hi = mid;
  }
  return t[lo] + (t[hi] - t[lo]) * (scroll - s[lo]) / (s[hi] - s[lo]);
}

export function levelKeyframes(curve: Curve) {
  const { lo, hi, s, t } = curve;
  // The ends exactly 0 and 100: a stop a hair past 100 in floating point is dropped by CSS.
  const offset = (i: number) => i === 0 ? 0 : i === s.length - 1 ? 100 : 100 * (s[i] - lo) / (hi - lo);
  return { lo, hi, frames: s.map((_, i) => ({ offset: offset(i), translate: t[i] })) };
}

// A top fade marks text continuing above the visible part of the row.
export const FADE = 32;

export function fadeDepth(height: number) {
  return Math.min(FADE, height / 4);
}

export function fadeAt(translate: number, height: number, allowance = 0) {
  return Math.min(1, Math.max(0, (-translate - allowance) / fadeDepth(height)));
}

// Opacity is linear between the points where hidden text crosses either end of the fade.
export function fadeKeyframes(curve: Curve, height: number, allowance = 0) {
  const { lo, hi, s, t } = curve;
  const frames: { offset: number; opacity: number }[] = [];
  for (let i = 0; i < s.length; i++) {
    frames.push({ offset: i === 0 ? 0 : i === s.length - 1 ? 100 : 100 * (s[i] - lo) / (hi - lo),
      opacity: fadeAt(t[i], height, allowance) });
    if (i === s.length - 1) continue;
    const cuts = [-allowance, -allowance - fadeDepth(height)]
      .map(limit => (limit - t[i]) / (t[i + 1] - t[i])).filter(f => f > 0 && f < 1).sort((a, b) => a - b);
    for (const f of cuts) frames.push({
      offset: 100 * (s[i] + f * (s[i + 1] - s[i]) - lo) / (hi - lo),
      opacity: fadeAt(t[i] + f * (t[i + 1] - t[i]), height, allowance),
    });
  }
  return frames.filter((f, i) => i === 0 || i === frames.length - 1 ||
    f.opacity !== frames[i - 1].opacity || f.opacity !== frames[i + 1].opacity);
}

interface WordRange<T> {
  node: T;
  start: number;
  end: number;
  distance: number;  // words between the anchor's index and the match
}

// The share of a chapter's anchors whose word must sit within three words of its index for the anchors to be
// trusted. On the right translation 95–100% do; on another translation of the same chapter 12–20% (Ethics,
// Politics, Categories, Topics and Metaphysics I, 2026-12-05), so anchors made for one translation are never laid
// on another's text (a private build puts Tredennick where the public one has Ross).
export const MATCHED = 0.6;

// The reader curls apostrophes; the anchors' words may have straight ones.
const fold = (word: string) => word.toLowerCase().replace(/’/g, "'");

// Call with one chapter's text nodes in DOM order. Offsets are local to each
// node so the caller can create DOM ranges without inserting elements.
export function resolveWords<T extends { textContent: string | null }>(
  nodes: readonly T[],
  anchors: readonly { word: number; text: string }[],
): (WordRange<T> | null)[] {
  const words = nodes.flatMap(node =>
    [...(node.textContent ?? '').matchAll(/[A-Za-z’'-]+/g)].map(match => ({
      node, start: match.index, end: match.index + match[0].length, text: fold(match[0]),
    })),
  );
  return anchors.map(({ word, text }) => {
    const target = fold(text);
    for (let distance = 0; distance <= 12; distance++) {
      const hit = words[word - distance]?.text === target ? words[word - distance]
        : words[word + distance]?.text === target ? words[word + distance] : null;
      if (hit) return { node: hit.node, start: hit.start, end: hit.end, distance };
    }
    return null;
  });
}
