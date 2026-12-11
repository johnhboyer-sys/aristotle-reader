// Natural reader geometry, measured with levelling off.
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import {
  buildAnchors, curveAt, followerBottomRoom, pageEndRoom, EASE, FRAME_SCROLL, levelBoxHeight, levelCurve, readingPoint, wordLocks, type Curve, type Point,
  type LevelOptions, type RowGeometry, type View,
} from '../lib/level-columns';

const frame = FRAME_SCROLL;
const fixtures = join(__dirname, 'fixtures');

interface BekkerRow extends Omit<RowGeometry, 'anchors'> {
  row: number;
  chapter: string;
  points: (readonly [number, number, string])[];
}

interface Page extends View {
  rows: BekkerRow[];
}

const catPhone = 'Cat-1-390x844.json';
const bekkerDir = join(fixtures, 'level-bekker');
const names = readdirSync(bekkerDir).filter(name => name.endsWith('.json')).sort();
// The reader's Greek line with its padding is 1.72 em: 18 px type on a phone, 19.5 px wider (b.css).
const greekLine = (name: string) => Number(name.split('-')[2].split('x')[0]) <= 700 ? 18 * 1.72 : 19.5 * 1.72;
const load = (name: string) => {
  const page = JSON.parse(readFileSync(join(bekkerDir, name), 'utf8')) as Page;
  return { ...page, rows: page.rows.map(row => ({ ...row, lineHeight: greekLine(name) })) };
};

function englishLeads({ rows: natural, ...view }: Page) {
  // The fixture already uses max(English, Greek) for row spacing. Preserve the
  // inter-row gaps and the footer when translating that layout to follower boxes.
  let heightChange = 0;
  // The reader's default styles have at least this much first-line half-leading.
  const rows = natural.map(measured => {
    const pairs = measured.points.map(([x, y]) => [x, y] as const);
    const { height, followerHeight } = measured;
    const top = measured.top + heightChange;
    const roomView = { ...view, maxScroll: Infinity };
    const row = { ...measured, top, pairs, anchors: buildAnchors(pairs, height, followerHeight), topAllowance: 3 };
    const bottomRoom = followerBottomRoom(row, roomView);
    heightChange += levelBoxHeight({ ...row, bottomRoom }) - levelBoxHeight(measured);
    return { ...row, bottomRoom };
  });
  const finalView = { ...view, maxScroll: view.maxScroll + heightChange };
  const last = rows.at(-1);
  if (last) {
    const room = pageEndRoom(last, finalView);
    last.bottomRoom += room;
    finalView.maxScroll += room;
  }
  return { rows, view: finalView };
}

function assertClip(curve: Curve, row: RowGeometry, view: View, label: string) {
  expect(clipOverruns(curve, row, view), label).toEqual([]);
}

function clipOverruns(curve: Curve, row: RowGeometry, view: View) {
  const edge = row.top - (view.inset ?? 0);
  const bottom = row.top + levelBoxHeight(row) - view.viewport;
  const breaks = [curve.lo, edge, bottom, view.maxScroll, ...curve.s];
  const worst = (edge: 'top' | 'bottom', positions: number[], overrun: (s: number) => number) => {
    let amount = 1e-8, scroll = 0;
    for (const s of positions) {
      const value = overrun(s);
      if (value > amount) { amount = value; scroll = s; }
    }
    return amount > 1e-8 ? [{ edge, amount, scroll }] : [];
  };
  return [
    ...worst('top', breaks.filter(s => s >= curve.lo && s <= Math.min(edge, view.maxScroll)),
      s => -curveAt(curve, s) - (row.topAllowance ?? 0)),
    ...worst('bottom', breaks.filter(s => s >= Math.max(0, bottom) && s <= view.maxScroll),
      s => curveAt(curve, s) - (levelBoxHeight(row) - row.followerHeight)),
  ];
}

