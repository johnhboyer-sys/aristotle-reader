import { describe, expect, it } from 'vitest';
import { scrollPlacing, tapScroll, type Placed } from '../lib/tap-scroll';

// The page scrolled to 1000, a 700 px window under a 60 px bar; the phone's word panel takes the foot from 280.
const now = { scroll: 1000, max: 5000, top: 60, bottom: 700, spare: 30 };
const sheet = { ...now, bottom: 280 };
const line = (y: number): Placed => ({ at: (s) => y + 1000 - s, height: 20 });     // at y now, moving with the page
const near = (got: number | null, want: number) => { expect(got).not.toBeNull(); expect(Math.abs(got! - want)).toBeLessThanOrEqual(2); };

describe('tapScroll', () => {
  it('stays when the word is in sight, and its match, however near an edge', () => {
    for (const y of [60, 200, 680]) expect(tapScroll(line(y), null, now)).toBeNull();
    expect(tapScroll(line(100), line(676), now)).toBeNull();
  });
  it('lifts a word clear of the panel by the shortest way, a line to spare', () => {
    near(tapScroll(line(400), null, sheet), 1170);           // 400 → 230: foot at 250, 30 above the panel
    near(tapScroll(line(30), null, sheet), 940);              // from under the bar: down to 90
  });
  it('shows the word and its match together where they fit', () => {
    near(tapScroll(line(150), line(720), now), 1060);        // ten px short of a line at both edges: the nearest of the ways to share it
    near(tapScroll(line(100), line(718), now), 1040);        // they only just fit: no line to spare
    near(tapScroll(line(650), line(-100), { ...now, bottom: 900 }), 810);
    near(tapScroll(line(400), line(500), sheet), 1270);       // both between bar and panel
  });
  it('keeps the word in sight and brings the match as near as that allows where they do not fit', () => {
    near(tapScroll(line(400), line(1500), now), 1310);        // the word goes to the top, a line below the bar
    near(tapScroll(line(400), line(-1500), now), 750);        // or to the foot
    near(tapScroll(line(240), line(900), sheet), 1150);
  });
  it('goes no further than the page', () => {
    expect(tapScroll(line(400), null, { ...sheet, max: 1050 })).toBe(1050);
    expect(tapScroll(line(400), null, { ...sheet, max: 1000 })).toBeNull();
  });
  it('follows a column that Level columns moves at its own pace', () => {
    // The Greek stands still for the next 100 px, then goes on: 170 px up takes 270 of scroll.
    const word: Placed = { at: (s) => 400 - Math.max(0, s - 1100) + Math.max(0, 1000 - s), height: 20 };
    near(tapScroll(word, null, sheet), 1270);
  });
  it('looks far enough where the Greek is held back for a long way (Ethics VI in Safari)', () => {
    const word: Placed = { at: (s) => 634 - (s - 1000) * 0.27, height: 27 };
    const to = tapScroll(word, null, { ...sheet, bottom: 338 })!;
    expect(word.at(to) + 27).toBeLessThanOrEqual(308.5);
  });
  it('shares what room there is in a short window', () => {
    near(tapScroll(line(200), null, { ...now, bottom: 110 }), 1125);   // 50 px for a 20 px line: 15 either side
  });
});

describe('scrollPlacing', () => {
  it('finds the place across a stretch where the line stands still', () => {
    // Stands at 400 from 1000 to 1300, then goes on.
    const word: Placed = { at: (s) => 400 - Math.max(0, s - 1300) + Math.max(0, 1000 - s), height: 20 };
    expect(scrollPlacing(word, 280, 1100, 5000)).toBeCloseTo(1420, 0);
    expect(scrollPlacing(word, 400, 1100, 5000)).toBe(1100);              // there already
    expect(scrollPlacing(word, 450, 1100, 5000)).toBeCloseTo(950, 0);
  });
  it('goes no further than the page', () => {
    expect(scrollPlacing(line(400), 100, 1000, 1200)).toBe(1200);
    expect(scrollPlacing(line(400), 100.5, 1000, 5000)).toBeCloseTo(1299.5, 1);
  });
});
