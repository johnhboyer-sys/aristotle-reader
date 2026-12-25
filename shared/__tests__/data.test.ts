import { afterEach, describe, expect, it, vi } from 'vitest';
import { hitTokens, fetchAnalyses, fetchBekkerIndex, fetchBook, fetchColumns, fetchFootnotes, fetchLemmata, fetchWordLinks, fetchLsjShard, invalidateBookCache, lineAnchor, lineRef, lookupWord, lsjShard, parseBekker, resolveBekker, anchorCite, citeOfId } from '../lib/data';

function mockFetch(map: Record<string, unknown>) {
  vi.spyOn(globalThis, 'fetch').mockImplementation((url) => {
    const key = Object.keys(map).find((part) => String(url).includes(part));
    if (!key) return Promise.resolve({ ok: false, status: 404, json: async () => ({}) } as Response);
    return Promise.resolve({ ok: true, json: async () => map[key] } as Response);
  });
}

afterEach(() => {
  vi.restoreAllMocks();
  delete (globalThis as { __ARISTOTLE_BOOK_HOOK__?: unknown }).__ARISTOTLE_BOOK_HOOK__;
});

describe('parseBekker and resolveBekker', () => {
  it.each([
    ['1097a15', { column: '1097a', line: 15 }],
    ['1097a 15', { column: '1097a', line: 15 }],
    ['1097A.15', { column: '1097a', line: 15 }],
    ['  1000b2  ', { column: '1000b', line: 2 }],
    ['16a5', { column: '16a', line: 5 }],      // De Interpretatione
    ['1b12', { column: '1b', line: 12 }],      // Categories
    ['244b5a', { column: '244b', line: 5, sub: 'a' }],   // a lettered line
    ['244B.5A', { column: '244b', line: 5, sub: 'a' }],
    ['not a citation', null],
    ['1097c15', null],
  ])('parses %s', (raw, expected) => {
    expect(parseBekker(raw)).toEqual(expected);
  });

  it('resolves columns and snaps shared-column gaps to the nearest book', () => {
    const columns = {
      '1097a': [{ book: 1, lo: 1, hi: 20 }],
      '1100b': [{ book: 1, lo: 1, hi: 8 }, { book: 2, lo: 14, hi: 20 }],
    };
    expect(resolveBekker(columns, '1097a', 10)).toBe(1);
    expect(resolveBekker(columns, '1100b', 4)).toBe(1);
    expect(resolveBekker(columns, '1100b', 12)).toBe(2);
    expect(resolveBekker(columns, '999a', 1)).toBeNull();
  });
});

describe('fetch and lookup helpers', () => {
  it('fetchBook returns JSON data and applies the runtime hook', async () => {
    mockFetch({
      'HookWork/book-01.json': { book: 1, segments: [] },
    });
    (globalThis as { __ARISTOTLE_BOOK_HOOK__?: unknown }).__ARISTOTLE_BOOK_HOOK__ = vi.fn((_work, _n, data) => ({
      ...data,
      segments: [{ id: 'hooked', column: '1a', greek: [], english: null }],
    }));

    await expect(fetchBook('HookWork', 1)).resolves.toMatchObject({
      book: 1,
      segments: [{ id: 'hooked' }],
    });
  });

  it('invalidateBookCache forces a re-fetch that re-runs the book hook', async () => {
    // Two fetches of the same book normally hit the promise cache once — the
    // hook runs a single time. This is the desktop import staleness bug: a
    // re-import updates the hook's overlay data, but the open book keeps its
    // first (pre-import) hook result until the cache is dropped.
    mockFetch({ 'EvictWork/book-01.json': { book: 1, segments: [] } });
    const hook = vi.fn((_work, _n, data) => data);
    (globalThis as { __ARISTOTLE_BOOK_HOOK__?: unknown }).__ARISTOTLE_BOOK_HOOK__ = hook;

    await fetchBook('EvictWork', 1);
    await fetchBook('EvictWork', 1);
    expect(hook).toHaveBeenCalledTimes(1);           // cached: hook ran once

    invalidateBookCache('EvictWork');
    await fetchBook('EvictWork', 1);
    expect(hook).toHaveBeenCalledTimes(2);           // evicted: re-fetch re-ran the hook

    // A different work's cache is untouched by the eviction.
    invalidateBookCache('OtherWork');
    await fetchBook('EvictWork', 1);
    expect(hook).toHaveBeenCalledTimes(2);           // still cached — no spurious re-fetch
  });

  it('fetchFootnotes linkifies glossary references for EN only', async () => {
    mockFetch({
      'EN/footnotes.json': { '1': 'See Glossary, <em>hexis</em>.' },
      'DA/footnotes.json': { '1': 'See Glossary, <em>hexis</em>.' },
    });

    await expect(fetchFootnotes('EN')).resolves.toMatchObject({
      '1': expect.stringContaining('class="gloss-ref"'),
    });
    await expect(fetchFootnotes('DA')).resolves.toMatchObject({
      '1': 'See Glossary, <em>hexis</em>.',
    });
  });

  it('selects LSJ shards and de-duplicates lookupWord dictionary entries', async () => {
    mockFetch({
      'LookupWork/analyses.json': {
        logos: [
          { lemma: 'lo/gos', gloss: 'word', parse: 'noun', lsj: ['lo/gos', '*a)rxh/'] },
          { lemma: 'lo/gos', gloss: 'speech', parse: 'noun', lsj: ['lo/gos'] },
        ],
      },
      '/lsj/l.json': { 'lo/gos': { key: 'lo/gos', head: 'λόγος', html: '<p>word</p>' } },
      '/lsj/a.json': { '*a)rxh/': { key: '*a)rxh/', head: 'ἀρχή', html: '<p>beginning</p>' } },
    });

    expect(lsjShard('*a)rxh/')).toBe('a');
    expect(lsjShard('123')).toBe('_');
    const result = await lookupWord('LookupWork', 'logos');
    expect(result.analyses).toHaveLength(2);
    expect(result.lsj.map((e) => e.key)).toEqual(['lo/gos', '*a)rxh/']);
    await expect(fetchLsjShard('missing')).resolves.toEqual({});
  });
});

