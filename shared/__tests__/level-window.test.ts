// The English beside a Greek hit, placed by the level-column pairs (lib/level-window).
import { describe, expect, it } from 'vitest';
import type { BookData, LevelAnchor, Segment } from '../lib/data';
import { levelEnglish, levelLine, levelPairs, levelPlaces } from '../lib/level-window';

const T = { id: 'ross', slot: 'secondary' as const };
const PRIMARY = { id: 'main', slot: 'english' as const };
const LINES = 10, PER_LINE = 8;   // a column's Greek

// Two columns of ten lines, eight words a line, one chapter running over both. Greek word i has one English
// word, all[i], in the same order.
const name = (i: number) => 'e' + String(i).replace(/\d/g, d => 'abcdefghij'[+d]);
const all = Array.from({ length: LINES * PER_LINE * 2 }, (_, i) => name(i));
const half = LINES * PER_LINE;
const greek = (c: number) => Array.from({ length: LINES }, (_, l) => ({
  n: l + 1, text: Array.from({ length: PER_LINE }, () => 'λ').join(' '),
  tokens: Array.from({ length: PER_LINE }, (_, i) => ({ t: 'λ', o: i * 2, k: `${c}` })),
}));
type Tick = { n: number; offset: number; real: boolean };
const tick = (words: string[], n: number, word: number): Tick => ({ n, offset: words.slice(0, word).join(' ').length + (word ? 1 : 0), real: true });

function book(ticks: [Tick[], Tick[]] = [[], []]): BookData {
  const seg = (c: 0 | 1): Segment => {
    const text = all.slice(c * half, (c + 1) * half).join(' ');
    return {
      id: `1:${c + 1}a`, column: `${c + 1}a`, greek: greek(c), english: { text, notes: [], markers: [], bekker: ticks[c] },
      ...(c ? {} : { chapterStarts: [{ chapter: '1', beforeLine: 1, wordIndex: 0, engOffset: 0, bekker: '' }] }),
      ross: [{ chapter: '1', text, cont: !!c, bekker: ticks[c] }],
    } as Segment;
  };
  return { book: 1, segments: [seg(0), seg(1)] };
}
// A pair every `step` Greek words; `english` says which word renders it.
const pairs = (step = 4, english = (i: number) => i): LevelAnchor[] =>
  Array.from({ length: Math.ceil(all.length / step) }, (_, k) => k * step).map(i => {
    const inColumn = i % half;
    return [`${i < half ? 1 : 2}a`, String(Math.floor(inColumn / PER_LINE) + 1), inColumn % PER_LINE, '1', english(i), all[english(i)]];
  });
const words = (s: string | null) => (s ?? '').replace(/… | …/g, '').split(' ');
const middle = (s: string | null) => { const w = words(s); return w[Math.floor(w.length / 2)]; };

describe('levelEnglish', () => {
  it('centres the passage on the English of the hit’s own word', () => {
    const b = book();
    for (const t of [T, PRIMARY]) {
      const places = levelPlaces(b, t, pairs())!;
      expect(places).not.toBeNull();
      const got = levelEnglish(places, b.segments[0], 41, 41, 24);
      expect(words(got)).toHaveLength(34);
      expect(Math.abs(all.indexOf(middle(got)) - 41)).toBeLessThanOrEqual(1);
    }
  });

  it('runs on into the next column where the chapter does', () => {
    const b = book();
    const got = words(levelEnglish(levelPlaces(b, T, pairs())!, b.segments[0], half - 2, half - 2, 24));
    expect(got).toContain(all[half - 2]);
    expect(got).toContain(all[half + 5]);
  });

  it('holds the first and the last of the hits that share a passage', () => {
    const b = book();
    const places = levelPlaces(b, T, pairs())!;
    const got = words(levelEnglish(places, b.segments[0], 10, 50, 24));
    expect(got).toContain(all[10]);
    expect(got).toContain(all[50]);
    expect(got.length).toBeLessThanOrEqual(80);
    // However far apart, never past 80 words.
    expect(words(levelEnglish(places, b.segments[0], 0, 79, 24)).length).toBe(80);
  });

  it('starts at the chapter’s first word and ends at its last', () => {
    const b = book();
    const places = levelPlaces(b, T, pairs())!;
    expect(levelEnglish(places, b.segments[0], 0, 0, 24)).toMatch(/^ea eb .* …$/);
    expect(levelEnglish(places, b.segments[1], half - 1, half - 1, 24)).toMatch(new RegExp(`^… .*${all.at(-1)}$`));
  });

  it('leaves a place the Bekker numbers rule out to the numbers', () => {
    // From line 3 of the first column on, the pairs have run 40 words ahead.
    const lost = pairs(4, i => (i >= 16 && i < half ? Math.min(i + 40, half - 1) : i)).filter((p, k, list) => !k || p[4] > list[k - 1][4]);
    const first = all.slice(0, half), second = all.slice(half);
    const ticks: [Tick[], Tick[]] = [[tick(first, 1, 0), tick(first, 5, 32), tick(first, 10, 72)], [tick(second, 1, 0), tick(second, 5, 32)]];
    const at = [book(ticks), book()].map(b => levelEnglish(levelPlaces(b, T, lost)!, b.segments[0], 20, 20, 24));
    expect(at[0]).toBeNull();
    expect(at[1]).not.toBeNull();   // the case is a real one: without numbers the lost pairs would be believed
    // An estimated number has no say.
    const guessed = book(ticks.map(c => c.map(x => ({ ...x, real: false }))) as [Tick[], Tick[]]);
    expect(levelEnglish(levelPlaces(guessed, T, lost)!, guessed.segments[0], 20, 20, 24)).not.toBeNull();
  });

  it('gives no answer in a wide gap between pairs', () => {
    const b = book();
    const gappy = pairs().filter(p => p[0] === '2a' || Number(p[1]) < 2);
    const places = levelPlaces(b, T, gappy)!;
    expect(levelEnglish(places, b.segments[0], 40, 40, 24)).toBeNull();
    expect(levelEnglish(places, b.segments[1], 40, 40, 24)).not.toBeNull();
  });

  it('gives no answer where the primary prints a column’s lines out of order, and does for the others', () => {
    const b = book();
    (b.segments[0].english as { moved?: unknown }).moved = [{ from: 3, to: 5, before: 1 }];
    expect(levelEnglish(levelPlaces(b, PRIMARY, pairs())!, b.segments[0], 20, 20, 24)).toBeNull();
    expect(levelEnglish(levelPlaces(b, PRIMARY, pairs())!, b.segments[1], 20, 20, 24)).not.toBeNull();
    expect(levelEnglish(levelPlaces(b, T, pairs())!, b.segments[0], 20, 20, 24)).not.toBeNull();
  });
});

