import { describe, expect, it } from 'vitest';
import type { BookData, GreekLine, Segment } from '../lib/data';
import { englishPlace } from '../lib/english-hit';
import { englishWordLines } from '../lib/english-place';
import { buildAnchors } from '../lib/level-columns';
import { FOREIGN, lineIndex, printedOrder, runTick, tailChapter } from '../lib/moved-lines';
import { bekkerEnglish, pairContext, pairEnglishWindow, pairGreekWindow, pairUnits, printedAt, sectionEnglish, sectionSpans, unitAtEnglish, unitAtGreek } from '../lib/paired-hit';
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

// Lines printed in another column: Fyfe's Poetics has 1456a7-10 before 1455b33,
// and Jowett's Politics 1315a1 before 1314b40. The words carry their column's
// letter here ("b30.", "a07.") for the two columns share their numbers.
describe.each([
  ['Poetics 1456a7-10', '1455b', '1456a', 34, 38, { from: 7, to: 10, before: 33 }, [25, 30], [1, 5, 15, 20], 10],
  ['Politics 1315a1', '1314b', '1315a', 40, 41, { from: 1, to: 1, before: 40 }, [30, 35, 40], [5, 10, 15], 1],
] as const)('%s', (_name, hostCol, homeCol, hostEnd, homeEnd, run, hostTicks, homeTicks, moved) => {
  const word = (col: string, n: number) => `${col.slice(-1)}${pad(n)}`;
  const greekOf = (col: string, to: number) => range(1, to).map(n => ({ n, text: `γ${word(col, n)}.`, tokens: [{ t: `γ${word(col, n)}`, o: 0, k: 'g' }] }));
  const make = (col: string, end: number, english: string[], ticks: { n: number; column?: string }[], more: object): Segment => {
    const text = english.map(w => `${w}.`).join(' ');
    return { id: `1:${col}`, column: col, greek: greekOf(col, end), english: { text, notes: [], markers: [], ...more,
      bekker: ticks.map(t => ({ ...t, real: true, offset: text.indexOf(word(t.column ?? col, t.n)) })).sort((x, y) => x.offset - y.offset) } };
  };
  const strays = range(run.from, run.to).map(n => word(homeCol, n));
  const host = make(hostCol, hostEnd, [...range(1, run.before - 1).map(n => word(hostCol, n)), ...strays, ...range(run.before, hostEnd).map(n => word(hostCol, n))],
    [{ n: 1 }, ...hostTicks.map(n => ({ n })), { n: moved, column: homeCol }], { moved: [{ ...run, column: homeCol }] });
  const home = make(homeCol, homeEnd, range(1, homeEnd).filter(n => n < run.from || n > run.to).map(n => word(homeCol, n)),
    homeTicks.map(n => ({ n })), { moved: [], away: [{ from: run.from, to: run.to, column: hostCol }] });
  const both = book(host, home);
  const ix = pairUnits(both, [ross]);

  it('orders both columns, each number once', () => {
    const foreign = range(run.from, run.to).map(n => FOREIGN + n);
    expect(printedOrder(host)).toEqual([...range(1, run.before - 1), ...foreign, ...range(run.before, hostEnd)]);
    expect(printedOrder(home)).toEqual(range(1, homeEnd).filter(n => n < run.from || n > run.to));
  });

  it('pairs every Greek line with its English, wherever that is printed', () => {
    for (const s of [host, home]) s.greek.forEach((l, pos) => {
      const unit = unitAtGreek(ix, s, pos);
      expect(unit.section).toBe(s.column);
      expect(unit.greek.map(g => g.n)).toContain(l.n);
      for (const u of [unit, pairContext(ix, s, unit, '3'), pairContext(ix, s, unit, 's')]) expect(u.english.ross).toContain(word(s.column, l.n));
      expect(pairEnglishWindow(s, ross, unit, l.n, 1)).toContain(word(s.column, l.n));
    });
  });

  it('gives a whole section all its English, a line printed elsewhere after its own text', () => {
    const text = sectionEnglish(ix, home, ross);
    for (const l of home.greek) expect(text.split(word(homeCol, l.n))).toHaveLength(2);
    expect(text.startsWith(`${home.english!.text} … `)).toBe(true);
    expect(sectionEnglish(ix, host, ross)).toBe(host.english!.text);
    for (const s of sectionSpans(both.segments, home)) expect(s.to).toBeGreaterThan(s.from);
  });

  it('takes a borrowed line by whole words, wherever its number stands in one', () => {
    const at = host.english!.bekker!.map(t => t.column || t.n === hostTicks.at(-1) ? { ...t, offset: t.offset + 1 } : t);
    const [, run] = sectionSpans([{ ...host, english: { ...host.english!, bekker: at } }, home], home);
    expect(run.seg.english!.text.slice(run.from, run.to)).toMatch(/^[ab]\d\d\./);
  });

  it('opens the English at the line hit, where its words are many', () => {
    // Every word drawn out to twelve, so that a window cannot hold the unit.
    const long = (s: Segment): Segment => {
      const grow = (t: string) => t.replace(/([ab]\d\d)\./g, '$1 x x x x x x x x x x x.');
      return { ...s, english: { ...s.english!, text: grow(s.english!.text), bekker: s.english!.bekker!.map(t => ({ ...t, offset: grow(s.english!.text.slice(0, t.offset)).length })) } };
    };
    const segs = [long(host), long(home)], lx = pairUnits(book(...segs), [ross]);
    for (const n of [moved, moved + 1]) {
      const pos = home.greek.findIndex(l => l.n === n);
      const at = printedAt(segs, segs[1], ross, n);
      expect(at).toEqual(n === moved ? { seg: segs[0], line: FOREIGN + n } : { seg: segs[1], line: n });
      expect(pairEnglishWindow(at.seg, ross, unitAtGreek(lx, segs[1], pos), at.line, 1)).toContain(word(homeCol, n));
    }
  });

  it('cites a moved English word by the line it translates', () => {
    const words = host.english!.text.match(/[ab]\d\d/g)!;
    for (const stray of strays) {
      const i = words.indexOf(stray);
      expect(englishPlace(host, ross, [i], [stray], false)).toMatchObject({ line: Number(stray.slice(1)), column: homeCol });
      const unit = unitAtEnglish(ix, host, ross, i);
      expect(unit.section).toBe(homeCol);
      expect(unit.greek.map(g => g.n)).toContain(Number(stray.slice(1)));
    }
    const next = unitAtEnglish(ix, host, ross, words.indexOf(word(hostCol, run.before)));
    expect([next.section, next.greek.some(g => g.n === run.before)]).toEqual([hostCol, true]);
  });

  it('encodes its search rows, and resumes on the line\'s own words', () => {
    expect(() => encodeRowBook(both, [{ ...ross, name: 'Ross', short: 'Ross' }] as never)).not.toThrow();
    for (const s of [host, home]) for (const l of s.greek) {
      expect(resumePassage(both, work, `${s.column}${l.n}`)?.english, `${s.column}${l.n}`).toBe(`${word(s.column, l.n)}.`);
    }
  });

  it('goes to the run for a line in it that prints no number, and nowhere for any other line', () => {
    for (const n of range(run.from, run.to)) expect(runTick([host, home], homeCol, n)).toBe(moved);
    for (const [c, n] of [[homeCol, run.to + 1], [hostCol, run.before], [hostCol, run.from]] as const) expect(runTick([host, home], c, n)).toBeNull();
  });
});

it('goes to the number at or before a line moved within its own column', () => {
  expect([3, 4, 7, 12, 1, 13].map(n => runTick([a, b], '1029b', n))).toEqual([3, 3, 5, 10, null, null]);
});