function motion(curve: Curve, row: RowGeometry, view: View, label: string) {
  let fastest = { value: 1, s: curve.lo, label };
  for (let i = 1; i < curve.s.length; i++) {
    const value = 1 - (curve.t[i] - curve.t[i - 1]) / (curve.s[i] - curve.s[i - 1]);
    expect(value, label).toBeGreaterThanOrEqual(-1e-8);
    expect(value, label).toBeLessThanOrEqual(3 + 1e-8);
    if (value > fastest.value) fastest = { value, s: curve.s[i - 1], label };
  }
  // The second difference is piecewise linear, so its extrema are at a knot
  // or one frame from a knot. Check both sides of every span boundary too.
  const origin = row.top - readingPoint(0, view);
  const locks = [...new Set(curve.locks.map(([x]) => Math.max(0, Math.min(view.maxScroll, x + origin))))];
  const firstChange = curve.t.findIndex((t, i) => i > 0 && t !== curve.t[i - 1]);
  let lastChange = curve.t.length - 1;
  while (lastChange > 0 && curve.t[lastChange] === curve.t[lastChange - 1]) lastChange--;
  const boundaries = [curve.lo];
  const approach = curve.s[firstChange - 1];
  if (approach > curve.lo && approach < locks[0]) boundaries.push(approach);
  boundaries.push(...locks);
  const settled = curve.s[lastChange];
  if (settled > locks.at(-1)! && settled < curve.hi) boundaries.push(settled);
  boundaries.push(curve.hi);
  const jolts = (step: number) => {
    const positions = [...curve.s, ...boundaries].flatMap(s => [s - step, s, s + step]);
    positions.push(step, view.maxScroll - step);
    let peak = { value: 0, s: curve.lo, label }, long = { ...peak };
    for (const s of positions) {
      if (s < step || s > view.maxScroll - step) continue;
      const value = Math.abs(curveAt(curve, s - step) - 2 * curveAt(curve, s) + curveAt(curve, s + step)) / step;
      if (value > peak.value) peak = { value, s, label };
      const before = boundaries.findIndex(x => x > s - step + 1e-8) - 1;
      if (before >= 0 && boundaries[before + 1] >= s + step - 1e-8 &&
        boundaries[before + 1] - boundaries[before] >= 2 * EASE && value > long.value) long = { value, s, label };
    }
    return { peak, long };
  };
  const { peak: jolt, long } = jolts(frame);
  const { peak: jolt16 } = jolts(16);
  expect(jolt.value, JSON.stringify(jolt)).toBeLessThanOrEqual(0.35 + 1e-8);
  expect(jolt16.value, JSON.stringify(jolt16)).toBeLessThanOrEqual(0.42 + 1e-8);
  expect(long.value, JSON.stringify(long)).toBeLessThanOrEqual(0.15 + 1e-8);
  return { fastest, jolt, jolt16, long };
}

// Times the Greek turns between moving up and moving down against the page,
// counting only moves of at least a pixel, on the screen's scroll range.
function reversals(curve: Curve, maxScroll: number) {
  let direction = 0, from = curveAt(curve, 0), count = 0;
  for (const s of curve.s.filter(s => s >= 0 && s <= maxScroll)) {
    const t = curveAt(curve, s);
    if (Math.abs(t - from) < 1) continue;
    const next = Math.sign(t - from);
    if (direction && next !== direction) count++;
    direction = next;
    from = t;
  }
  return count;
}

const offset = ([x, y]: Point) => x - y;

