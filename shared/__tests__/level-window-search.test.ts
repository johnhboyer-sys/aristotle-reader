// What the results page draws beside a hit in either language from the level-column pairs, and without them.
import { render, screen } from '@testing-library/svelte';
import { afterEach, describe, expect, it, vi } from 'vitest';
import Search from '../components/Search.svelte';
import type { BookData, LevelAnchor, LevelData } from '../lib/data';
import type { SearchResult } from '../lib/search';

// Twenty lines of six Greek words. The English lags: its first 100 words are all line 1's, and then every Greek
// word has one of its own, so the numbers at 1 and 20 alone put line 10 far too early.
const { fixture, english } = vi.hoisted(() => {
  const name = (i: number) => 'w' + String(i).replace(/\d/g, d => 'abcdefghij'[+d]);
  const english = [...Array.from({ length: 100 }, () => 'preamble'), ...Array.from({ length: 120 }, (_, i) => name(i))];
  const text = english.join(' ');
  const greek = Array.from({ length: 20 }, (_, l) => {
    const own = Array.from({ length: 6 }, (_, i) => (l === 9 && i === 2 ? 'δ' : 'λ'));
    return { n: l + 1, text: own.join(' '), tokens: own.map((t, i) => ({ t, o: i * 2, k: t })) };
  });
  const bekker = [{ n: 1, offset: 0, real: true }];
  const fixture = {
    book: 1,
    segments: [{
      id: '1:70a', column: '70a', greek,
      english: { text, notes: [], markers: [], bekker },
      chapterStarts: [{ chapter: '1', beforeLine: 1, wordIndex: 0, engOffset: 0, bekker: '' }],
      ross: [{ chapter: '1', text, cont: false, bekker }],
    }],
  } as unknown as BookData;
  return { fixture, english };
});
const HIT = 9 * 6 + 2;
const anchors: LevelAnchor[] = Array.from({ length: 40 }, (_, k) => k * 3)
  .map(i => ['70a', String(Math.floor(i / 6) + 1), i % 6, '1', 100 + i, english[100 + i]]);
const level = (...keys: string[]): LevelData => ({ v: 1, t: Object.fromEntries(keys.map(k => [k, { src: 'opus', a: anchors }])) });

vi.mock('../lib/search', async (importOriginal) => ({
  ...await importOriginal<typeof import('../lib/search')>(),
  search: vi.fn(async () => ({ results: [], failedWorks: [] })),
  searchCombo: vi.fn(async () => ({ results: [], failedWorks: [] })),
  searchPhraseVariants: vi.fn(),
  speakerRoster: vi.fn(async () => []),
}));
vi.mock('../lib/data', async (importOriginal) => ({
  ...await importOriginal<typeof import('../lib/data')>(),
  fetchBook: vi.fn(async () => fixture),
  fetchLevel: vi.fn(async () => null),
  fetchChapters: vi.fn(async () => ({ '1': [{ column: '70a', chapter: '1', line: '1' }] })),
}));
afterEach(() => { vi.clearAllMocks(); window.history.replaceState(null, '', '/'); });

async function draw(url: string, data: LevelData | null | Error, result: Partial<SearchResult> = { grkMatch: true, grkPositions: [HIT] }) {
  const { search } = await import('../lib/search');
  const work = new URL(url, 'http://x').searchParams.get('w')!;
  const { fetchLevel } = await import('../lib/data');
  if (data instanceof Error) vi.mocked(fetchLevel).mockRejectedValue(data);
  else vi.mocked(fetchLevel).mockResolvedValue(data);
  vi.mocked(search).mockResolvedValueOnce({
    results: [{ work, meta: { id: '1:70a', book: 1, column: '70a' }, grkMatch: false, engMatch: false, grkPositions: [], ...result }], failedWorks: [],
  });
  window.history.replaceState(null, '', url);
  const { container } = render(Search);
  await vi.waitFor(() => expect(container.querySelector('li.instance')).not.toBeNull());
  return { row: container.querySelector('li.instance')!, fetchLevel: vi.mocked(fetchLevel) };
}
const G = `/search?g=${encodeURIComponent('δ')}&w=Isa`;
const shown = (row: Element) => row.querySelector('.inst-pair-text')?.textContent ?? '';
const own = english[100 + HIT];

