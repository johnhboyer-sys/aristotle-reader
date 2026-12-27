// A line number that stands twice in a column. Ross's Physics moves lines: 227a runs 7-10, 1-6, 10-33, so two lines
// are 227a10, and the English of the first is printed in 226b. The second carries `again`, and is told from the first
// by it everywhere a line is found, paired, linked or drawn; both are cited 227a10.
import { render } from '@testing-library/svelte';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { afterEach, describe, expect, it, vi } from 'vitest';
import Reader from '../components/Reader.svelte';
import Search from '../components/Search.svelte';
import { citeLabelOf } from '../lib/citation';
import { anchorCite, citeOfId, lineAnchor, nearestLineAnchor, parseBekker, type BookData, type GreekLine, type Segment } from '../lib/data';
import { lineTokens, standingOfPosition } from '../lib/greek-lines';
import { tailChapter } from '../lib/moved-lines';
import { pairContext, pairEnglishWindow, pairGreekWindow, pairUnits, printedAt, unitAtEnglish, unitAtGreek } from '../lib/paired-hit';
import { resumePassage } from '../lib/resume-passage';
import { countRows, encodeRowBook } from '../lib/row-table';
import { englishWords, offsetRef, type Offsets, type SearchResult } from '../lib/search';
import { getWork } from '../lib/works';

vi.mock('../lib/search', async original => ({
  ...await original<typeof import('../lib/search')>(),
  search: vi.fn(), loadOffsets: vi.fn(),
  greekHitForms: vi.fn(async () => ({ byResult: new Map(), headwords: new Map(), failedWorks: [] })),
}));
vi.mock('../lib/data', async original => ({
  ...await original<typeof import('../lib/data')>(),
  fetchBook: vi.fn(), fetchChapters: vi.fn(),
  fetchQuotations: vi.fn(async () => []), fetchFigures: vi.fn(async () => ({})), fetchSidenotes: vi.fn(async () => ({})),
}));
afterEach(() => { vi.clearAllMocks(); window.history.replaceState(null, '', '/'); });

const hardie = { id: 'hardie', slot: 'english' as const, short: 'Hardie & Gaye', name: 'Hardie & Gaye' };
const refs = [hardie] as never;

// One word a line: "a10" is the first 227a10's, "a10x" the second's. The English says the same word.
const greek = (col: string, ns: number[]): GreekLine[] => {
  const seen = new Map<number, number>();
  return ns.map(n => {
    const again = (seen.get(n) ?? 0) + 1;
    seen.set(n, again);
    const t = `γ${col.slice(-1)}${n}${'χ'.repeat(again - 1)}`;
    return { n, ...(again > 1 ? { again } : {}), text: `${t}.`, tokens: [{ t, o: 0, k: t }] };
  });
};
const range = (a: number, b: number) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
const seg = (col: string, ns: number[], words: string[], ticks: { n: number; at: string; column?: string }[], more: object = {}): Segment => {
  const text = words.map(w => `${w}.`).join(' ');
  return { id: `5:${col}`, column: col, greek: greek(col, ns), english: { text, notes: [], markers: [], ...more,
    bekker: ticks.map(({ at, ...t }) => ({ ...t, real: true, offset: text.indexOf(`${at}.`) })) } } as Segment;
};
const b226 = seg('226b', [...range(1, 23), 26, 27, 23, 24, 25, ...range(27, 35)],
  [...range(1, 23).map(n => `b${n}`), 'b23x', 'b24', 'b25', 'b26', 'b27', 'b27x', ...range(28, 31).map(n => `b${n}`),
    'a7', 'a8', 'a9', 'a10', ...range(32, 35).map(n => `b${n}`)],
  [...[1, 5, 10, 15, 20, 25, 30].map(n => ({ n, at: `b${n}` })), { n: 7, at: 'a7', column: '227a' }, { n: 35, at: 'b35' }],
  { moved: [{ from: 7, to: 9, before: 32, column: '227a' }] });