// Every pair as its number crosses the meeting line: level (within a pixel), held (within a line),
// or missed. Every lock must be level there with the Greek moving at the page's speed.
function pageReport(name: string, options: LevelOptions = {}) {
  const { rows, view } = englishLeads({ ...load(name), ...options });
  const line = greekLine(name);
  const report = { pairs: 0, level: 0, held: 0, missed: [] as string[], locks: 0, lockErrors: [] as string[],
    passing: [] as string[], afterCrossing: [] as string[], reversals: 0,
    fastest: 0, jolt: 0, jolt16: 0, long: 0, room: [] as number[] };
  for (const row of rows) {
    report.room.push(row.bottomRoom);
    if (!row.pairs.length) continue;
    const curve = levelCurve(row, view);
    const label = `ch${row.chapter}`;
    const measured = motion(curve, row, view, label);
    report.fastest = Math.max(report.fastest, measured.fastest.value);
    report.jolt = Math.max(report.jolt, measured.jolt.value);
    report.jolt16 = Math.max(report.jolt16, measured.jolt16.value);
    report.long = Math.max(report.long, measured.long.value);
    assertClip(curve, row, view, label);
    report.reversals += reversals(curve, view.maxScroll);
    const origin = row.top - readingPoint(0, view);
    const clamp = (s: number) => Math.max(0, Math.min(view.maxScroll, s));
    const errorAt = (scroll: number, [x, y]: Point) =>
      Math.max(Math.abs(y + curveAt(curve, clamp(scroll)) - x), Math.abs(y + curveAt(curve, clamp(Math.round(scroll))) - x));
    const keyAt = (point: Point) => row.points[row.pairs.indexOf(point)]?.[2] ?? `[${point.map(v => v.toFixed(1))}]`;
    for (const point of row.pairs) {
      report.pairs++;
      const error = errorAt(origin + point[0], point);
      if (error <= 1) report.level++;
      else if (error <= line + 1) report.held++;
      else report.missed.push(`${label} ${keyAt(point)} (${error.toFixed(0)} px)`);
    }
    const pace = (scroll: number) => 1 - (curveAt(curve, scroll + 0.5) - curveAt(curve, scroll)) / 0.5;
    for (const lock of curve.locks) {
      report.locks++;
      const scroll = origin + lock[0];
      const error = errorAt(scroll, lock);
      if (error > 1) report.lockErrors.push(`${label} ${keyAt(lock)} (${error.toFixed(2)} px)`);
      // On screen, a lock is not a place the Greek is level only in passing.
      if (scroll < 1 || scroll > view.maxScroll - 1) continue;
      if (Math.abs(pace(scroll - 0.5) - 1) > 0.05 || Math.abs(pace(scroll) - 1) > 0.05)
        report.passing.push(`${label} ${keyAt(lock)} (${pace(scroll - 0.5).toFixed(2)}× in, ${pace(scroll).toFixed(2)}× out)`);
    }
    // After a lock crosses the line the Greek waits as late as its speed limit allows.
    const cross = curve.locks.filter(([x]) => origin + x > 0 && origin + x < view.maxScroll);
    for (const [k, lock] of cross.entries()) {
      const next = cross[k + 1];
      if (!next || offset(next) <= offset(lock)) continue;
      const needed = offset(next) - offset(lock) + 2 * EASE;
      const idleUntil = Math.max(origin + lock[0], origin + next[0] - needed);
      const moved = Math.abs(curveAt(curve, idleUntil) - curveAt(curve, origin + lock[0]));
      if (moved > 2) report.afterCrossing.push(`${label} ${keyAt(lock)} (${moved.toFixed(1)} px)`);
    }
  }
  return report;
}

// The most pairs a page may leave more than a line off, and the most turns, by screen.
// The old chooser missed fewer pairs on a phone and turned three to ten times as often.
const budget = (name: string) => name.includes('1280x800') ? { missed: 0.10, reversals: 4 } :
  name.includes('844x390') ? { missed: 0.15, reversals: 25 } : { missed: 0.22, reversals: 30 };

describe('Bekker fixture gate', () => {
  it('uses all 18 work and viewport combinations', () => {
    expect(names).toHaveLength(18);
  });

  it.each(names)('meets or holds the pairs, with every lock level at page speed, in %s', name => {
    const report = pageReport(name);
    if (process.env.LEVEL_FIXTURE_REPORT === '1') process.stdout.write(`gate ${name} ${JSON.stringify(report)}\n`);
    expect(report.pairs).toBeGreaterThan(100);
    expect(report.locks).toBeGreaterThan(10);
    expect(report.level + report.held + report.missed.length).toBe(report.pairs);
    expect(report.lockErrors, name).toEqual([]);
    expect(report.passing, name).toEqual([]);
    expect(report.afterCrossing, name).toEqual([]);
    const { missed, reversals } = budget(name);
    expect(report.missed.length / report.pairs, report.missed.join(', ')).toBeLessThanOrEqual(missed);
    expect(report.reversals, name).toBeLessThanOrEqual(reversals);
  });

  it.each(names)('moves out and back more often when told to swing, and meets more pairs, in %s', name => {
    const calm = pageReport(name), swing = pageReport(name, { swing: true });
    expect(swing.lockErrors, name).toEqual([]);
    expect(swing.passing, name).toEqual([]);
    expect(swing.reversals).toBeGreaterThanOrEqual(calm.reversals);
    expect(swing.missed.length).toBeLessThanOrEqual(calm.missed.length);
  });

  it('skips the Categories phone span that demands 457 px of Greek over 27 px of English', () => {
    const { rows, view } = englishLeads({ ...load(catPhone), read: 1 / 2 });
    const row = rows.find(row => row.chapter === '8' && row.points.some(p => p[2] === '10a:10'))!;
    const [a, b] = ['10a:5', '10a:10'].map(key => row.pairs[row.points.findIndex(p => p[2] === key)]);
    expect(b[0] - a[0]).toBe(27);
    expect(b[1] - a[1]).toBe(457);
    const { locks } = levelCurve(row, view);
    expect(locks.includes(a) && locks.includes(b)).toBe(false);
  });

  it.each([
    ['DA-2-390x844.json', '415b:25'],
    ['Meta-1-390x844.json', '989b:25'],
    ['Poet-1-390x844.json', '1449b:35'],
  ])('keeps the corresponding text within a line in %s', (name, keep) => {
    const { rows, view } = englishLeads({ ...load(name), read: 1 / 2 });
    const row = rows.find(row => row.points.some(point => point[2] === keep))!;
    const pair = row.pairs[row.points.findIndex(point => point[2] === keep)];
    const shift = curveAt(levelCurve(row, view), row.top + pair[0] - readingPoint(0, view));
    expect(Math.abs(shift - offset(pair))).toBeLessThanOrEqual(greekLine(name) + 1);
  });
});