describe('a failed fetch is not remembered', () => {
  // Every helper evicts a rejection so the next call can retry. Two of them
  // did not, and two more resolved {} on a 404 so the eviction never fired;
  // either way one bad response mid-deploy pinned the failure for the session.
  it('fetchAnalyses retries after a rejection', async () => {
    mockFetch({});
    await expect(fetchAnalyses('RetryWork')).rejects.toThrow('RetryWork analyses: 404');
    mockFetch({ 'RetryWork/analyses.json': { logos: [] } });
    await expect(fetchAnalyses('RetryWork')).resolves.toEqual({ logos: [] });
  });

  it('fetchColumns retries after a rejection', async () => {
    mockFetch({});
    await expect(fetchColumns('RetryWork')).rejects.toThrow('RetryWork columns: 404');
    mockFetch({ 'RetryWork/columns.json': { '1094a': [{ book: 1, lo: 1, hi: 20 }] } });
    await expect(fetchColumns('RetryWork')).resolves.toEqual({ '1094a': [{ book: 1, lo: 1, hi: 20 }] });
  });

  it('fetchBekkerIndex rejects on a bad response and retries, rather than caching {}', async () => {
    mockFetch({});
    await expect(fetchBekkerIndex()).rejects.toThrow('bekker.json: 404');
    mockFetch({ 'bekker.json': { '1094a': [['EN', 1, 1, 20]] } });
    await expect(fetchBekkerIndex()).resolves.toEqual({ '1094a': [{ work: 'EN', book: 1, lo: 1, hi: 20 }] });
  });

  it('fetchLsjShard resolves {} on a missing shard without caching the miss', async () => {
    // The one deliberate exception: a missing LSJ shard is not an error (the
    // corpus need not carry every letter), so this resolves {} where the others
    // throw — but the {} must not be cached, or a shard that 404s mid-deploy
    // stays empty for the session.
    mockFetch({});
    await expect(fetchLsjShard('z')).resolves.toEqual({});
    mockFetch({ '/lsj/z.json': { 'zw/w': { key: 'zw/w', head: 'ζώω', html: '<p>live</p>' } } });
    await expect(fetchLsjShard('z')).resolves.toMatchObject({ 'zw/w': { head: 'ζώω' } });
  });

  it('fetchLemmata rejects on a bad response and retries, rather than caching {}', async () => {
    mockFetch({});
    await expect(fetchLemmata()).rejects.toThrow('lemmata.json: 404');
    mockFetch({ 'lemmata.json': { 'lo/gos': { slug: 'logos', head: 'λόγος', count: 3 } } });
    await expect(fetchLemmata()).resolves.toEqual({ 'lo/gos': { slug: 'logos', head: 'λόγος', count: 3 } });
  });
});

describe("a lettered line's identity", () => {
  // Bekker's 244b carries a line 5 and then a line 5a. The suffix belongs to
  // the line: two lines that share a number are not one line written twice,
  // and an anchor that dropped the letter gave them one id between them.
  it('keeps the letter in the anchor and in the citation', () => {
    expect(lineAnchor('244b', 5)).toBe('L244b-5');
    expect(lineAnchor('244b', 5, 'a')).toBe('L244b-5a');
    expect(lineRef(5)).toBe('5');
    expect(lineRef(5, 'a')).toBe('5a');
  });

  it('round-trips through parseBekker', () => {
    const ref = parseBekker('244b5a')!;
    expect(lineAnchor(ref.column, ref.line, ref.sub)).toBe('L244b-5a');
  });
});