const a227 = seg('227a', [...range(7, 10), ...range(1, 6), ...range(10, 33)],
  [...range(1, 6).map(n => `a${n}`), 'a10x', ...range(11, 33).map(n => `a${n}`)],
  [{ n: 1, at: 'a1' }, { n: 5, at: 'a5' }, { n: 10, at: 'a10x' }, ...[15, 20, 25, 30].map(n => ({ n, at: `a${n}` }))],
  { moved: [], away: [{ from: 7, to: 9, column: '226b' }] });
const book: BookData = { book: 5, segments: [b226, a227] };
const ix = pairUnits(book, refs);
// The line's place in the column is its word's, there being one to a line.
const places = (s: Segment, n: number) => s.greek.flatMap((l, i) => (l.n === n ? [i] : []));

describe('the address of a line that stands twice', () => {
  it('keeps the plain one for the first, and gives the second its own', () => {
    const ids = a227.greek.map(l => lineAnchor('227a', l.n, l.sub, l.again));
    expect(new Set(ids).size).toBe(ids.length);
    expect(places(a227, 10).map(i => ids[i])).toEqual(['L227a-10', 'L227a-10~2']);
  });
  it('reads it back, and cites both 227a10', () => {
    expect(parseBekker('227a10')).toEqual({ column: '227a', line: 10 });
    expect(parseBekker('227a10~2')).toEqual({ column: '227a', line: 10, again: 2 });
    expect(citeOfId('L227a-10')).toBe('227a10');
    expect(citeOfId('L227a-10~2')).toBe('227a10~2');
    expect(citeOfId('L227a-10~2-c')).toBeNull();
    for (const id of ['L227a-10', 'L227a-10~2', 'L227a-10~2-c']) expect(anchorCite(id)).toBe('227a10');
    expect(citeLabelOf(getWork('Phys'), '227a10~2')).toBe('227a10');
    expect(citeLabelOf(getWork('Phys'), '775a11a')).toBe('775a11a');
  });
  it('sends an old link, and one to a line that is not there, to the first', () => {
    const ids = a227.greek.map(l => lineAnchor('227a', l.n, l.sub, l.again)).reverse();
    expect(nearestLineAnchor(ids, '227a', 10)).toBe('L227a-10');
  });
  it('is found from a place in the whole work', () => {
    const offsets = { token_count: 34, seg_base_offset: [0], book_bounds: [],
      segments: [{ book: 5, column: '227a', line_runs: a227.greek.map(l => [l.n, 1]) }] } as unknown as Offsets;
    const [first, second] = places(a227, 10);
    expect(offsetRef(offsets, first)?.again).toBeUndefined();
    expect(offsetRef(offsets, second)).toMatchObject({ line: 10, again: 2 });
    expect(offsetRef(offsets, second + 1)?.again).toBeUndefined();
  });
});

describe.each([['226b', b226, 23], ['226b', b226, 27], ['227a', a227, 10]] as const)('%s%# in the results', (_c, s, n) => {
  const [first, second] = places(s, n);
  const word = (i: number) => s.greek[i].text.replace('.', '').replace('γ', '').replace('χ', 'x');
  it('shows each line itself, among its own neighbours', () => {
    for (const i of [first, second]) {
      const unit = unitAtGreek(ix, s, i);
      expect(unit.greek.map(l => l.text)).toContain(s.greek[i].text);
      expect(standingOfPosition(s, i)).toBe(i === first ? 1 : 2);
      const window = (context: '1' | '3') => pairGreekWindow(s, pairContext(ix, s, unit, context), n, context, undefined, undefined, standingOfPosition(s, i)).greek.map(l => l.text);
      expect(window('1')).toEqual([s.greek[i].text]);
      expect(window('3')).toEqual(s.greek.slice(i - 1, i + 2).map(l => l.text));
      expect(lineTokens(s).get(`${n}${i === first ? '' : '~2'}`)).toEqual([i, i + 1]);
    }
  });
  it('pairs each with its own English', () => {
    for (const i of [first, second]) {
      const at = printedAt(book.segments, s, hardie, n, s.greek[i].again);
      const unit = unitAtGreek(ix, s, i);
      expect(unit.english.hardie).toContain(`${word(i)}.`);
      expect(pairEnglishWindow(at.seg, hardie, unit, at.line, 1)).toContain(`${word(i)}.`);
    }
  });
});

