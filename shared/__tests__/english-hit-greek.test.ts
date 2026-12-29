// The Greek beside an English hit is the shown translator's own: two of them can put one word on different lines
// (Prior Analytics 68a: "syllogisms" is level with the second line 16 in Jenkinson, with line 11 in Owen). Its link
// goes to the line the passage stands on, and no fault in the level-column pairs costs a reader the results.
import { fireEvent, render } from '@testing-library/svelte';
import { afterEach, describe, expect, it, vi } from 'vitest';
import Search from '../components/Search.svelte';
import type { BookData, GreekLine, LevelData } from '../lib/data';
import { levelLine, levelPairs, levelPlaces } from '../lib/level-window';
import type { Offsets, SearchResult } from '../lib/search';

vi.mock('../lib/search', async original => ({
  ...await original<typeof import('../lib/search')>(),
  search: vi.fn(), loadOffsets: vi.fn(),
  greekHitForms: vi.fn(async () => ({ byResult: new Map(), headwords: new Map(), failedWorks: [] })),
  speakerRoster: vi.fn(async () => []),
}));
vi.mock('../lib/data', async original => ({
  ...await original<typeof import('../lib/data')>(),
  fetchBook: vi.fn(), fetchChapters: vi.fn(), fetchLevel: vi.fn(),
}));
vi.mock('../lib/level-window', async original => {
  const real = await original<typeof import('../lib/level-window')>();
  return { ...real, levelLine: vi.fn(real.levelLine), levelPlaces: vi.fn(real.levelPlaces), levelEnglish: vi.fn(real.levelEnglish) };
});
afterEach(() => { vi.restoreAllMocks(); window.history.replaceState(null, '', '/'); document.body.replaceChildren(); });

// Lines 15, 16, 9, 10, 16 again, 17, 18, 19; four words a line, each line its own letter.
const LINES: [number, number?][] = [[15], [16], [9], [10], [16, 2], [17], [18], [19]];
const greek: GreekLine[] = LINES.map(([n, again], i) => {
  const w = 'αβγδεζηθ'[i].repeat(3);
  return { n, ...(again ? { again } : {}), text: Array(4).fill(w).join(' '), tokens: [0, 1, 2, 3].map(k => ({ t: w, o: k * 4, k: w })) };
});
// Each line's four words in the English; `mark` stands where a translator has it.
const NUMBERS = ['aa', 'bb', 'cc', 'dd', 'ee', 'ff', 'gg', 'hh'];
const english = (at: number, mark = 'xy') => {
  const words = NUMBERS.flatMap(w => Array<string>(4).fill(w));
  words[at] = mark;
  const text = words.join(' ');
  return { text, bekker: [{ n: 15, offset: 0, real: true }, { n: 19, offset: words.slice(0, 28).join(' ').length + 1, real: true }] };
};
const makeBook = (first: number, second: number): BookData => ({ book: 2, segments: [{ id: '2:68a', column: '68a', greek,
  chapterStarts: [{ chapter: '22', beforeLine: 15, wordIndex: 0, engOffset: 0, bekker: '68a15' }],
  english: { ...english(first), notes: [], markers: [] }, ross: [{ chapter: '22', cont: false, ...english(second) }] }] } as BookData);
const offsets = { token_count: 32, seg_base_offset: [0], book_bounds: [{ book: 2, start: 0 }],
  segments: [{ book: 2, column: '68a', line_runs: greek.map(l => [l.n, 4]) }] } as unknown as Offsets;

async function open(o: { first: number; second: number; only?: 'jenkinson' | 'owen'; greekHit?: number; more?: number; params?: string; work?: string; level?: unknown }) {
  const { fetchBook, fetchChapters, fetchLevel } = await import('../lib/data');
  const { search, loadOffsets } = await import('../lib/search');
  const work = o.work ?? 'APr';
  vi.mocked(fetchBook).mockResolvedValue(makeBook(o.first, o.second));
  vi.mocked(fetchChapters).mockResolvedValue({ 2: [{ chapter: '22', column: '68a', line: '15', bekker: '68a15' }] });
  vi.mocked(fetchLevel).mockResolvedValue((o.level ?? null) as LevelData | null);
  vi.mocked(loadOffsets).mockResolvedValue(offsets);
  const names = work === 'Isa' ? ['owen', 'barnes'] : ['jenkinson', 'owen'];
  const engHits = [{ translation: names[0], positions: [o.first] }, { translation: names[1], positions: [o.second] }].filter(h => !o.only || h.translation === o.only);
  const row = (id: string, more: object): SearchResult => ({ work, meta: { id, book: 2, column: '68a' }, grkMatch: false, engMatch: true, grkPositions: [], engHits, ...more }) as SearchResult;
  vi.mocked(search).mockResolvedValue({ results: [row('2:68a', o.greekHit === undefined ? {} : { grkMatch: true, grkPositions: [o.greekHit] })], failedWorks: [] });
  window.history.replaceState(null, '', `/search?${o.greekHit === undefined ? '' : 'g=ααα&'}e=xy&w=${work}&ctx=1${o.params ?? ''}`);
  const { container } = render(Search);
  await vi.waitFor(() => expect(container.querySelector('li.instance')).not.toBeNull());
  const li = () => container.querySelector('li.instance')!;
  return {
    container,
    greek: () => li().querySelector('.inst-pair[lang="grc"]')?.textContent?.replace(/[…\s]+/g, ' ').trim(),
    loc: () => new URL(li().querySelector('.inst-ref')!.getAttribute('href')!, location.origin).searchParams.get('loc'),
    cite: () => li().querySelector('.inst-ref')!.textContent,
    on: () => li().querySelector('.tr-names [aria-pressed="true"]')?.textContent,
    names: () => [...li().querySelectorAll<HTMLButtonElement>('.tr-names button')],
  };
}
const lineOf = (i: number) => greek[i].text;