describe('anchorCite', () => {
  it('turns a Greek line anchor into its citation, continuation included', () => {
    expect(anchorCite('L1094a-3')).toBe('1094a3');
    expect(anchorCite('L1094a-3-c')).toBe('1094a3');
    expect(anchorCite('L775a-11a')).toBe('775a11a');
    expect(anchorCite('L775a-11a-c')).toBe('775a11a');
  });

  it('returns null for anything that is not a line anchor', () => {
    expect(anchorCite('col-1094a')).toBeNull();
    expect(anchorCite('1094a3')).toBeNull();
    expect(anchorCite('L1094a-3-c-x')).toBeNull();
    expect(anchorCite('')).toBeNull();
  });

  it('is the inverse of lineAnchor, for a Bekker column and an Isagoge Busse page', () => {
    // Isagoge columns are Busse pages ("1a".."22a"). lineAnchor builds the same
    // id shape as a Bekker line, and the citation stays "1a3".
    const cases: [string, number, string | undefined][] = [
      ['1094a', 3, undefined],
      ['775a', 11, 'a'],
      ['1a', 3, undefined],
      ['22a', 15, undefined],
    ];
    for (const [column, n, sub] of cases) {
      expect(anchorCite(lineAnchor(column, n, sub))).toBe(column + lineRef(n, sub));
    }
    expect(anchorCite('L1a-3')).toBe('1a3');
    expect(anchorCite('L1a-3-c')).toBe('1a3');
  });
});

describe('citeOfId', () => {
  it('cites a line anchor but not a continuation, and keeps a column id', () => {
    expect(citeOfId('L1094a-3')).toBe('1094a3');
    expect(citeOfId('L775a-11a')).toBe('775a11a');
    expect(citeOfId('L1a-3')).toBe('1a3');
    expect(citeOfId('L1094a-3-c')).toBeNull();
    expect(citeOfId('L775a-11a-c')).toBeNull();
    expect(citeOfId('col-1094a')).toBe('1094a');
    expect(citeOfId('col-1a')).toBe('1a');
  });
});

// A search hit names its tokens by position in the segment; the reader marks
// those objects, including the copies a table row's cells carry.
describe('hitTokens', () => {
  const tok = (t: string, o = 0) => ({ t, o, k: t });
  const line1 = { n: 1, text: 'a b', tokens: [tok('ἀγαθός'), tok('λόγος', 7)] };
  // De Int 22a: the line has five tokens, its cells only four of them.
  const row = {
    n: 2,
    text: 'δυνατὸν εἶναι οὐ δυνατὸν εἶναι',
    tokens: ['δυνατὸν', 'εἶναι', 'οὐ', 'δυνατὸν', 'εἶναι'].map((t) => tok(t)),
    cells: [
      { text: 'δυνατὸν εἶναι', tokens: [tok('δυνατὸν'), tok('εἶναι')] },
      { text: 'δυνατὸν εἶναι', tokens: [tok('δυνατὸν'), tok('εἶναι')] },
    ],
  };
  const segs = [
    { id: '1:22a', column: '22a', greek: [line1, row], english: null },
    { id: '1:22b', column: '22b', greek: [{ n: 1, text: 'x', tokens: [tok('x')] }], english: null },
  ];

  it('counts positions line by line through the column', () => {
    const hits = hitTokens(segs, '22a', [1, 5]);
    expect(hits.has(line1.tokens[1])).toBe(true);
    expect(hits.has(row.tokens[3])).toBe(true);
    expect(hits.size).toBe(3);   // the line token and its cell copy, and λόγος
  });

  it('finds a cell’s copy past a token the cells leave out', () => {
    const hits = hitTokens(segs, '22a', [5]);   // the second δυνατὸν
    expect(hits.has(row.cells[1].tokens[0])).toBe(true);
    expect(hits.has(row.cells[0].tokens[0])).toBe(false);
  });

  it('is empty for a column the book does not have', () => {
    expect(hitTokens(segs, '99a', [0]).size).toBe(0);
  });
});

describe('fetchWordLinks', () => {
  it('takes only a file that says it is for this work, book and translation', async () => {
    const file = { v: 1, work: 'EN', book: 1, translation: 'ostwald', groups: [] };
    for (const wrong of [{ work: 'EE' }, { book: 2 }, { translation: 'ross' }, { v: 2 }]) {
      mockFetch({ 'word-links/ostwald-01.json': { ...file, ...wrong } });
      expect(await fetchWordLinks('EN', 'ostwald', 1)).toBeNull();
      vi.restoreAllMocks();
    }
    mockFetch({ 'word-links/ostwald-01.json': file });
    expect(await fetchWordLinks('EN', 'ostwald', 1)).toEqual(file);
  });
});