it('puts the English 10 of 227a beside the second line 10, and the one printed in 226b beside the first', () => {
  const [first, second] = places(a227, 10);
  const at = (s: Segment, w: string) => unitAtEnglish(ix, s, hardie, englishWords(s.english!.text).findIndex(x => x.start === s.english!.text.indexOf(`${w}.`)));
  const own = at(a227, 'a10x');
  expect(own).toBe(unitAtGreek(ix, a227, second));
  expect(at(b226, 'a10')).toBe(unitAtGreek(ix, a227, first));
  // Given the number alone, the window opens on the line the unit holds.
  expect(pairGreekWindow(a227, own, 10, '1').greek.map(l => l.text)).toEqual([a227.greek[second].text]);
});

it('counts the rows as the page lays them out, line for line', () => {
  const table = encodeRowBook(book, refs);
  expect(table.s[1].a).toEqual({ [places(a227, 10)[1]]: 2 });
  const hit = (pos: number): SearchResult => ({ work: 'Phys', meta: { id: a227.id, book: 5, column: '227a' }, grkMatch: true, engMatch: false, grkPositions: [pos] });
  const ch = { key: 'Phys:5:3', work: 'Phys', book: 5, chapter: '3', order: 2, pos: [0, 5, 2] as [number, number, number] };
  const count = (...pos: number[]) => countRows([{ ...hit(pos[0]), grkPositions: pos }], table, { context: '3', places: { grk: () => ch, eng: () => ch, named: () => ch },
    translations: refs, chapterSection: false, lookup: () => ({ chapter: '3' }), engUnits: [], engPhrase: false });
  const [first, second] = places(a227, 10);
  expect(count(first, second)).toBe(2);          // seven lines apart: two passages
  expect(count(second, second + 1)).toBe(1);     // the next line: one
});

it('comes back to the line that was left', () => {
  const [first, second] = places(a227, 10);
  const work = { translations: [hardie], defaultTranslation: 'hardie' } as never;
  expect(resumePassage(book, work, '227a10')).toMatchObject({ greek: a227.greek[first].text, english: 'a10.' });
  expect(resumePassage(book, work, '227a10~2')).toMatchObject({ greek: a227.greek[second].text, english: 'a10x.' });
});

it('gives every line of the reader page an id of its own, and shows no mark', async () => {
  window.history.replaceState(null, '', '/Phys/book/5?view=both');
  const { container } = render(Reader, { props: { work: 'Phys', bookNum: 5, bookData: book, b: true } as never });
  const ids = [...container.querySelectorAll('.greek-line[id]')].map(el => el.id);
  expect(ids.length).toBe(b226.greek.length + a227.greek.length);
  expect(new Set(ids).size).toBe(ids.length);
  expect(container.querySelector('[id="L227a-10~2"]')).toHaveTextContent('γa10χ');
  expect(container.querySelector('#L227a-10')).toHaveTextContent('γa10.');
  expect(container.textContent).not.toContain('~');
});

