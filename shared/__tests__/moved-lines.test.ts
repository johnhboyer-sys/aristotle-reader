import { describe, expect, it } from 'vitest';
import type { BookData, GreekLine, Segment } from '../lib/data';
import { englishPlace } from '../lib/english-hit';
import { englishWordLines } from '../lib/english-place';
import { buildAnchors } from '../lib/level-columns';
import { lineIndex, printedOrder, tailChapter } from '../lib/moved-lines';
import { bekkerEnglish, pairContext, pairEnglishWindow, pairGreekWindow, pairUnits, unitAtEnglish, unitAtGreek } from '../lib/paired-hit';
import { resumePassage } from '../lib/resume-passage';
import { rowGroups } from '../lib/row-groups';
import { encodeRowBook } from '../lib/row-table';

// The two moved places of Ross's Metaphysics, one word to a line in each
// language: Greek line 7 is "γ07" and its English is "w07.", so where a word
// is put can be read off the word.
const pad = (n: number) => String(n).padStart(2, '0');
const range = (a: number, b: number) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
const line = (n: number): GreekLine => ({ n, text: `γ${pad(n)}.`, tokens: [{ t: `γ${pad(n)}`, o: 0, k: `g${n}` }] });
const seg = (id: string, column: string, greek: number[], english: number[], ticks: number[], extra: Partial<Segment> = {},
  moved?: { from: number; to: number; before: number }[]): Segment => {
  const text = english.map(n => `w${pad(n)}.`).join(' ');
  return { id, column, greek: greek.map(line), ...extra, english: { text, notes: [], markers: [], moved,
    bekker: ticks.map(n => ({ n, offset: text.indexOf(`w${pad(n)}`), real: true })) } };
};

// 1029b: the Greek and the English both run 3-12, 1, 2, 13. VII.4 opens at 1.
const order1029b = [...range(3, 12), 1, 2, ...range(13, 34)];
const a = seg('7:1029a', '1029a', range(1, 34), range(1, 34), [1, 5, 10, 15, 20, 25, 30]);
const b = seg('7:1029b', '1029b', order1029b, order1029b, [3, 5, 10, 1, 15, 20, 25, 30],
  { chapterStarts: [{ chapter: '4', beforeLine: 1, wordIndex: 0, engOffset: 50, bekker: '1029b1–1030b13' }] },
  [{ from: 3, to: 12, before: 1 }]);
// 1070a: the Greek runs straight on; the English puts 20 before 12.
const order1070a = [...range(1, 11), 20, ...range(12, 19), ...range(21, 36)];
const c = seg('12:1070a', '1070a', range(1, 36), order1070a, [1, 5, 10, 20, 15, 25, 30, 35], {},
  [{ from: 20, to: 20, before: 12 }]);
// Only the Greek is out of order: 7-12 stand first, the English runs 1-12.
const g = seg('3:205a', '205a', [...range(7, 12), ...range(1, 6)], range(1, 12), [1, 5, 10], {}, []);
const ross = { id: 'ross', slot: 'english' as const };
const work = { defaultTranslation: 'ross', translations: [{ ...ross, name: 'Ross', short: 'Ross' }] } as Parameters<typeof resumePassage>[1];
const book = (...segments: Segment[]) => ({ book: 7, segments }) as BookData;
const wordsOf = (s: Segment) => s.english!.text.match(/w\d\d/g)!.map(w => Number(w.slice(1)));

describe('the order a translation prints its lines in', () => {
  it('follows the declaration, and is null where nothing is moved', () => {
    expect(printedOrder(b)).toEqual(order1029b);
    expect(printedOrder(c)).toEqual(order1070a);
    expect(printedOrder(a)).toBeNull();
  });

  it('finds a line where the Greek has it, else the first past it', () => {
    expect(lineIndex(b.greek, 1)).toBe(10);
    expect(lineIndex(b.greek, 3)).toBe(0);
    expect(lineIndex([{ n: 1 }, { n: 4 }], 2)).toBe(1);
    expect(lineIndex([{ n: 1 }], 9)).toBe(1);
  });
});