describe('levelLine', () => {
  const lineOf = (i: number) => Math.floor((i % half) / PER_LINE) + 1;
  it('finds the Greek line of an English word, in either slot and column', () => {
    const b = book();
    for (const t of [T, PRIMARY]) {
      const places = levelPlaces(b, t, pairs())!;
      for (const i of [0, 7, 8, 41, half - 1]) {
        expect(levelLine(places, b.segments[0], i)?.n).toBe(lineOf(i));
        expect(levelLine(places, b.segments[1], i)?.n).toBe(lineOf(i));
      }
    }
  });

  it('stays in the word’s own column where its Greek stands in the next', () => {
    // The first column's last English words render the second column's first Greek.
    const late = pairs(4, i => i - (i >= half ? 12 : 0)).filter((p, k, list) => !k || p[4] > list[k - 1][4]);
    const b = book();
    expect(levelLine(levelPlaces(b, T, late)!, b.segments[0], half - 2)?.n).toBe(LINES);
  });

  it('counts words past a footnote as the index does', () => {
    const b = book();
    const piece = b.segments[0].ross![0];
    piece.text = piece.text.replace(' ', '[^1] ');
    expect(levelLine(levelPlaces(b, T, pairs())!, b.segments[0], 41)?.n).toBe(lineOf(41));
  });

  it('gives no answer in a gap, past the text, in a column out of order, or where the numbers rule it out', () => {
    const b = book();
    const places = levelPlaces(b, T, pairs())!;
    expect(levelLine(places, b.segments[0], 999)).toBeNull();
    expect(levelLine(levelPlaces(b, T, pairs().filter(p => p[0] === '2a' || Number(p[1]) < 2))!, b.segments[0], 40)).toBeNull();
    (b.segments[0].english as { moved?: unknown }).moved = [{ from: 3, to: 5, before: 1 }];
    expect(levelLine(levelPlaces(b, PRIMARY, pairs())!, b.segments[0], 20)).toBeNull();
    const lost = pairs(4, i => (i >= 16 && i < half ? Math.min(i + 40, half - 1) : i)).filter((p, k, list) => !k || p[4] > list[k - 1][4]);
    const first = all.slice(0, half);
    const marked = book([[tick(first, 1, 0), tick(first, 5, 32), tick(first, 10, 72)], []]);
    expect(levelLine(levelPlaces(marked, T, lost)!, marked.segments[0], 60)).toBeNull();
    const bare = book();
    expect(levelLine(levelPlaces(bare, T, lost)!, bare.segments[0], 60)).not.toBeNull();
  });
});

describe('levelPlaces', () => {
  it('is null without pairs, for another text’s pairs, and in a book cut by turns', () => {
    const b = book();
    expect(levelPlaces(b, T, undefined)).toBeNull();
    expect(levelPlaces(b, T, [])).toBeNull();
    expect(levelPlaces(b, T, pairs().map(p => [...p.slice(0, 5), 'other'] as unknown as LevelAnchor))).toBeNull();
    expect(levelPlaces({ ...b, turnFlow: { leadE: null, turns: [] } }, T, pairs())).toBeNull();
  });

  it('opens a chapter at the first line past a number the column lacks', () => {
    const b = book();
    b.segments[0].greek = b.segments[0].greek.filter(l => l.n !== 1);
    expect(levelPlaces(b, T, pairs())!.chapters[0].from).toBe(0);
  });

  it('reads each translation’s pairs by its slot', () => {
    const a = pairs();
    const data = { v: 1 as const, t: { secondary: { src: 'opus' as const, a }, 'overlay:peters': { src: 'opus' as const, a } } };
    expect(levelPairs(data, T)).toBe(a);
    expect(levelPairs(data, { id: 'peters', slot: 'overlay' })).toBe(a);
    expect(levelPairs(data, PRIMARY)).toBeUndefined();
    expect(levelPairs(null, T)).toBeUndefined();
  });
});