describe('Search.svelte: the English beside a Greek hit', () => {
  it('stands about the hit’s own word where the book has pairs, and marks no English', async () => {
    const { row, fetchLevel } = await draw(G, level('english', 'secondary'));
    expect(fetchLevel).toHaveBeenCalledExactlyOnceWith('Isa', 1);
    expect(shown(row).split(' ')).toContain(own);
    expect(row.querySelector('.inst-pair mark')).toBeNull();
    expect(row.querySelector('.inst-pair [data-a], .inst-pair .wl-w')).toBeNull();
  });

  it('goes by the numbers, as before, where the file is missing, fails, or lacks the translation', async () => {
    const texts: string[] = [];
    for (const data of [null, new Error('offline'), level('third')]) {
      const { row } = await draw(G, data);
      texts.push(shown(row));
      document.body.replaceChildren();
    }
    expect(texts[0]).toMatch(/preamble/);
    expect(texts[0].split(' ')).not.toContain(own);
    expect(new Set(texts).size).toBe(1);
  });

  it.each([['an object', {}], ['a null entry', [null]]])('goes by the numbers where the file’s list is %s', async (_name, a) => {
    const plain = shown((await draw(G, null)).row);
    document.body.replaceChildren();
    const { row } = await draw(G, { v: 1, t: { english: { src: 'opus', a }, secondary: { src: 'opus', a } } } as unknown as LevelData);
    expect(shown(row)).toBe(plain);
  });

  it('asks for no pairs where the numbers are no guess, and counts words between them', async () => {
    // The numbers at 1 and 10 put δ, the third word of line 10, at the third English word after the number.
    const seg = fixture.segments[0];
    const ticks = [{ n: 1, offset: 0, real: true }, { n: 10, offset: english.slice(0, 100 + 54).join(' ').length + 1, real: true }];
    const before = [seg.english!.bekker, seg.ross![0].bekker];
    seg.english!.bekker = seg.ross![0].bekker = ticks;
    try {
      const { row, fetchLevel } = await draw(G.replace('w=Isa', 'w=EN'), level('english'));
      expect(fetchLevel).not.toHaveBeenCalled();
      expect(shown(row).split(' ')).toContain(own);
    } finally { [seg.english!.bekker, seg.ross![0].bekker] = before; }
  });

  it('asks for no pairs for whole sections', async () => {
    const { fetchLevel } = await draw(`${G}&ctx=s`, level('english'));
    expect(fetchLevel).not.toHaveBeenCalled();
    expect(screen.getByRole('status')).toBeTruthy();
  });
});

describe('Search.svelte: the Greek beside an English hit', () => {
  // The English of δ, on line 10; its first letters stand for its place.
  const E = `/search?e=${own}&w=Isa`;
  const hit: Partial<SearchResult> = { engMatch: true, engHits: [{ translation: 'owen', positions: [100 + HIT] }] };
  const greek = (row: Element) => row.querySelector('.inst-pair[lang="grc"]');

  it('stands about the line level with the word, and marks no Greek', async () => {
    const { row, fetchLevel } = await draw(E, level('english'), hit);
    expect(fetchLevel).toHaveBeenCalledExactlyOnceWith('Isa', 1);
    expect(greek(row)?.textContent).toContain('δ');
    expect(greek(row)?.querySelector('mark')).toBeNull();
    // Cited as before: the pairs move the passage, not the reference.
    const ref = row.querySelector('.inst-ref')?.textContent;
    document.body.replaceChildren();
    const plain = await draw(E, null, hit);
    expect(greek(plain.row)?.textContent).toContain('λ');
    expect(greek(plain.row)?.textContent).not.toContain('δ');
    expect(plain.row.querySelector('.inst-ref')?.textContent).toBe(ref);
  });
});