describe.each([['1029b', b], ['1070a', c], ['Greek moved', g]] as const)('%s', (_name, s) => {
  it('places every English word on its own line', () => {
    // Past the last tick there is nothing to count towards, so the words there
    // read as its line, moved lines or none.
    const last = s.english!.bekker!.at(-1)!.n;
    const want = wordsOf(s).map(n => Math.min(n, last));
    expect(englishWordLines(s, ross)).toEqual(want);
    wordsOf(s).forEach((n, i) => {
      expect(englishPlace(s, ross, [i], [`w${pad(n)}`], false)?.line).toBe(want[i]);
    });
  });

  it('pairs each language with a passage that holds the other', () => {
    const ix = pairUnits(book(s), [ross]);
    s.greek.forEach((l, pos) => {
      const unit = unitAtGreek(ix, s, pos);
      expect(unit.greek.map(g => g.n)).toContain(l.n);
      expect(unit.english.ross).toContain(`w${pad(l.n)}`);
      expect(bekkerEnglish(s, ross, l.n, l.n + 1)).toContain(`w${pad(l.n)}`);
      expect(pairEnglishWindow(s, ross, unit, l.n, 1)).toContain(`w${pad(l.n)}`);
      expect(pairGreekWindow(s, unit, l.n, '1').greek.map(g => g.n)).toEqual([l.n]);
      const wide = pairContext(ix, s, unit, '3');
      expect(wide.greek.length).toBeGreaterThan(unit.greek.length);
      expect(wide.english.ross).toContain(unit.english.ross);
      expect(pairContext(ix, s, unit, 's').english.ross).toBe(s.english!.text);
    });
    wordsOf(s).forEach((n, i) => expect(unitAtEnglish(ix, s, ross, i).greek.map(g => g.n)).toContain(n));
  });

  it('makes no unit whose Greek skips a line, and none twice', () => {
    const units = pairUnits(book(s), [ross]).units;
    const at = units.map(u => u.greek.map(g => s.greek.findIndex(l => l.n === g.n)));
    for (const run of at) run.forEach((i, k) => { if (k) expect(i).toBe(run[k - 1] + 1); });
    expect(at.flat().sort((x, y) => x - y)).toEqual(s.greek.map((_, i) => i));
    units.forEach((u, k) => expect(u.first).toBe(at[k][0]));   // one word to a line
  });

  it('encodes its search rows', () => {
    expect(() => encodeRowBook(book(s), [{ ...ross, name: 'Ross', short: 'Ross' }] as never)).not.toThrow();
  });

  it('resumes a saved place on the line\'s own words', () => {
    for (const l of s.greek) {
      const saved = resumePassage(book(s), work, `${s.column}${l.n}`)!;
      expect(saved.greek).toBe(`γ${pad(l.n)}.`);
      expect(saved.english).toBe(`w${pad(l.n)}.`);
    }
  });
});

describe('chapters at a moved run', () => {
  it('gives VII.3 the lines before 1029b1, on the row of the column before', () => {
    const withStart = { ...a, chapterStarts: [{ chapter: '3', beforeLine: 1, wordIndex: 0, engOffset: 0, bekker: '' }] };
    const rows = rowGroups([withStart, b], ['ross'], [ross]);
    expect(rows.map(g => g.map(r => `${r.column}/${r.chapter}`))).toEqual([['1029a/3', '1029b/3'], ['1029b/4']]);
  });

  const chapters = { 7: [
    { chapter: '3', column: '1028b', line: '33', bekker: '1028b33–1029b12', tail: { column: '1029b', from: 3, to: 12 } },
    { chapter: '4', column: '1029b', line: '1', bekker: '1029b1–1030b13' }] };
  it('names the chapter of a line past the next one\'s first', () => {
    const of = (n: number) => tailChapter(chapters[7], '1029b', n)?.chapter;
    expect([1, 2, 3, 5, 12, 13].map(of)).toEqual([undefined, undefined, '3', '3', '3', undefined]);
    expect(tailChapter(chapters[7], '1029a', 5)).toBeUndefined();
  });
});

it('levels the columns on the numbers that rise in both, and lets the moved one go', () => {
  // [English place, Greek place] of 10, 20, 15 and 25
  expect(buildAnchors([[100, 100], [120, 200], [150, 150], [250, 250]], 400, 400))
    .toEqual([[0, 0], [100, 100], [150, 150], [250, 250], [400, 400]]);
});