describe('level or hold at the third line', () => {
  it.each(['Cat-1-390x844.json', 'Cat-1-844x390.json'])(
    'stays still for Categories ch. 3 pair 1b:15 in %s: to meet it the Greek would rise above the chapter\'s top', name => {
      const { rows, view } = englishLeads(load(name));
      const row = rows.find(row => row.chapter === '3' && row.points.some(p => p[2] === '1b:15'))!;
      const pair = row.pairs[row.points.findIndex(p => p[2] === '1b:15')];
      expect(offset(pair) - offset(row.pairs[0])).toBeLessThan(-3 * greekLine(name));
      for (const swing of [false, true]) {
        const curve = levelCurve(row, { ...view, swing });
        expect(curve.locks).not.toContain(pair);
        expect(curveAt(curve, row.top + pair[0] - readingPoint(0, view))).toBeCloseTo(offset(row.pairs[0]), 8);
        expect(reversals(curve, view.maxScroll)).toBe(0);
      }
    });

  it('on the desktop Categories ch. 3 pair 1b:15 sits one line off (33.0 against 33.5), so only 1b:20 is locked', () => {
    const { rows, view } = englishLeads(load('Cat-1-1280x800.json'));
    const row = rows.find(row => row.chapter === '3' && row.points.some(p => p[2] === '1b:15'))!;
    const [first, middle, last] = row.pairs;
    const curve = levelCurve(row, view);
    const origin = row.top - readingPoint(0, view);
    expect(Math.abs(offset(middle) - offset(first))).toBeLessThanOrEqual(greekLine('Cat-1-1280x800.json') + 1);
    expect(curve.locks).not.toContain(middle);
    expect(curve.locks).toContain(last);
    expect(Math.abs(curveAt(curve, origin + last[0]) - offset(last))).toBeLessThanOrEqual(1);
  });

  it('puts no lock on Categories ch. 4 pairs 2a:1, 2a:5 and 2a:10 on the desktop, and the Greek stays still', () => {
    const keys = ['2a:1', '2a:5', '2a:10'];
    const { rows, view } = englishLeads(load('Cat-1-1280x800.json'));
    const row = rows.find(row => row.chapter === '4' && keys.every(key => row.points.some(p => p[2] === key)))!;
    const xs = keys.map(key => row.points.find(p => p[2] === key)![0]);
    const curve = levelCurve(row, view);
    expect(curve.locks.filter(([x]) => xs.includes(x))).toEqual([]);
    expect(Math.max(...curve.t) - Math.min(...curve.t)).toBeLessThanOrEqual(1);
    expect(reversals(curve, view.maxScroll)).toBe(0);
  });

  it.each(names)('starts every row with its first lines level in %s', name => {
    const { rows, view } = englishLeads(load(name));
    expect(rows.length).toBeGreaterThan(0);
    for (const row of rows) {
      const origin = row.top - readingPoint(0, view);
      // A real pair on both first lines is that pair; else the first lines meet at the row's top.
      const line = row.lineHeight ?? 0;
      const first = row.pairs.find(([x, y]) => x < line && y < line && x - y >= -3) ?? [0, 0];
      const scroll = Math.max(0, Math.min(view.maxScroll, origin + first[0]));
      const curve = levelCurve(row, view);
      expect(Math.abs(curveAt(curve, scroll) - first[0] + first[1]), `ch${row.chapter} row ${row.row}`).toBeLessThanOrEqual(1);
    }
  });
});