it('links a hit in the second to the second, cited 227a10', async () => {
  const { fetchBook, fetchChapters } = await import('../lib/data');
  const { search, loadOffsets } = await import('../lib/search');
  vi.mocked(fetchBook).mockResolvedValue(book);
  vi.mocked(fetchChapters).mockResolvedValue({ 5: [{ column: '226b', chapter: '3', line: '1', bekker: '226b1' }] });
  vi.mocked(loadOffsets).mockResolvedValue({ token_count: 70, seg_base_offset: [0, b226.greek.length], book_bounds: [{ book: 5, start: 0 }],
    segments: book.segments.map(s => ({ book: 5, column: s.column, line_runs: s.greek.map(l => [l.n, 1]) })) } as unknown as Offsets);
  const [first, second] = places(a227, 10);
  for (const [pos, loc] of [[first, '227a:10'], [second, '227a:10~2']] as const) {
    vi.mocked(search).mockResolvedValue({ results: [{ work: 'Phys', meta: { id: a227.id, book: 5, column: '227a' }, grkMatch: true, engMatch: false, grkPositions: [pos] }], failedWorks: [] });
    window.history.replaceState(null, '', '/search?g=γ&w=Phys&ctx=1');
    const { container, unmount } = render(Search);
    await vi.waitFor(() => expect(container.querySelector('.inst-ref')).not.toBeNull());
    const ref = container.querySelector('.inst-ref')!;
    expect(ref).toHaveTextContent(/^227a10$/);
    expect(new URL(ref.getAttribute('href')!, location.origin).searchParams.get('loc')).toBe(loc);
    expect(container.querySelector('.inst-snippet.greek mark')).toHaveTextContent(a227.greek[pos].tokens[0].t);
    expect(container.querySelector('.inst-pair-text')).toHaveTextContent(pos === first ? 'a10.' : 'a10x.');
    unmount();
  }
});

it('names the chapter of a line that follows its opening with a lower number', () => {
  const chapters = [{ chapter: '1', column: '241b', line: '34' }, { chapter: '2', column: '243a', line: '32', back: { column: '243a', from: 11, to: 20 } }];
  const of = (n: number) => tailChapter(chapters, '243a', n)?.chapter;
  expect([10, 11, 20, 21, 30, 32].map(of)).toEqual([undefined, '2', '2', undefined, undefined, undefined]);
});

// The real books, where the corpus is built (s1-corpus-check's marker).
const DIST = resolve(process.cwd(), '../build/dist');
const built = existsSync(`${DIST}/Phys/book-05.json`);
const real = (work: string, n: number): BookData => JSON.parse(readFileSync(`${DIST}/${work}/book-0${n}.json`, 'utf8'));
describe.skipIf(!built)('the real Physics (needs the built corpus)', () => {
  it.each([
    [3, '205a', 25, 'καθάπερ εἴρηται', 'none of the physicists', 'διὰ τοῦτ', 'none of the physicists'],
    [5, '226b', 23, 'ἅπτεσθαι δὲ ὧν', 'in contact', 'μεταξὺ δὲ εἰς ὃ', 'That which a changing thing'],
    [5, '226b', 27, 'μεταβολῆς τὸ ἐναντίον', 'at least three things', 'συνεχῶς δὲ κινεῖται', 'moved continuously'],
    [5, '227a', 10, 'ἐν τοῖς ἐναντίοις ἔσται', 'pair of contraries', 'τὸ δὲ συνεχὲς', "The 'continuous'"],
  ] as const)('book %i, %s%i: each line its own words', (n, col, line, greek1, english1, greek2, english2) => {
    const b = real('Phys', n), pairs = pairUnits(b, refs), s = b.segments.find(x => x.column === col)!;
    const at = places(s, line);
    expect(at).toHaveLength(2);
    at.forEach((i, k) => {
      const pos = s.greek.slice(0, i).reduce((sum, l) => sum + l.tokens.length, 0);
      const unit = unitAtGreek(pairs, s, pos);
      const window = pairGreekWindow(s, unit, line, '1', undefined, undefined, standingOfPosition(s, pos));
      expect(window.greek.map(l => l.text).join()).toContain([greek1, greek2][k]);
      expect(unit.english.hardie).toContain([english1, english2][k]);
    });
  });
});