describe('the Greek beside an English hit in two translations', () => {
  it('is the shown translator’s, and changes with the name chosen', async () => {
    const p = await open({ first: 17, second: 25 });
    const want: Record<string, string> = { Jenkinson: lineOf(4), Owen: lineOf(6) };
    expect(p.names()).toHaveLength(2);
    for (let k = 0; k < 4; k++) {
      expect(p.greek()).toBe(want[p.on()!]);
      await fireEvent.click(p.names().find(b => b.textContent !== p.on())!);
    }
  });
  it('is what each shows searched alone', async () => {
    for (const [only, line] of [['jenkinson', 4], ['owen', 6]] as const) {
      const p = await open({ first: 17, second: 25, only });
      expect(p.greek()).toBe(lineOf(line));
      document.body.replaceChildren();
    }
  });
  it('is right from the first when the one shown first is not the first made', async () => {
    // Owen alone chosen in the address, as a saved or shared search has it.
    const p = await open({ first: 17, second: 25, params: '&t=owen' });
    expect(p.greek()).toBe(lineOf(6));
  });
  it('is the Greek hit’s own passage where the English hit joins one, whichever name is chosen', async () => {
    const p = await open({ first: 17, second: 25, greekHit: 5 });
    const passage = () => p.container.querySelector('li.instance .inst-snippet.greek')?.textContent;
    const before = passage();
    expect(before).toContain('βββ');
    for (const b of p.names()) { await fireEvent.click(b); expect(passage()).toBe(before); expect(p.greek()).toBeUndefined(); }
  });
});

describe('the link of an English hit', () => {
  it('goes to the second line of a number where the passage stands on it, and is cited the same', async () => {
    // The unit opens on 15 or 16; the book starts here at 16 so that its first line is the one that stands twice.
    const lines = greek.splice(0, 1);
    try {
      const p = await open({ first: 16, second: 3 });
      const want: Record<string, string> = { Jenkinson: '68a:16~2', Owen: '68a:16' };
      const cites = new Set<string | null>();
      for (let k = 0; k < 2; k++) {
        expect(p.loc()).toBe(want[p.on()!]);
        cites.add(p.cite());
        await fireEvent.click(p.names().find(b => b.textContent !== p.on())!);
      }
      expect(cites.size).toBe(1);
      expect([...cites][0]).not.toContain('~');
    } finally { greek.unshift(...lines); }
  });
  it('is as it was where the passage stands on another line than the one the link names', async () => {
    const p = await open({ first: 17, second: 25 });
    expect(p.loc()).toBe('68a:15');
  });
});

describe('a broken file of pairs', () => {
  const good = ['68a', '15', 0, '22', 0, 'aa'];
  const shapes: [string, unknown][] = [
    ['a null entry', { v: 1, t: { english: { src: 'x', a: [null] } } }], ['no slot', { v: 1, t: {} }], ['no t', { v: 1 }], ['a null slot', { v: 1, t: { english: null } }],
    ['a not a list', { v: 1, t: { english: { a: { 0: good } } } }], ['a a string', { v: 1, t: { english: { a: 'pairs' } } }], ['a number', 7], ['a list', []],
    ['short entries', { v: 1, t: { english: { a: [[], ['68a'], ['68a', '15', 0]] } } }],
    ['wrong types', { v: 1, t: { english: { a: [[1, 2, 'x', null, {}, 5], ['68a', '15', -1, '22', 0.5, 'aa'], 'pair', 3, good.map(String)] } } }],
  ];
  it.each(shapes)('%s: is read as no pairs', (_name, data) => {
    const t = { id: 'main', slot: 'english' as const };
    const pairs = levelPairs(data as LevelData, t);
    expect(pairs ?? []).toEqual([]);
    const book = makeBook(17, 25);
    expect(levelLine(levelPlaces(book, t, pairs)!, book.segments[0], 17)).toMatchObject({ n: 16, again: 2 });
  });
  it('keeps the good entries of a list with bad ones', () => {
    expect(levelPairs({ v: 1, t: { english: { a: [null, good, ['68a']] } } } as never, { id: 'main', slot: 'english' })).toEqual([good]);
  });
  it.each(shapes)('%s: the results are drawn', async (_name, level) => {
    const p = await open({ first: 17, second: 25, work: 'Isa', level });
    expect(p.greek()).toBeTruthy();
  });
  it('and a fault in placing a passage leaves it to the old way', async () => {
    const quiet = vi.spyOn(console, 'error').mockImplementation(() => {});
    const fault = () => { throw new Error('no place'); };
    for (const f of [levelLine, levelPlaces]) {
      vi.mocked(f as () => never).mockImplementation(fault);
      const p = await open({ first: 17, second: 25 });
      expect(p.greek()).toBeTruthy();
      document.body.replaceChildren();
      vi.mocked(f as () => never).mockReset();
    }
    expect(quiet).toHaveBeenCalled();
  });
});