const phoneName = 'level-cat-phone-bekker.json';
const { rows: phoneRows, ...phoneView } = JSON.parse(readFileSync(join(fixtures, phoneName), 'utf8')) as
  View & { rows: (Omit<BekkerRow, 'points'> & { points: Point[] })[] };
const wordDir = join(fixtures, 'level-geo');
interface WordPage { vh: number; docH: number; rows: { T: number; H: number; FH: number; anchors: Point[] }[] }

const pages = [
  { name: phoneName, view: phoneView,
    rows: phoneRows.map(row => ({ ...row, anchors: buildAnchors(row.points, row.height, row.followerHeight) })) },
  ...readdirSync(wordDir).filter(name => name.endsWith('.json')).map(name => {
    const geo = JSON.parse(readFileSync(join(wordDir, name), 'utf8')) as WordPage;
    return { name, view: { viewport: geo.vh, maxScroll: geo.docH - geo.vh },
      rows: geo.rows.map((r, row) => ({ row, top: r.T, height: r.H, followerHeight: r.FH,
        anchors: wordLocks(buildAnchors(r.anchors, r.H, r.FH)) })) };
  }),
];

describe.each(pages)('existing geometry $name', ({ view: base, rows }) => {
  it.each([0, 60])('keeps movement forward and exposed clip edges clear at inset %i', inset => {
    const view = { ...base, inset };
    for (const row of rows) {
      const curve = levelCurve(row, view);
      motion(curve, row, view, String(row.row));
      assertClip(curve, row, view, String(row.row));
    }
  });
});

it('locks the formerly missed 2 px ticks within the first-line half-leading', () => {
  const { rows, ...page } = load(catPhone);
  const view = { ...page, read: 1 / 2 };
  const missed = [
    ['3', '1b:10'], ['4', '1b:25'], ['6', '4b:20'], ['8', '8b:25'], ['9', '11b:1'],
    ['10', '11b:15'], ['10', '12b:1'], ['10', '13a:1'], ['14', '15b:1'],
  ];
  for (const [chapter, key] of missed) {
    const row = rows.find(row => row.chapter === chapter && row.points.some(p => p[2] === key))!;
    const [x, y] = row.points.find(p => p[2] === key)!;
    const meeting = row.top + x - view.viewport / 2;
    expect(y - x).toBeCloseTo(2, 8);
    expect(meeting).toBeLessThanOrEqual(row.top - (view.inset ?? 0));
    expect(curveAt(levelCurve({ ...row, anchors: [], pairs: [[x, y]], topAllowance: 3 }, view), Math.round(meeting))).toBeCloseTo(-2, 8);
  }
});

function setupPage(page: Page) {
  const { rows, view } = englishLeads(page);
  return rows.map(row => levelCurve(row, view));
}

it('sets up each of the 18 Bekker pages in under half a second', () => {
  for (const name of names) {
    const page = load(name);
    const start = performance.now();
    expect(setupPage(page).length, name).toBeGreaterThan(0);
    expect(performance.now() - start, name).toBeLessThan(500);
  }
});

const densePatterns = [
  { name: 'spurts', step: 27, greek: (i: number) => i % 7 ? 15 : 150 },
  { name: 'alternating', step: 60, greek: (i: number) => i % 2 ? 18 : 150 },
];

// One span passes over at most a fixed number of pairs, so the work grows with the row's length.
it.each(densePatterns)('bounds dense Bekker setup time with $name', ({ step, greek }) => {
  const setup = (count: number) => {
    let follower = 0;
    const points: BekkerRow['points'] = Array.from({ length: count }, (_, i) => {
      follower += greek(i);
      return [30 + i * step, follower, String(i)];
    });
    const page = { viewport: 844, inset: 60, maxScroll: 100000, rows: [{
      row: 0, chapter: '1', top: 4000, height: 60 + count * step, followerHeight: follower + 30, points,
    }] };
    const start = performance.now();
    const [curve] = setupPage(page);
    return { ms: performance.now() - start, locks: curve.locks.length };
  };
  const large = setup(800);
  expect(large.locks).toBeGreaterThan(100);
  expect(large.ms).toBeLessThan(500);
  expect(setup(3200).ms).toBeLessThan(2000);
});
