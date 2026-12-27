import { cleanup, fireEvent, render, screen, within } from '@testing-library/svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { Window } from 'happy-dom';
import Reader from '../components/Reader.svelte';
import Search from '../components/Search.svelte';
import type { BookData } from '../lib/data';
import { getWork, searchableTranslations } from '../lib/works';

const { fixtureBook } = vi.hoisted(() => ({
  fixtureBook: {
    book: 1,
    segments: [
      {
        id: 'seg1',
        column: '1094a',
        greek: [
          { n: 1, text: 'λόγος ἀρετή', tokens: [{ t: 'λόγος', o: 0, k: 'logos' }, { t: 'ἀρετή', o: 6, k: 'areth' }] },
        ],
        english: {
          text: 'Virtue (test) and κόσμος are discussed here.',
          notes: [],
          markers: [],
          bekker: [{ n: 1, offset: 0, real: true }],
        },
        chapterStarts: [{ chapter: '1', beforeLine: 1, wordIndex: 0, engOffset: 0, bekker: '1094a' }],
        third: [
          {
            chapter: '1',
            cont: false,
            text: 'Ostwald says virtue (test) beside κόσμος.',
            bekker: [{ n: 1, offset: 0, real: true }],
          },
        ],
      },
    ],
  } satisfies BookData,
}));

vi.mock('../lib/search', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../lib/search')>();
  return {
    ...actual,
    search: vi.fn(async () => ({
      results: [
        {
          work: 'EN',
          meta: { id: 'seg1', book: 1, column: '1094a' },
          grkMatch: true,
          engMatch: true,
          grkPositions: [0],
        },
      ],
      failedWorks: [],
    })),
    searchCombo: vi.fn(async () => ({ results: [], failedWorks: [] })),
    searchPhraseVariants: vi.fn(),
    // No work's chapter edges load in a test: pages fall back to whole books.
    loadOffsets: vi.fn(async () => { throw new Error('no offsets.json'); }),
  };
});

vi.mock('../lib/data', async (importOriginal) => {
  const actual = await importOriginal<typeof import('../lib/data')>();
  return {
    ...actual,
    fetchBook: vi.fn(async () => fixtureBook),
    fetchChapters: vi.fn(async () => ({
      '1': [{ chapter: '1', column: '1094a', line: '1', bekker: '1094a' }],
    })),
    fetchQuotations: vi.fn(async () => []),
    fetchLevel: vi.fn(async () => null),
    fetchWordLinks: vi.fn(async () => null),
    fetchFigures: vi.fn(async () => ({})),
    fetchSidenotes: vi.fn(async () => ({})),
  };
});

afterEach(() => {
  vi.clearAllMocks();
  window.history.replaceState(null, '', '/');
});

describe('Search.svelte', () => {
  // Smoke test: mounts, accepts Greek + English queries (including a
  // parenthesis metacharacter and a Unicode Greek term), and runs a search
  // without throwing. Asserting exact result-card markup would couple this to
  // the grouping internals; the value here is that mount + input + submit +
  // the (mocked) search call all wire together and nothing crashes.
  it('mounts and runs a search with metacharacter + Unicode input without throwing', async () => {
    const { search } = await import('../lib/search');
    render(Search);

    await fireEvent.input(screen.getByLabelText('Greek'), { target: { value: 'λόγ*' } });
    await fireEvent.input(screen.getByLabelText('English'), { target: { value: 'virtue (test) κόσμος' } });
    await fireEvent.click(screen.getByRole('button', { name: 'Search' }));

    // The wired search path was invoked with the typed queries.
    expect(search).toHaveBeenCalled();
    // The form is still mounted (no crash / unhandled render error): the Greek
    // searchbox persists after the search runs.
    expect(screen.getByLabelText('Greek')).toBeInTheDocument();
  });

  it('counts an "and/or" search in chapters, its hits once a translation is chosen, in a live region', async () => {
    const { search } = await import('../lib/search');
    const primary = searchableTranslations(getWork('EN')!)[0].id;
    const meta = { id: 'seg1', book: 1, column: '1094a', greek_head: 'λόγος', english_head: 'Virtue (test)' };
    vi.mocked(search).mockResolvedValueOnce({
      results: [
        // One Greek word and two English ones. "and/or" counts both languages,
        // and only where one translation answers (John, 17 Nov): EN has four,
        // so no hit figure until one is chosen, then three.
        { work: 'EN', meta, grkMatch: true, engMatch: true, grkPositions: [0], engHits: [{ translation: primary, positions: [0, 1] }] },
        { work: 'Meta', meta, grkMatch: true, engMatch: false, grkPositions: [0, 1] },
      ],
      failedWorks: [],
    });
    render(Search);
    const status = screen.getByRole('status');
    expect(status).toHaveAttribute('aria-live', 'polite');

    await fireEvent.input(screen.getByLabelText('Greek'), { target: { value: 'λόγος' } });
    await fireEvent.input(screen.getByLabelText('English'), { target: { value: 'virtue test' } });
    // "Either language": Metaphysics has no English hit, and "both" would drop
    // its chapter (a Both "and" now joins by chapter, John, 15 Nov).
    await fireEvent.click(screen.getByRole('radio', { name: 'Either or both' }));
    await fireEvent.click(screen.getByRole('button', { name: 'Search' }));

    await vi.waitFor(() => expect(status).toHaveTextContent(/^2 chapters$/));
    // One list where English was searched (John, 16 Nov): a work counts its
    // chapters, a translation its English hits there.
    const works = screen.getByRole('group', { name: 'Show hits from one work or one translation' });
    const en = within(works).getByRole('button', { name: /^Nicomachean Ethics/ });
    expect(en).toHaveTextContent('Nicomachean Ethics1 chap.');
    expect(within(works).getByRole('button', { name: /^Metaphysics/ })).toHaveTextContent('Metaphysics1 chap.');
    expect(en.nextElementSibling).toHaveClass('sub');
    expect(en.nextElementSibling).toHaveTextContent(/2$/);
    expect(document.querySelector('.group-count')).toBeNull();

    await fireEvent.click(en);
    await vi.waitFor(() => expect(status).toHaveTextContent(/^1 chapter$/));
    expect(en).toHaveAttribute('aria-pressed', 'true');

    await fireEvent.click(en.nextElementSibling!);
    await vi.waitFor(() => expect(status).toHaveTextContent('1 chapter · 3 hits'));
    await vi.waitFor(() => expect(screen.getByText('3 hits', { selector: '.group-count' })).toBeInTheDocument());
  });
});

describe('Search.svelte "Match accents exactly"', () => {
  // The fixture's only Greek hit is the token λόγος at position 0. The search
  // itself is mocked, so these exercise the accent post-filter alone: does the
  // hit survive it? Each case waits for the same settle point, and the positive
  // cases prove that point comes after the snippets render, so an absent <mark>
  // in the negative cases means "filtered", not "not drawn yet".
  // An unused mockResolvedValueOnce outlives clearAllMocks, so a case that
  // failed before fetchBook ran would hand its swapped book to the next test.
  afterEach(async () => {
    const { fetchBook } = await import('../lib/data');
    vi.mocked(fetchBook).mockReset().mockResolvedValue(fixtureBook);
  });

  // `token` swaps the word at position 0 for one surface form.
  async function marksFor(url: string, token?: string, empty = false): Promise<string[]> {
    const { fetchBook } = await import('../lib/data');
    if (token) {
      const book = structuredClone(fixtureBook);
      book.segments[0].greek[0] = { n: 1, text: token, tokens: [{ t: token, o: 0, k: 'x' }] };
      vi.mocked(fetchBook).mockResolvedValue(book);
    }
    window.history.replaceState(null, '', url);
    const { container } = render(Search);
    
    await vi.waitFor(() => expect(fetchBook).toHaveBeenCalled());
    await vi.waitFor(() => expect(container.querySelector('.result-count')).toHaveTextContent(empty ? 'No passages found.' : /\d+ chapters?/));
    // A chapter with more than one instance starts folded.
    for (const head of container.querySelectorAll('button.group-head[aria-expanded="false"]')) {
      await fireEvent.click(head);
    }
    return [...container.querySelectorAll('mark')].map((m) => m.textContent ?? '');
  }

  it('keeps a hit typed in Greek with the same accent', async () => {
    expect(await marksFor(`/search?g=${encodeURIComponent('λόγος')}&acc=1`)).toEqual(['λόγος']);
  });

  it('drops a hit typed in Greek with a different accent', async () => {
    expect(await marksFor(`/search?g=${encodeURIComponent('λὸγος')}&acc=1`, undefined, true)).toEqual([]);
  });

  it('keeps a hit typed in Beta Code with the same accent', async () => {
    expect(await marksFor(`/search?g=${encodeURIComponent('lo/gos')}&acc=1`)).toEqual(['λόγος']);
  });

  it('keeps a hit typed in Beta Code with a trailing wildcard', async () => {
    expect(await marksFor(`/search?g=${encodeURIComponent('lo/g*')}&acc=1`)).toEqual(['λόγος']);
  });

  it('keeps a hit typed in Beta Code with a one-letter wildcard', async () => {
    expect(await marksFor(`/search?g=${encodeURIComponent('lo/g?s')}&acc=1`)).toEqual(['λόγος']);
  });

  it('keeps a hit typed in Beta Code behind a leading capital marker', async () => {
    expect(await marksFor(`/search?g=${encodeURIComponent('*lo/gos')}&acc=1`)).toEqual(['λόγος']);
  });

  it('drops a hit typed in Beta Code with a different accent', async () => {
    expect(await marksFor(`/search?g=${encodeURIComponent('lo\\gos')}&acc=1`, undefined, true)).toEqual([]);
  });

  it('drops a hit typed in Beta Code with no accent', async () => {
    expect(await marksFor('/search?g=logos&acc=1', undefined, true)).toEqual([]);
  });

  // The text stores elision mostly as ' (U+0027) and in a few works as
  // ’ (U+2019); a reader may type either, or paste U+02BC. The index folds all
  // three alike, so the accent filter must too.
  it.each([
    ["typed '", "δ'", 'δ’'],
    ['pasted ’', 'δ’', "δ'"],
    ['pasted ʼ', 'δʼ', "δ'"],
    ["typed ' in Beta Code", "d'", 'δ’'],
  ])('keeps an elided word %s against the other mark', async (_label, query, token) => {
    expect(await marksFor(`/search?g=${encodeURIComponent(query)}&acc=1`, token)).toEqual([token]);
  });

  it('keeps an elided word typed with the same mark (control for the swapped token)', async () => {
    expect(await marksFor(`/search?g=${encodeURIComponent('δ’')}&acc=1`, 'δ’')).toEqual(['δ’']);
  });

  it('still drops an elided word with the wrong letter', async () => {
    expect(await marksFor(`/search?g=${encodeURIComponent("τ'")}&acc=1`, 'δ’', true)).toEqual([]);
  });
});

describe('Search.svelte in the address bar', () => {
  const at = (url: string) => window.history.replaceState(null, '', url);
  // Greek and English each have an "Any form" / "Only as I typed it" pair, so
  // a radio is named by its group as well.
  const checked = (name: string, group?: string) => (screen.getByLabelText(name,
    group ? { selector: `input[name="${group}"]` } : undefined) as HTMLInputElement).checked;

  it('restores every control from the URL and runs that search', async () => {
    const { search } = await import('../lib/search');
    at('/search?g=logos&gm=phrase&m=form&acc=1&e=virtue&em=any&op=or&w=EN,Pol');
    render(Search);
    await vi.waitFor(() => expect(search).toHaveBeenCalledTimes(1));
    expect(search).toHaveBeenCalledWith('logos', 'virtue', 'phrase', 'any', 'or', ['EN', 'Pol'], 'form', true, undefined);
    expect(screen.getByLabelText('Greek')).toHaveValue('logos');
    expect(screen.getByLabelText('English')).toHaveValue('virtue');
    expect(checked('Only as I typed it', 'matchmode')).toBe(true);
    expect(checked('Any form of this word', 'engforms')).toBe(true);
    // Accents is a switch drawn alone (ruling 5); "Hits match" joins the two queries (d20).
    expect(screen.getByRole('button', { name: 'Accents' })).toHaveAttribute('aria-pressed', 'true');
    expect(checked('Either or both')).toBe(true);
  });

  it('runs the command palette hand-off with every default', async () => {
    const { search } = await import('../lib/search');
    at(`/search?g=${encodeURIComponent('λόγος')}`);
    render(Search);
    await vi.waitFor(() => expect(search).toHaveBeenCalledTimes(1));
    // The engines always get 'or'; the user's and/or is applied by chapter afterwards (John, 15 Nov).
    expect(search).toHaveBeenCalledWith('λόγος', '', 'all', 'all', 'or', expect.any(Array), 'lemma', true, undefined);
  });

  it('restores English "only as I typed it", and writes it as ef=0', async () => {
    const { search } = await import('../lib/search');
    at('/search?e=virtue&ef=0');
    render(Search);
    await vi.waitFor(() => expect(search).toHaveBeenCalledTimes(1));
    expect(search).toHaveBeenCalledWith('', 'virtue', 'all', 'all', 'or', expect.any(Array), 'lemma', false, undefined);
    expect(checked('Only as I typed it', 'engforms')).toBe(true);

    // Back to any form: the default, so ef leaves the URL.
    await fireEvent.click(screen.getByLabelText('Any form of this word', { selector: 'input[name="engforms"]' }));
    await fireEvent.click(await screen.findByRole('button', { name: 'Search' }));
    expect(window.location.search).toBe('?e=virtue');
    await vi.waitFor(() => expect(search).toHaveBeenCalledTimes(2));
    expect(vi.mocked(search).mock.calls[1][7]).toBe(true);

    // And the back button restores ef=0.
    at('/search?e=virtue&ef=0');
    window.dispatchEvent(new PopStateEvent('popstate'));
    await vi.waitFor(() => expect(search).toHaveBeenCalledTimes(3));
    expect(vi.mocked(search).mock.calls[2][7]).toBe(false);
    expect(checked('Only as I typed it', 'engforms')).toBe(true);
  });

  it('pushes each search, and a repeat of it adds no entry', async () => {
    at('/search');
    const push = vi.spyOn(window.history, 'pushState');
    render(Search);
    await fireEvent.input(screen.getByLabelText('English'), { target: { value: 'practical wisdom' } });
    await fireEvent.click(screen.getByLabelText('Any word', { selector: 'input[name="engmode"]' }));
    await fireEvent.click(screen.getByRole('button', { name: 'Search' }));
    expect(window.location.search).toBe('?e=practical%20wisdom&em=any');
    await vi.waitFor(() => expect(screen.getByRole('button', { name: 'Search' })).toBeEnabled());
    await fireEvent.click(screen.getByRole('button', { name: 'Search' }));
    expect(push).toHaveBeenCalledTimes(1);
    push.mockRestore();
  });

  it('replaces a ?q= arrival when the same search runs again, so Back leaves the page', async () => {
    const { search } = await import('../lib/search');
    at('/search?q=happiness');
    const push = vi.spyOn(window.history, 'pushState');
    const replace = vi.spyOn(window.history, 'replaceState');
    render(Search);
    await vi.waitFor(() => expect(search).toHaveBeenCalledTimes(1));
    expect(search).toHaveBeenCalledWith('', 'happiness', 'all', 'all', 'or', expect.any(Array), 'lemma', true, undefined);
    await vi.waitFor(() => expect(screen.getByRole('button', { name: 'Search' })).toBeEnabled());
    await fireEvent.click(screen.getByRole('button', { name: 'Search' }));
    expect(window.location.search).toBe('?e=happiness');
    expect(push).not.toHaveBeenCalled();
    expect(replace).toHaveBeenCalled();
    push.mockRestore();
    replace.mockRestore();
  });

  it('follows the back button, and clears the page on a URL with no search', async () => {
    const { search } = await import('../lib/search');
    at('/search?g=logos');
    render(Search);
    await vi.waitFor(() => expect(search).toHaveBeenCalledTimes(1));

    at('/search?e=soul&w=-Cat');
    window.dispatchEvent(new PopStateEvent('popstate'));
    await vi.waitFor(() => expect(search).toHaveBeenCalledTimes(2));
    expect(vi.mocked(search).mock.calls[1].slice(0, 2)).toEqual(['', 'soul']);
    expect(vi.mocked(search).mock.calls[1][5]).not.toContain('Cat');
    expect(screen.getByLabelText('Greek')).toHaveValue('');

    at('/search');
    window.dispatchEvent(new PopStateEvent('popstate'));
    await vi.waitFor(() => expect(screen.getByLabelText('English')).toHaveValue(''));
    expect(search).toHaveBeenCalledTimes(2);
  });

  it('restores a proximity search', async () => {
    const { searchCombo } = await import('../lib/search');
    at(`/search?c=l:logos&c=fa:${encodeURIComponent('ἀρετή')}&cu=line`);
    render(Search);
    await vi.waitFor(() => expect(searchCombo).toHaveBeenCalledTimes(1));
    expect(searchCombo).toHaveBeenCalledWith(
      [
        { kind: 'lemma', terms: ['logos'], relation: 'near' },
        { kind: 'form', terms: ['ἀρετή'], relation: 'after' },
      ],
      { window: 5, unit: 'line', ordered: false, crossChapter: true },
      expect.any(Array),
    );
  });

  it('drops widened results that arrive after the back button cleared the page', async () => {
    const { search, searchPhraseVariants } = await import('../lib/search');
    let finish!: (v: Awaited<ReturnType<typeof searchPhraseVariants>>) => void;
    vi.mocked(searchPhraseVariants).mockReturnValue(new Promise(r => { finish = r; }));
    at(`/search?g=${encodeURIComponent('λόγος ἀρετή')}&gm=phrase`);
    render(Search);
    await vi.waitFor(() => expect(search).toHaveBeenCalledTimes(1));
    await fireEvent.click(await screen.findByRole('button', { name: 'Find this phrase in any inflection' }));

    at('/search');
    window.dispatchEvent(new PopStateEvent('popstate'));
    await vi.waitFor(() => expect(screen.getByLabelText('Greek')).toHaveValue(''));
    finish({
      results: [{
        work: 'EN',
        meta: { id: 'seg1', book: 1, column: '1094a' },
        grkMatch: true, engMatch: false, grkPositions: [0],
      }],
      readings: [['logos', 'areth']], productive: [['logos', 'areth']], cappedFrom: 0, failedWorks: [],
    } as Awaited<ReturnType<typeof searchPhraseVariants>>);
    await new Promise(r => setTimeout(r, 20));
    expect(screen.queryByText(/instances?/)).toBeNull();
    expect(screen.queryByText(/Showing every place/)).toBeNull();
  });

  // A promise and the function that settles it, for holding one load open.
  function held<T>() {
    let settle!: (v: T) => void;
    let fail!: (e: Error) => void;
    const promise = new Promise<T>((r, j) => { settle = r; fail = j; });
    return { promise, settle, fail };
  }
  // A work whose chapter edges do not load is paged by whole books.
  const noOffsets = new Error('no offsets.json');
  const workNames = () => [...document.querySelectorAll('.work-name')].map(n => n.textContent);

  it("drops an older search's page that finishes loading after a newer search", async () => {
    const { search, loadOffsets } = await import('../lib/search');
    const { fetchBook } = await import('../lib/data');
    const hit = (work: string) => ({
      results: [{ work, meta: { id: 'seg1', book: 1, column: '1094a' }, grkMatch: true, engMatch: false, grkPositions: [0] }],
      failedWorks: [],
    });
    vi.mocked(search).mockResolvedValueOnce(hit('EN')).mockResolvedValueOnce(hit('Meta'));
    const bookA = held<typeof fixtureBook>();
    vi.mocked(fetchBook).mockReturnValueOnce(bookA.promise);
    const offsetsB = held<Awaited<ReturnType<typeof loadOffsets>>>();
    vi.mocked(loadOffsets).mockRejectedValueOnce(noOffsets).mockReturnValueOnce(offsetsB.promise);
    // Only history can start a search while one is loading: the button waits.
    at(`/search?g=${encodeURIComponent('λόγος')}`);
    render(Search);
    await vi.waitFor(() => expect(fetchBook).toHaveBeenCalledTimes(1));
    at(`/search?g=${encodeURIComponent('ἀρετή')}`);
    window.dispatchEvent(new PopStateEvent('popstate'));
    await vi.waitFor(() => expect(loadOffsets).toHaveBeenCalledTimes(2));

    bookA.settle(fixtureBook);
    await new Promise(r => setTimeout(r, 20));
    expect(workNames()).not.toContain(getWork('EN')!.title);
    offsetsB.fail(noOffsets);
    await vi.waitFor(() => expect(workNames()).toEqual([getWork('Meta')!.title]));
  });

  it('frees the inflection lookup when a new search retires it', async () => {
    const { search, searchPhraseVariants } = await import('../lib/search');
    vi.mocked(searchPhraseVariants).mockReturnValue(new Promise(() => {}));
    at(`/search?g=${encodeURIComponent('λόγος ἀρετή')}&gm=phrase`);
    render(Search);
    await vi.waitFor(() => expect(search).toHaveBeenCalledTimes(1));
    await fireEvent.click(await screen.findByRole('button', { name: 'Find this phrase in any inflection' }));
    await screen.findByRole('button', { name: 'Looking…' });

    await fireEvent.input(screen.getByLabelText('Greek'), { target: { value: 'λόγος τέχνη' } });
    await fireEvent.click(screen.getByRole('button', { name: 'Search' }));
    await vi.waitFor(() => expect(search).toHaveBeenCalledTimes(2));
    const find = await screen.findByRole('button', { name: 'Find this phrase in any inflection' });
    expect(find).toBeEnabled();
  });

  it("keeps a retired inflection lookup's note off a newer search", async () => {
    const { search, searchPhraseVariants, loadOffsets } = await import('../lib/search');
    vi.mocked(searchPhraseVariants).mockResolvedValue({
      results: [{ work: 'EN', meta: { id: 'seg1', book: 1, column: '1094a' }, grkMatch: true, engMatch: false, grkPositions: [0] }],
      readings: [['logos', 'areth']], productive: [['logos', 'areth']], cappedFrom: 0, failedWorks: [],
    } as Awaited<ReturnType<typeof searchPhraseVariants>>);
    const offsetsV = held<Awaited<ReturnType<typeof loadOffsets>>>();
    vi.mocked(loadOffsets).mockRejectedValueOnce(noOffsets).mockReturnValueOnce(offsetsV.promise);
    at(`/search?g=${encodeURIComponent('λόγος ἀρετή')}&gm=phrase`);
    render(Search);
    await vi.waitFor(() => expect(search).toHaveBeenCalledTimes(1));
    await fireEvent.click(await screen.findByRole('button', { name: 'Find this phrase in any inflection' }));
    await vi.waitFor(() => expect(loadOffsets).toHaveBeenCalledTimes(2));

    await fireEvent.input(screen.getByLabelText('Greek'), { target: { value: 'λόγος τέχνη' } });
    await fireEvent.click(screen.getByRole('button', { name: 'Search' }));
    await vi.waitFor(() => expect(loadOffsets).toHaveBeenCalledTimes(3));
    offsetsV.fail(noOffsets);
    await new Promise(r => setTimeout(r, 20));
    expect(screen.queryByText(/Showing every place/)).toBeNull();
  });

  it('writes the translator filter with replaceState, and restores it', async () => {
    const { search } = await import('../lib/search');
    const twoTranslations = {
      results: [{
        work: 'EN',
        meta: { id: 'seg1', book: 1, column: '1094a', greek_head: 'λόγος', english_head: 'Virtue' },
        grkMatch: false, engMatch: true, grkPositions: [],
        engHits: [{ translation: 'rackham', positions: [0] }, { translation: 'ostwald', positions: [2] }],
      }],
      failedWorks: [],
    };
    vi.mocked(search).mockResolvedValue(twoTranslations);
    at('/search?e=virtue');
    const push = vi.spyOn(window.history, 'pushState');
    const { unmount } = render(Search);
    const chip = await screen.findByRole('button', { name: /^Ostwald/ });
    await fireEvent.click(chip);
    // A translation's row narrows to it in its work (John, 16 Nov).
    expect(window.location.search).toBe('?e=virtue&t=ostwald&wf=EN');
    expect(push).not.toHaveBeenCalled();
    push.mockRestore();
    unmount();

    const second = render(Search);
    expect(await screen.findByRole('button', { name: /^Ostwald/ })).toHaveAttribute('aria-pressed', 'true');

    // A translation this search did not find is dropped from the URL.
    second.unmount();
    at('/search?e=virtue&t=nobody');
    render(Search);
    await screen.findByRole('button', { name: /^Ostwald/ });
    expect(window.location.search).toBe('?e=virtue');
  });

  it('writes the works filter with replaceState, and restores it', async () => {
    const { search } = await import('../lib/search');
    const meta = { id: 'seg1', book: 1, column: '1094a' };
    vi.mocked(search).mockResolvedValue({
      results: [
        { work: 'EN', meta, grkMatch: true, engMatch: false, grkPositions: [0] },
        { work: 'Meta', meta, grkMatch: true, engMatch: false, grkPositions: [0, 1] },
      ],
      failedWorks: [],
    });
    const status = () => screen.getByRole('status');
    at('/search?g=logos');
    const push = vi.spyOn(window.history, 'pushState');
    const { unmount } = render(Search);
    const works = await screen.findByRole('group', { name: 'Show hits from one work' });
    await fireEvent.click(within(works).getByRole('button', { name: /^Metaphysics/ }));
    expect(window.location.search).toBe('?g=logos&wf=Meta');
    expect(push).not.toHaveBeenCalled();
    await fireEvent.click(within(works).getByRole('button', { name: /^Metaphysics/ }));
    expect(window.location.search).toBe('?g=logos');
    push.mockRestore();
    unmount();

    at('/search?g=logos&wf=Meta');
    const second = render(Search);
    const restored = await screen.findByRole('group', { name: 'Show hits from one work' });
    await vi.waitFor(() => expect(within(restored).getByRole('button', { name: /^Metaphysics/ }))
      .toHaveAttribute('aria-pressed', 'true'));
    await vi.waitFor(() => expect(status()).toHaveTextContent('2 hits'));

    // And the back button restores it, or clears it.
    at('/search?g=logos');
    window.dispatchEvent(new PopStateEvent('popstate'));
    await vi.waitFor(() => expect(status()).toHaveTextContent('3 hits'));
    expect(within(screen.getByRole('group', { name: 'Show hits from one work' })).getByRole('button', { name: /^Metaphysics/ }))
      .toHaveAttribute('aria-pressed', 'false');

    // A work this search did not find is dropped from the URL.
    second.unmount();
    at('/search?g=logos&wf=Pol');
    render(Search);
    await screen.findByRole('group', { name: 'Show hits from one work' });
    await vi.waitFor(() => expect(window.location.search).toBe('?g=logos'));
  });
});

describe('Reader.svelte', () => {
  // Smoke test: mounts with fixture book data plus highlight URL params
  // (Greek wildcard + English phrase containing a metacharacter) and renders
  // the fixture prose without throwing in the highlight code paths.
  it('renders fixture book data with highlight params applied', async () => {
    window.history.replaceState(null, '', '/EN/book/1?hlg=λόγ*&hle=virtue%20(test)%20κόσμος&loc=1094a:1');

    render(Reader, { props: { work: 'EN', bookNum: 1, bookData: fixtureBook } });

    // Bekker column from the fixture renders.
    expect(await screen.findByText('1094a')).toBeInTheDocument();
    // Greek token from the fixture renders as a token span.
    expect(screen.getByText('λόγος')).toHaveClass('tok');
    // The English column renders the fixture prose (the highlight code path ran
    // over a phrase containing a parenthesis metacharacter without throwing).
    const main = screen.getByRole('main');
    expect(within(main).getAllByText(/virtue/i).length).toBeGreaterThan(0);
  });

  it('asks for quotations only for a work that has them', async () => {
    // Every other work used to ask too, and the browser logged each missing
    // file as a 404 on the live site even though the reader shrugged it off.
    const { fetchQuotations } = await import('../lib/data');
    render(Reader, { props: { work: 'EN', bookNum: 1, bookData: fixtureBook } });
    expect(fetchQuotations).not.toHaveBeenCalled();
    render(Reader, { props: { work: 'Meta', bookNum: 1, bookData: fixtureBook } });
    expect(fetchQuotations).toHaveBeenCalledWith('Meta');
  });

  it('gives a lettered line its own anchor and prints its number', async () => {
    // Bekker's 244b carries a line 5 and then a line 5a. Sharing one id made
    // getElementById return whichever came first, so a citation of the second
    // landed on the first; and the gutter, which prints only multiples of five,
    // left the lettered line unlabelled beside a 5 that was not it.
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].column = '244b';
    book.segments[0].greek = [
      { n: 5, text: 'πρῶτον', tokens: [{ t: 'πρῶτον', o: 0, k: 'prwton' }] },
      { n: 5, sub: 'a', text: 'ὑπόκειται', tokens: [{ t: 'ὑπόκειται', o: 0, k: 'upokeitai' }] },
    ];
    window.history.replaceState(null, '', '/Phys/book/7?loc=244b:5a');

    const { container } = render(Reader, { props: { work: 'Phys', bookNum: 7, bookData: book } });
    await screen.findByText('244b');

    expect(container.querySelector('#L244b-5')).not.toBeNull();
    const lettered = container.querySelector('#L244b-5a');
    expect(lettered).not.toBeNull();
    expect(lettered!.querySelector('.line-num')?.textContent).toBe('5a');
    // ?loc=244b:5a tints the lettered line, not the bare 5 above it.
    expect(lettered!.classList.contains('target')).toBe(true);
    expect(container.querySelector('#L244b-5')!.classList.contains('target')).toBe(false);
  });

  it('renders sidecar English paragraph markers as paragraph breaks', async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=rackham');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].english = {
      text: 'First paragraph. Second paragraph.',
      notes: [],
      markers: [{ kind: 'paragraph', n: '', offset: 'First paragraph.'.length }],
      bekker: [{ n: 1, offset: 0, real: true }],
    };

    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });

    expect(await screen.findByText('First paragraph.')).toBeInTheDocument();
    expect(container.querySelectorAll('.english-col .para-br')).toHaveLength(1);
    expect(screen.getByText(/Second paragraph/)).toBeInTheDocument();
  });

  it('keeps English prose without paragraph markers on the existing flat path', async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=rackham');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].english = {
      text: 'First paragraph. Second paragraph.',
      notes: [],
      markers: [],
      bekker: [{ n: 1, offset: 0, real: true }],
    };

    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });

    expect(await screen.findByText(/First paragraph\. Second paragraph\./)).toBeInTheDocument();
    expect(container.querySelectorAll('.english-col .para-br')).toHaveLength(0);
  });

  // Ostwald italicizes transliterated Greek and titles; the transcription keeps
  // that as Markdown *emphasis*, which used to reach the page as literal
  // asterisks ("formed by habit, *ethos,*").
  it('renders a footnote-bearing translation\'s emphasis as italics', async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=ostwald');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].third = [{
      chapter: '1',
      cont: false,
      text: 'formed by habit, *ethos,* and its name.[^1]',
      bekker: [{ n: 1, offset: 0, real: true }],
    }];

    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });

    await screen.findByText(/formed by habit/);
    expect([...container.querySelectorAll('em')].map(e => e.textContent)).toEqual(['ethos,']);
    expect(container.textContent).not.toContain('*');
    // The footnote marker still renders alongside the emphasis.
    expect(container.querySelector('.fn-marker')).toHaveAttribute('data-fn', '1');
  });

  // A footnote label may itself be a star, so the emphasis pass runs after the
  // marker pass — otherwise two `[^*]` references read as one long emphasis.
  it('never reads a pair of star footnote labels as emphasis', async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=ostwald');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].third = [{
      chapter: '1',
      cont: false,
      text: 'one[^*] and two[^*] again.',
      bekker: [{ n: 1, offset: 0, real: true }],
    }];

    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });

    await screen.findByText(/again/);
    expect(container.querySelectorAll('em')).toHaveLength(0);
    expect(container.querySelectorAll('.fn-marker')).toHaveLength(2);
  });

  // The test above passed while a star label was broken: the emphasis pass
  // matched from the * in data-fn="*" to the * in aria-label, inside the
  // button's tag, so data-fn read "<em>" and the popup looked up that label.
  it('keeps a star or dagger label intact in the marker\'s attributes', async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=ostwald');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].third = [{
      chapter: '1',
      cont: false,
      text: 'one[^*] two[^†] three.',
      bekker: [{ n: 1, offset: 0, real: true }],
    }];

    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });

    await screen.findByText(/three/);
    const markers = [...container.querySelectorAll('.fn-marker')];
    expect(markers.map(b => b.getAttribute('data-fn'))).toEqual(['*', '†']);
    expect(markers.map(b => b.getAttribute('aria-label'))).toEqual(['Footnote *', 'Footnote †']);
    expect(markers.map(b => b.textContent)).toEqual(['*', '†']);
  });

  // The lead before a footnote used to take any run of non-space characters,
  // brackets included, so a word with two notes swallowed the first marker
  // into the lead and printed it as text.
  it('gives each of a word\'s glued footnotes its own marker', async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=ostwald');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].third = [{
      chapter: '1',
      cont: false,
      text: 'a[^A]b[^B] c and one[^1][^2] two.',
      bekker: [{ n: 1, offset: 0, real: true }],
    }];

    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });

    await screen.findByText(/two\./);
    expect(container.textContent).not.toContain('[^');
    expect([...container.querySelectorAll('.fn-marker')].map(b => b.getAttribute('data-fn')))
      .toEqual(['A', 'B', '1', '2']);
    // Each marker stays glued to the word before it, and two markers in a row
    // share one wrapper, so neither can wrap away from its word.
    const anchors = [...container.querySelectorAll('.fn-anchor')];
    expect(anchors.map(a => a.textContent)).toEqual(['aA', 'bB', 'one12']);
    expect(anchors[2].querySelectorAll('.fn-marker')).toHaveLength(2);
  });

  // The prose is escaped before the marker pass, so "&" arrives as "&amp;".
  // The lead stopped at "&" and could start again after it, so the wrapper
  // split the entity and "&amp;" printed as text.
  it('never splits an entity in the text glued to a footnote', async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=ostwald');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].third = [{
      chapter: '1',
      cont: false,
      text: 'Smith &[^1] and A&B[^2] Co.',
      bekker: [{ n: 1, offset: 0, real: true }],
    }];

    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });

    await screen.findByText(/Co\./);
    expect(container.textContent).not.toContain('amp;');
    expect([...container.querySelectorAll('.fn-anchor')].map(a => a.textContent)).toEqual(['&1', 'A&B2']);
  });

  // A bracket that opens no footnote marker belongs to the word, even one that
  // begins "[^" ("[^a-z]", Codex review); the marker after it still renders.
  it('keeps a bracket that opens no marker with the word it is in', async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=ostwald');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].third = [{
      chapter: '1',
      cont: false,
      text: 'A [sic][^1] and [^a-z][^2] and [^]x[^3] end.',
      bekker: [{ n: 1, offset: 0, real: true }],
    }];

    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });

    await screen.findByText(/end\./);
    expect([...container.querySelectorAll('.fn-marker')].map(b => b.getAttribute('data-fn'))).toEqual(['1', '2', '3']);
    expect([...container.querySelectorAll('.fn-anchor')].map(a => a.textContent)).toEqual(['[sic]1', '[^a-z]2', '[^]x3']);
  });

  // Codex review: a lead that could cross entities, tried from every start,
  // took ~1.9 s on 8,000 escaped ampersands. The lead now starts only at a
  // word boundary, so the pass is linear.
  it('renders a long run of entities without a quadratic footnote pass', async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=ostwald');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].third = [{
      chapter: '1',
      cont: false,
      text: `${'&'.repeat(8000)} tail[^1] end.`,
      bekker: [{ n: 1, offset: 0, real: true }],
    }];

    const started = performance.now();
    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });
    await screen.findByText(/end\./);
    expect(performance.now() - started).toBeLessThan(500);
    expect(container.querySelector('.fn-anchor')?.textContent).toBe('tail1');
  });

  // A Bekker tick or paragraph break whose offset lands inside a marker used
  // to cut the marker in two: neither half matched the sidenote strip, so
  // "[[s" and "1]]" printed as prose.
  it('never cuts a sidenote marker at a tick or paragraph offset inside it', async () => {
    window.history.replaceState(null, '', '/Isa/book/1');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].english = {
      text: 'Alpha[[s1]]beta gamma[[s2]]delta.',
      notes: [],
      // 'Alpha[[s'.length lands inside [[s1]]; 'Alpha[[s1]]beta gamma[[s'.length inside [[s2]].
      markers: [{ kind: 'paragraph', n: '', offset: 'Alpha[[s1]]beta gamma[[s'.length }],
      bekker: [{ n: 1, offset: 0, real: true }, { n: 2, offset: 'Alpha[[s'.length, real: true }],
    };

    const { container } = render(Reader, { props: { work: 'Isa', bookNum: 1, bookData: book } });

    await screen.findByText(/Alpha/);
    const prose = container.querySelector('.english-col')!.textContent!;
    expect(prose).not.toMatch(/\[\[|\]\]/);
    expect(prose).toContain('beta gamma');
    expect(container.querySelectorAll('.english-col .para-br')).toHaveLength(1);
  });

  it('never cuts a footnote marker at a tick offset inside it', async () => {
    // In a footnote-bearing column the half-marker also lost its button and
    // the word it annotates.
    window.history.replaceState(null, '', '/EN/book/1?trans=ostwald');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].third = [{
      chapter: '1',
      cont: false,
      text: 'virtue[^1] gamma.',
      bekker: [{ n: 1, offset: 0, real: true }, { n: 2, offset: 'virtue[^'.length, real: true }],
    }];

    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });

    await screen.findByText(/gamma/);
    expect(container.textContent).not.toContain('[^');
    expect(container.querySelector('.fn-anchor')?.textContent).toBe('virtue1');
  });

  it('never cuts a marker at a chapter start inside it', async () => {
    // A chapter's engOffset slices the English too; a cut inside [[s1]] also
    // lost the sidenote from both blocks' rails.
    window.history.replaceState(null, '', '/Isa/book/1');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].greek = [
      { n: 1, text: 'λόγος', tokens: [{ t: 'λόγος', o: 0, k: 'logos' }] },
      { n: 2, text: 'ἀρετή', tokens: [{ t: 'ἀρετή', o: 0, k: 'areth' }] },
    ];
    book.segments[0].english = {
      text: 'Alpha[[s1]]beta gamma.',
      notes: [],
      markers: [],
      bekker: [{ n: 1, offset: 0, real: true }],
    };
    book.segments[0].chapterStarts = [
      { chapter: '1', beforeLine: 1, wordIndex: 0, engOffset: 0, bekker: '1094a' },
      { chapter: '2', beforeLine: 2, wordIndex: 0, engOffset: 'Alpha[[s'.length, bekker: '1094a' },
    ];

    const { container } = render(Reader, { props: { work: 'Isa', bookNum: 1, bookData: book } });

    await screen.findByText(/Alpha/);
    // Each chapter is its own row, with its own English column.
    const cols = [...container.querySelectorAll('.english-col')].map(c => c.textContent!);
    expect(cols).toHaveLength(2);
    expect(cols.join('|')).not.toMatch(/\[\[|\]\]/);
    expect(cols[0]).toContain('Alpha');
    expect(cols[1]).toContain('beta gamma');
  });

  it('keeps chapter starts in order when they fall inside glued markers', async () => {
    // Codex review: a start inside [[s1]] once jumped past the [[s2]] glued to
    // it while the next start, at the head of [[s2]], stayed put. The starts
    // crossed, and [[s2]] fell in two chapters' slices.
    const { fetchSidenotes } = await import('../lib/data');
    vi.mocked(fetchSidenotes).mockResolvedValueOnce({ '1': 'Note one', '2': 'Note two' });
    window.history.replaceState(null, '', '/Isa/book/1');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].greek = [1, 2, 3].map(n => ({ n, text: 'λόγος', tokens: [{ t: 'λόγος', o: 0, k: 'logos' }] }));
    book.segments[0].english = {
      text: 'a[[s1]][[s2]]b gamma.',
      notes: [],
      markers: [],
      bekker: [{ n: 1, offset: 0, real: true }],
    };
    book.segments[0].chapterStarts = [
      { chapter: '1', beforeLine: 1, wordIndex: 0, engOffset: 0, bekker: '1094a' },
      { chapter: '2', beforeLine: 2, wordIndex: 0, engOffset: 'a[['.length, bekker: '1094a' },
      { chapter: '3', beforeLine: 3, wordIndex: 0, engOffset: 'a[[s1]]'.length, bekker: '1094a' },
    ];

    const { container } = render(Reader, { props: { work: 'Isa', bookNum: 1, bookData: book } });

    await screen.findByText(/gamma/);
    await vi.waitFor(() => expect(container.querySelector('.sidenote')).not.toBeNull());
    expect([...container.querySelectorAll('.sidenote')].map(s => s.textContent)).toEqual(['Note one', 'Note two']);
  });

  it('keeps a tick that snaps to the very end of the text', async () => {
    // Codex review: a tick inside a marker that ends the text snapped to
    // text.length, and the last slice's `off < b` dropped it.
    window.history.replaceState(null, '', '/Isa/book/1');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].english = {
      text: 'Alpha[[s1]]',
      notes: [],
      markers: [],
      bekker: [{ n: 1, offset: 0, real: true }, { n: 2, offset: 'Alpha[[s'.length, real: true }],
    };

    const { container } = render(Reader, { props: { work: 'Isa', bookNum: 1, bookData: book } });

    await screen.findByText(/Alpha/);
    expect([...container.querySelectorAll('.english-col .bk-num')].map(b => b.textContent)).toEqual(['1', '2']);
  });

  it('prints an end-of-text tick once when a chapter starts at the end', async () => {
    // The chapter starting at text.length owns the empty slice [len, len);
    // only the slice with text in it keeps the tick.
    window.history.replaceState(null, '', '/Isa/book/1');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].greek = [1, 2].map(n => ({ n, text: 'λόγος', tokens: [{ t: 'λόγος', o: 0, k: 'logos' }] }));
    book.segments[0].english = {
      text: 'Alpha[[s1]]',
      notes: [],
      markers: [],
      bekker: [{ n: 1, offset: 0, real: true }, { n: 2, offset: 'Alpha[[s'.length, real: true }],
    };
    book.segments[0].chapterStarts = [
      { chapter: '1', beforeLine: 1, wordIndex: 0, engOffset: 0, bekker: '1094a' },
      { chapter: '2', beforeLine: 2, wordIndex: 0, engOffset: 'Alpha[[s1]]'.length, bekker: '1094a' },
    ];

    const { container } = render(Reader, { props: { work: 'Isa', bookNum: 1, bookData: book } });

    await screen.findByText(/Alpha/);
    expect([...container.querySelectorAll('.english-col .bk-num')].map(b => b.textContent)).toEqual(['1', '2']);
  });

  // A chapter that opens mid-column names its first line, in the Greek and the English.
  const openingBook = (column: string, lines: number[], start: number, ticks: [number, number][]): BookData => {
    const book: BookData = structuredClone(fixtureBook);
    const seg = book.segments[0];
    seg.column = column;
    seg.greek = lines.map(n => ({ n, text: 'λόγος', tokens: [{ t: 'λόγος', o: 0, k: 'logos' }] }));
    seg.english = {
      text: 'Alpha one. Beta two. Gamma three.',
      notes: [],
      markers: [],
      bekker: ticks.map(([n, offset]) => ({ n, offset, real: true })),
    };
    seg.chapterStarts = [
      { chapter: '1', beforeLine: lines[0], wordIndex: 0, engOffset: 0, bekker: `${column}${lines[0]}` },
      { chapter: '2', beforeLine: start, wordIndex: 0, engOffset: 11, bekker: `${column}${start}` },
    ];
    return book;
  };

  it("labels a chapter's first line with its column letter, in the Greek and the English", async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=rackham');
    const book = openingBook('1a', [14, 15, 16, 17], 16, [[14, 0], [16, 11], [17, 21]]);
    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });
    await screen.findByText(/Alpha/);
    const line = container.querySelector('#L1a-16 .line-num');
    expect(line?.textContent).toBe('a16');
    expect(container.querySelector('#L1a-17 .line-num')?.textContent).toBe('');
    const ticks = [...container.querySelectorAll('.english-col .bk-num')];
    expect(ticks.map(t => t.textContent)).toEqual(['a14', 'a16', '17']);
    expect(ticks[1]).toHaveAttribute('data-bekker-column', '1a');
    expect(ticks[1]).toHaveAttribute('data-bekker-line', '16');
    expect(line).toHaveAttribute('data-bekker-column', '1a');
    expect(line).toHaveAttribute('data-bekker-line', '16');
  });

  it.each([false, true])("labels a chapter's first line in running Greek (B reader: %s)", async b => {
    localStorage.setItem('reader-running-greek', '1');
    window.history.replaceState(null, '', '/EN/book/1?trans=rackham');
    const book = openingBook('1a', [14, 15, 16, 17], 16, [[14, 0], [16, 11], [17, 21]]);
    try {
      const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book, b } });
      await screen.findByText(/Alpha/);
      expect(container.querySelector('#L1a-16 .line-num')?.textContent).toBe('a16');
      expect(container.querySelector('#L1a-17 .line-num')?.textContent).toBe('');
    } finally {
      localStorage.removeItem('reader-running-greek');
    }
  });

  it('adds the English opening tick when the English has none at the chapter start', async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=rackham');
    const book = openingBook('1a', [14, 15, 16, 17], 16, [[14, 0], [17, 21]]);
    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });
    await screen.findByText(/Alpha/);
    const ticks = [...container.querySelectorAll('.english-col .bk-num')];
    expect(ticks.map(t => t.textContent)).toEqual(['a14', 'a16', '17']);
    expect(ticks[1]).toHaveAttribute('data-bekker-column', '1a');
    expect(ticks[1]).toHaveAttribute('data-bekker-line', '16');
    expect(ticks[1]).toHaveAttribute('data-bekker-open');
  });

  // Grok review of #252: the added opening tick dropped the next column's own tick for the same line number.
  it("keeps the next column's tick for the same line number in a joined chapter", async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=rackham');
    const book = openingBook('1a', [14, 15, 16, 17], 16, [[14, 0], [17, 21]]);
    book.segments.push({
      id: 'seg2', column: '1b', greek: [15, 16, 17].map(n => ({ n, text: 'λόγος', tokens: [{ t: 'λόγος', o: 0, k: 'logos' }] })),
      english: { text: 'Delta four. Epsilon five.', notes: [], markers: [], bekker: [
        { n: 15, offset: 0, real: true }, { n: 16, offset: 12, real: true },
      ] },
    });
    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book, b: true } });
    await screen.findByText(/Alpha/);
    const ticks = [...container.querySelectorAll('.english-col .bk-num')]
      .map(t => `${t.getAttribute('data-bekker-column')}:${t.getAttribute('data-bekker-line')}`);
    expect(ticks).toContain('1a:16');
    expect(ticks).toContain('1b:16');
  });

  // Grok's check of that fix: with no English from the opening column, the added tick took the next column's name.
  it("names the opening column on the added tick when that column has no English in the chapter", async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=rackham');
    const book = openingBook('1a', [14, 15, 16, 17], 16, [[14, 0]]);
    book.segments[0].chapterStarts![1].engOffset = book.segments[0].english!.text.length;
    book.segments.push({
      id: 'seg2', column: '1b', greek: [15, 16, 17].map(n => ({ n, text: 'λόγος', tokens: [{ t: 'λόγος', o: 0, k: 'logos' }] })),
      english: { text: 'Delta four. Epsilon five.', notes: [], markers: [], bekker: [
        { n: 15, offset: 0, real: true }, { n: 16, offset: 12, real: true },
      ] },
    });
    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book, b: true } });
    await screen.findByText(/Alpha/);
    const ticks = [...container.querySelectorAll('.english-col .bk-num')]
      .map(t => `${t.getAttribute('data-bekker-column')}:${t.getAttribute('data-bekker-line')}`);
    expect(ticks.filter(t => t === '1a:16')).toHaveLength(1);
    expect(ticks.filter(t => t === '1b:16')).toHaveLength(1);
  });

  it("adds no tick to a chapter the translator opens in the next column", async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=rackham');
    const book = openingBook('1a', [14, 15, 16, 17], 16, [[14, 0], [16, 11]]);
    book.segments[0].chapterStarts![1].engOffset = book.segments[0].english!.text.length;
    book.segments[0].chapterStarts![1].later = true;
    book.segments.push({
      id: 'seg2', column: '1b', greek: [1, 2].map(n => ({ n, text: 'λόγος', tokens: [{ t: 'λόγος', o: 0, k: 'logos' }] })),
      english: { text: 'Delta four. Epsilon five.', notes: [], markers: [], bekker: [{ n: 1, offset: 0, real: true }] },
    });
    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book, b: true } });
    await screen.findByText(/Alpha/);
    const ticks = [...container.querySelectorAll('.english-col .bk-num')]
      .map(t => `${t.getAttribute('data-bekker-column')}:${t.getAttribute('data-bekker-line')}`);
    expect(ticks).toEqual(['1a:14', '1a:16', '1b:1']);
  });

  it("keeps the opening reference with its own words when moved lines open the chapter", async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=rackham');
    const book = openingBook('1a', [14, 15, 16, 17, 20], 16, [[14, 0], [20, 11], [16, 17]]);
    book.segments[0].english!.moved = [{ from: 20, to: 20, before: 16 }];
    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book, b: true } });
    await screen.findByText(/Alpha/);
    expect([...container.querySelectorAll('.english-col .bk-num')].map(t => t.textContent)).toEqual(['a14', '20', 'a16']);
  });

  it('shows the lettered form when the chapter opens on a multiple of five', async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=rackham');
    const book = openingBook('1b', [24, 25, 26], 25, [[24, 0], [25, 11], [26, 21]]);
    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });
    await screen.findByText(/Alpha/);
    expect(container.querySelector('#L1b-25 .line-num')?.textContent).toBe('b25');
    expect([...container.querySelectorAll('.english-col .bk-num')].map(t => t.textContent)).toEqual(['b24', 'b25', '26']);
  });

  it('adds no label when the chapter opens on line 1', async () => {
    window.history.replaceState(null, '', '/EN/book/1?trans=rackham');
    const book = openingBook('1b', [1, 2, 3], 1, [[1, 0], [2, 11], [3, 21]]);
    book.segments[0].chapterStarts = [book.segments[0].chapterStarts![0]];
    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });
    await screen.findByText(/Alpha/);
    expect(container.querySelectorAll('[data-bekker-open]')).toHaveLength(0);
    expect(container.querySelector('#L1b-1 .line-num')?.textContent).toBe('1');
    expect([...container.querySelectorAll('.english-col .bk-num')].map(t => t.textContent)).toEqual(['1', '2', '3']);
  });

  it('prints no number on an empty line that ends its column, and keeps the others', async () => {
    window.history.replaceState(null, '', '/APr/book/1');
    const book = openingBook('1a', [34, 35, 36, 40], 34, [[34, 0]]);
    for (const n of [35, 40]) Object.assign(book.segments[0].greek.find(l => l.n === n)!, { text: '', tokens: [] });
    const { container } = render(Reader, { props: { work: 'APr', bookNum: 1, bookData: book, b: true } });
    await screen.findByText(/Alpha/);
    expect(container.querySelector('#L1a-35 .line-num')?.textContent).toBe('35');
    expect(container.querySelector('#L1a-40 .line-num')?.textContent).toBe('');
  });

  it('leaves a non-Bekker work alone', async () => {
    window.history.replaceState(null, '', '/Isa/book/1');
    const book = openingBook('1a', [14, 15, 16, 17], 16, [[14, 0], [16, 11], [17, 21]]);
    const { container } = render(Reader, { props: { work: 'Isa', bookNum: 1, bookData: book } });
    await screen.findByText(/Alpha/);
    expect(container.querySelectorAll('[data-bekker-open]')).toHaveLength(0);
    expect([...container.querySelectorAll('.english-col .bk-num')].map(t => t.textContent)).toEqual(['14', '16', '17']);
    expect(container.querySelector('#L1a-16 .line-num')?.textContent).toBe('');
  });

  it('snaps ?loc= to the nearest Greek line when the cited line is not a line start', async () => {
    // LSJ cites its own editions' lineation, off by a line or two from ours
    // (docs/spec-lsj-citations.md decision 8), and the link gate lets those
    // through on the strength of this fallback: the column must exist, the
    // exact line need not.
    window.history.replaceState(null, '', '/EN/book/1?loc=1094a:3');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].greek = [
      { n: 1, text: 'λόγος', tokens: [{ t: 'λόγος', o: 0, k: 'logos' }] },
      { n: 4, text: 'ἀρετή', tokens: [{ t: 'ἀρετή', o: 0, k: 'areth' }] },
      { n: 9, text: 'φύσις', tokens: [{ t: 'φύσις', o: 0, k: 'fusis' }] },
    ];
    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });
    await screen.findByText('1094a');
    await vi.waitFor(() => expect(container.querySelector('.greek-line.target')).not.toBeNull());
    expect(container.querySelector('.greek-line.target')!.id).toBe('L1094a-4');
    expect(Element.prototype.scrollIntoView).toHaveBeenCalled();
  });

  it('opens an exact ?loc= line without snapping', async () => {
    window.history.replaceState(null, '', '/EN/book/1?loc=1094a:9');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].greek = [
      { n: 1, text: 'λόγος', tokens: [{ t: 'λόγος', o: 0, k: 'logos' }] },
      { n: 9, text: 'φύσις', tokens: [{ t: 'φύσις', o: 0, k: 'fusis' }] },
    ];
    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book } });
    await screen.findByText('1094a');
    await vi.waitFor(() => expect(container.querySelector('.greek-line.target')).not.toBeNull());
    expect(container.querySelector('.greek-line.target')!.id).toBe('L1094a-9');
  });

  describe('a citation of a line that ends one chapter and begins the next', () => {
    // Ethics 1139a17: "… τὸ οἰκεῖον." closes VI.1 and "Τρία δή ἐστιν …" opens VI.2.
    const splitBook = (): BookData => {
      const book: BookData = structuredClone(fixtureBook);
      book.segments[0].greek = [
        { n: 16, text: 'λόγος', tokens: [{ t: 'λόγος', o: 0, k: 'logos' }] },
        { n: 17, text: 'οἰκεῖον. Τρία', tokens: [{ t: 'οἰκεῖον', o: 0, k: 'oikeion' }, { t: 'Τρία', o: 9, k: 'tria' }] },
        { n: 18, text: 'φύσις', tokens: [{ t: 'φύσις', o: 0, k: 'fusis' }] },
      ];
      book.segments[0].chapterStarts = [
        { chapter: '1', beforeLine: 16, wordIndex: 0, engOffset: 0, bekker: '1094a16' },
        { chapter: '2', beforeLine: 17, wordIndex: 1, engOffset: 5, bekker: '1094a17' },
      ];
      return book;
    };
    afterEach(() => window.scrollTo(0, 0));   // landing scrolls the page, which outlives the test
    // Which line is tinted, and which element the reader scrolled to. `rects`
    // gives every element its own height on the page, so a landing names it.
    const landed = async (address: string, props = {}, book = splitBook()) => {
      window.history.replaceState(null, '', address);
      vi.mocked(Element.prototype.scrollIntoView).mockClear();
      const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book, ...props } });
      const rects = vi.spyOn(Element.prototype, 'getBoundingClientRect').mockImplementation(function (this: Element) {
        return new DOMRect(0, this.id === 'L1094a-17-c' ? 3000 : this.id === 'L1094a-17' ? 2000 : 0, 10, 10);
      });
      await vi.waitFor(() => expect(container.querySelector('.greek-line.target')).not.toBeNull());
      await new Promise(done => setTimeout(done, 20));   // the reader lands on a timer, after the first tint
      rects.mockRestore();
      return { container, tinted: [...container.querySelectorAll('.greek-line.target')].map(el => el.id), scrolledTo: [...vi.mocked(Element.prototype.scrollIntoView).mock.contexts] as Element[] };
    };

    it('opens ?loc= at the chapter that begins there', async () => {
      const { tinted, scrolledTo } = await landed('/EN/book/1?loc=1094a:17');
      expect(tinted).toEqual(['L1094a-17-c']);
      expect(scrolledTo.map(el => el.id)).toEqual(['L1094a-17-c']);
    });

    it('opens a #citation at the chapter that begins there', async () => {
      const { tinted } = await landed('/EN/book/1#1094a17');
      expect(tinted).toEqual(['L1094a-17-c']);
      expect(window.scrollY).toBeGreaterThan(2400);
    });

    it('opens a #citation in the English alone at the second of its two numbers', async () => {
      localStorage.setItem('reader-view', 'english');
      const book = splitBook();
      book.segments[0].english = { ...book.segments[0].english!, text: 'Alpha beta gamma delta.',
        bekker: [{ n: 17, offset: 6, real: true }, { n: 17, offset: 11, real: true }] };
      book.segments[0].chapterStarts![1].engOffset = 11;
      // happy-dom has no layout: only the hidden Greek is without an offsetParent.
      Object.defineProperty(HTMLElement.prototype, 'offsetParent', { configurable: true, get(this: HTMLElement) { return this.closest('.greek-col') ? null : document.body; } });
      try {
        const { container, scrolledTo } = await landed('/EN/book/1?trans=rackham#1094a17', { b: true }, book);
        const ticks = [...container.querySelectorAll('.bk-num[data-cite="1094a17"]')];
        expect(ticks).toHaveLength(2);
        expect(scrolledTo.map(el => ticks.indexOf(el))).toEqual([1]);
      } finally { delete (HTMLElement.prototype as { offsetParent?: unknown }).offsetParent; localStorage.removeItem('reader-view'); }
    });

    it('leaves a search link on the line it names', async () => {
      for (const query of ['hlg=οἰκεῖον', 'hle=virtue', 'hlt=1094a:1']) {
        const { tinted, scrolledTo } = await landed(`/EN/book/1?${query}&loc=1094a:17`);
        expect(tinted, query).toEqual(['L1094a-17']);
        expect(scrolledTo.map(el => el.id), query).toContain('L1094a-17');
        expect(scrolledTo.map(el => el.id), query).not.toContain('L1094a-17-c');
        cleanup();
        expect((await landed(`/EN/book/1?${query}#1094a17`)).tinted, query).toEqual(['L1094a-17']);
        cleanup();
      }
    });

    it('leaves every other line alone', async () => {
      expect((await landed('/EN/book/1?loc=1094a:18')).tinted).toEqual(['L1094a-18']);
    });
  });

  it('sanitizes an inline figure before injecting it', async () => {
    // figures.json is corpus HTML like a footnote, and it went in raw.
    const { fetchFigures } = await import('../lib/data');
    vi.mocked(fetchFigures).mockResolvedValueOnce({
      '2': '<figure class="diagram"><figcaption>Tree</figcaption><img src=x onerror="alert(1)">'
        + '<script>alert(2)</script><div class="pt">Substance</div></figure>',
    });
    window.history.replaceState(null, '', '/Isa/book/1');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].english = {
      text: 'Alpha [[fig2]] gamma.',
      notes: [],
      markers: [],
      bekker: [{ n: 1, offset: 0, real: true }],
    };
    const { container } = render(Reader, { props: { work: 'Isa', bookNum: 1, bookData: book } });
    await screen.findByText(/Alpha/);
    await vi.waitFor(() => expect(container.querySelector('figure.diagram')).not.toBeNull());
    expect(container.querySelector('figure.diagram .pt')!.textContent).toBe('Substance');
    expect(container.querySelector('figure img')).toBeNull();
    expect(container.querySelector('figure script')).toBeNull();
    expect(container.innerHTML).not.toContain('onerror');
  });

  it('keeps existing sidenote and figure inline markers out of rendered prose', async () => {
    window.history.replaceState(null, '', '/Isa/book/1');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].english = {
      text: 'Alpha [[s1]] beta [[fig2]] gamma.',
      notes: [],
      markers: [],
      bekker: [{ n: 1, offset: 0, real: true }],
    };

    const { container } = render(Reader, { props: { work: 'Isa', bookNum: 1, bookData: book } });

    expect(await screen.findByText(/Alpha/)).toBeInTheDocument();
    expect(container.textContent).toContain('Alpha beta gamma.');
    expect(container.textContent).not.toContain('[[s1]]');
    expect(container.textContent).not.toContain('[[fig2]]');
  });

  // A translation's chapter title heads its own column only. John caught the
  // consequence at EN 1094a1: Ostwald heads chapter 1, Ross heads nothing, so
  // in compare view Ross's line 1 sat level with Ostwald's HEADING rather than
  // his first line of prose. Every column without a title of its own owes the
  // titled column an invisible counterweight of the same height.
  it('pushes every untitled column down by a neighbour\'s chapter title', async () => {
    const book: BookData = structuredClone(fixtureBook);
    // Ross (the 'secondary' slot) reads the same chapter beside Ostwald.
    book.segments[0].secondary = [
      {
        chapter: '1',
        cont: false,
        text: 'Ross says virtue beside the same Greek.',
        bekker: [{ n: 1, offset: 0, real: true }],
      },
    ];
    localStorage.setItem('reader-view', 'both');
    localStorage.setItem('reader-trans-EN', 'compare');
    localStorage.setItem('reader-cmpl-EN', 'ostwald');
    localStorage.setItem('reader-cmpr-EN', 'ross');
    window.history.replaceState(null, '', '/EN/book/1');

    const { container } = render(Reader, {
      props: {
        work: 'EN',
        bookNum: 1,
        bookData: book,
        // Only Ostwald heads his chapters; Ross carries no titles at all.
        transTitles: { ostwald: { '1': 'The Good as the Aim of Action' } },
      },
    });
    await screen.findByText(/Ross says virtue/);

    const row = container.querySelector('.seg-row')!;
    const greek = row.querySelector('.greek-col')!;
    const left = row.querySelector('.english-col')!;
    const right = row.querySelector('.overlay-col')!;

    // Ostwald's column shows the real title; his neighbours each carry one
    // hidden copy, so all three columns start their text at the same height.
    expect(left.querySelectorAll('.overlay-chapter-title').length).toBe(1);
    expect(left.querySelector('.overlay-chapter-title')!.className)
      .not.toContain('overlay-chapter-title-gap');
    expect(right.querySelectorAll('.overlay-chapter-title-gap').length).toBe(1);
    expect(right.querySelector('.overlay-chapter-title-gap')!.textContent)
      .toContain('The Good as the Aim of Action');
    expect(greek.querySelectorAll('.overlay-chapter-title-spacer').length).toBe(1);

    // The counterweights are spacing, not text: hidden from the accessibility
    // tree and (via .overlay-chapter-title) skipped by clean-copy.
    expect(right.querySelector('.overlay-chapter-title-gap')!.getAttribute('aria-hidden')).toBe('true');
  });

  it('pushes the Greek and left columns down when only the right column is titled', async () => {
    // The mirror case: Ross on the left, Ostwald on the right. The Greek spacer
    // used to answer to the left column alone, so here it rode a line high.
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].secondary = [
      { chapter: '1', cont: false, text: 'Ross on the left.', bekker: [{ n: 1, offset: 0, real: true }] },
    ];
    localStorage.setItem('reader-view', 'both');
    localStorage.setItem('reader-trans-EN', 'compare');
    localStorage.setItem('reader-cmpl-EN', 'ross');
    localStorage.setItem('reader-cmpr-EN', 'ostwald');
    window.history.replaceState(null, '', '/EN/book/1');

    const { container } = render(Reader, {
      props: {
        work: 'EN',
        bookNum: 1,
        bookData: book,
        transTitles: { ostwald: { '1': 'The Good as the Aim of Action' } },
      },
    });
    await screen.findByText(/Ross on the left/);

    const row = container.querySelector('.seg-row')!;
    const left = row.querySelector('.english-col')!;
    const right = row.querySelector('.overlay-col')!;
    expect(row.querySelectorAll('.greek-col .overlay-chapter-title-spacer').length).toBe(1);
    expect(left.querySelectorAll('.overlay-chapter-title-gap').length).toBe(1);
    expect(right.querySelectorAll('.overlay-chapter-title-gap').length).toBe(0);
    expect(right.querySelectorAll('.overlay-chapter-title').length).toBe(1);
  });

  it('leaves every column flush when no translation heads the chapter', async () => {
    // The paired negative: without it the assertions above would also pass on
    // a build that spaced every row unconditionally.
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].secondary = [
      { chapter: '1', cont: false, text: 'Ross alone.', bekker: [{ n: 1, offset: 0, real: true }] },
    ];
    localStorage.setItem('reader-view', 'both');
    localStorage.setItem('reader-trans-EN', 'compare');
    localStorage.setItem('reader-cmpl-EN', 'ostwald');
    localStorage.setItem('reader-cmpr-EN', 'ross');
    window.history.replaceState(null, '', '/EN/book/1');

    const { container } = render(Reader, {
      props: { work: 'EN', bookNum: 1, bookData: book, transTitles: {} },
    });
    await screen.findByText(/Ross alone/);

    expect(container.querySelectorAll('.overlay-chapter-title').length).toBe(0);
    expect(container.querySelectorAll('.overlay-chapter-title-gap').length).toBe(0);
    expect(container.querySelectorAll('.overlay-chapter-title-spacer').length).toBe(0);
  });
});


describe('Reader level columns', () => {
  beforeEach(() => {
    window.history.replaceState(null, '', '/EN/book/1?trans=ostwald');
    vi.spyOn(window, 'innerWidth', 'get').mockReturnValue(1152);
    // The word-links note shares the box; reader-word-links.test.ts covers the two together.
    localStorage.setItem('reader-word-links-notice', '1');
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    localStorage.removeItem('reader-level');
    localStorage.removeItem('reader-level-notice');
    localStorage.removeItem('reader-word-links-notice');
  });

  async function mountLevelReader(fetches = true, b = true) {
    const { fetchLevel } = await import('../lib/data');
    vi.mocked(fetchLevel).mockReset().mockImplementation(async () => null).mockResolvedValueOnce({
      v: 1, t: { third: { src: 'haiku', a: [['1094a', '1', 0, '1', 2, 'virtue']] } },
    });
    const reader = render(Reader, { props: { work: 'EN', bookData: fixtureBook, b } });
    if (fetches) await vi.waitFor(() => expect(fetchLevel).toHaveBeenCalledExactlyOnceWith('EN', 1));
    await fireEvent(window, new CustomEvent('toggle-settings'));
    return reader.container;
  }

  function expectNoLevelling(container: HTMLElement) {
    expect(container.querySelector('.lc-row, .lc-follower')).toBeNull();
    const columns = container.querySelectorAll<HTMLElement>('.greek-col, .english-col, .lc-content');
    expect(columns.length).toBeGreaterThan(0);
    for (const column of columns) {
      expect(column.style.transform).toBe('');
      expect(column.style.getPropertyValue('animation')).toBe('');
      expect(column.style.getPropertyValue('animation-timeline')).toBe('');
      expect(column.style.getPropertyValue('animation-range')).toBe('');
      expect(column.style.height).toBe('');
      expect(column.style.clipPath).toBe('');
      expect(column.style.getPropertyValue('--lc-height')).toBe('');
      expect(column.style.getPropertyValue('--lc-y')).toBe('');
    }
  }

  // One Greek per chapter: a chapter that crosses a Bekker column, with a paragraph starting in the
  // second, is one row (one curve, no break in the Greek) while levelling is on, and two with it off.
  async function chapterAcrossColumns(level: boolean) {
    const { fetchLevel } = await import('../lib/data');
    vi.mocked(fetchLevel).mockReset().mockImplementation(async () => null).mockResolvedValue({
      v: 1, t: { third: { src: 'haiku', a: [['1094a', '1', 0, '1', 2, 'virtue']] } },
    });
    if (!level) localStorage.setItem('reader-level', '0');
    const first = fixtureBook.segments[0];
    const book: BookData = { book: 1, segments: [first, {
      id: 'seg2', column: '1094b', greek: [{ n: 1, text: 'δεύτερος', tokens: [] }, { n: 2, text: 'τρίτος', tokens: [] }],
      english: { text: 'Second column starts a paragraph.', notes: [], markers: [], paraStart: true,
        bekker: [{ n: 1, offset: 0, real: true }] },
      third: [{ chapter: '1', cont: true, para: true, text: 'Ostwald continues here.',
        bekker: [{ n: 1, offset: 0, real: true }] }],
    }] };
    const { container } = render(Reader, { props: { work: 'EN', bookData: book, b: true } });
    await screen.findByText('Ostwald continues here.');
    if (level) await vi.waitFor(() => expect(fetchLevel).toHaveBeenCalled());
    await new Promise(r => setTimeout(r, 0));
    return container;
  }

  it('renders a chapter that spans two Bekker columns as one row with levelling on, and two with it off', async () => {
    let container = await chapterAcrossColumns(true);
    await vi.waitFor(() => expect(container.querySelectorAll('.seg-row[data-chapter]')).toHaveLength(1));
    const row = container.querySelector<HTMLElement>('.seg-row')!;
    // One Greek column holds both Bekker columns, with their ids and line numbers intact.
    expect(row.querySelectorAll(':scope > .greek-col').length).toBe(1);
    expect(row.querySelectorAll('.greek-col .column-lines')).toHaveLength(2);
    expect(row.querySelector('#col-1094b')).toBeTruthy();
    expect(row.querySelector('.greek-col [id^="L1094b-"]')).toBeTruthy();
    // The English keeps its paragraph break at the join.
    expect(row.querySelectorAll('.english-col .para-br').length).toBeGreaterThan(0);
    cleanup();
    localStorage.removeItem('reader-level');

    container = await chapterAcrossColumns(false);
    expect(container.querySelectorAll('.seg-row[data-chapter]')).toHaveLength(2);
    expect(container.querySelectorAll('.greek-col')).toHaveLength(2);
  });

  it('defaults to on with matching data and settles with zero layout', async () => {
    const container = await mountLevelReader();
    expect(await screen.findByRole('checkbox', { name: 'Level columns' })).toBeChecked();
    expectNoLevelling(container);
  });

  it.each([
    { supportsTimeline: true, greekHeight: 500 },
    { supportsTimeline: false, greekHeight: 800 },
  ])('the English leads, the Greek follows at height $greekHeight with scroll timeline $supportsTimeline',
    async ({ supportsTimeline, greekHeight }) => {
    vi.stubGlobal('CSS', Object.assign(Object.create(CSS), { supports: () => supportsTimeline }));
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function (this: HTMLElement) {
      if (this.matches('.greek-col, .greek-col > .lc-content')) return new DOMRect(80, 0, 400, greekHeight);
      if (this.matches('.english-col, .english-col > .lc-content')) return new DOMRect(544, 0, 400, 600);
      if (this.matches('.line-num')) return new DOMRect(80, 300, 12, 12);
      if (this.matches('.bk-num')) return new DOMRect(950, 300, 12, 12);
      return new DOMRect();
    });
    // a page that scrolls: one that does not is left unlevelled
    vi.spyOn(document.documentElement, 'scrollHeight', 'get').mockReturnValue(4000);
    const container = await mountLevelReader();
    const english = container.querySelector<HTMLElement>('.english-col')!;
    const greek = container.querySelector<HTMLElement>('.greek-col')!;
    const greekContent = greek.querySelector<HTMLElement>('.lc-content')!;
    await vi.waitFor(() => expect(greek).toHaveClass('lc-follower'));
    expect(english).not.toHaveClass('lc-follower');
    for (const marker of [greek.querySelector('.line-num'), english.querySelector('.bk-num')]) {
      expect(marker).toHaveAttribute('data-bekker-column', '1094a');
      expect(marker).toHaveAttribute('data-bekker-line', '1');
    }
    expect(greek).toHaveStyle(`--lc-height: ${Math.max(600, greekHeight)}px`);
    const sheet = document.head.querySelector('style[id^="reader-level-"]');
    if (supportsTimeline) {
      expect(sheet?.textContent).toContain(`@keyframes ${sheet?.id}-0`);
      expect(greekContent.style.getPropertyValue('animation-timeline')).toBe('scroll(root block)');
      expect(greekContent.style.getPropertyValue('animation-range')).toBe(`0px ${Math.max(600, greekHeight)}px`);
    } else {
      expect(sheet).toBeNull();
    }
    // The same opening position applies before a timeline starts and in script mode.
    expect(greek.style.getPropertyValue('--lc-y')).toBe('0px');
    await fireEvent.click(greek.querySelector('.tok') ?? greekContent);
    expect(greek).toHaveClass('lc-follower');
    expect(english).not.toHaveClass('lc-follower');
    await fireEvent.click(english.querySelector('.overlay-prose')!);
    expect(greek).toHaveClass('lc-follower');
    await fireEvent(window, new CustomEvent('toggle-settings'));
    await fireEvent.click(screen.getByRole('checkbox', { name: 'Level columns' }));
    await vi.waitFor(() => expectNoLevelling(container));
    expect(document.head.querySelector('style[id^="reader-level-"]')).toBeNull();
  });

  // The notice under Aa, for a month after Level columns shipped.
  async function mountForNotice() {
    const { fetchLevel } = await import('../lib/data');
    vi.mocked(fetchLevel).mockReset().mockImplementation(async () => null).mockResolvedValueOnce({
      v: 1, t: { third: { src: 'haiku', a: [['1094a', '1', 0, '1', 2, 'virtue']] } },
    });
    const reader = render(Reader, { props: { work: 'EN', bookData: fixtureBook, b: true } });
    await vi.waitFor(() => expect(fetchLevel).toHaveBeenCalledExactlyOnceWith('EN', 1));
    return reader;
  }

  it('shows the notice under Aa until it is dismissed, and not again', async () => {
    const first = await mountForNotice();
    expect(await screen.findByRole('button', { name: 'New in Aa: Level columns' })).toBeInTheDocument();
    await fireEvent.click(screen.getByRole('button', { name: 'Dismiss' }));
    await vi.waitFor(() => expect(first.container.querySelector('.b-new')).toBeNull());
    expect(localStorage.getItem('reader-level-notice')).toBe('1');
    first.unmount();
    const second = await mountForNotice();
    await new Promise(r => setTimeout(r, 50));
    expect(second.container.querySelector('.b-new')).toBeNull();
  });

  it('opens Aa from the notice, which then stays gone', async () => {
    const { container } = await mountForNotice();
    await fireEvent.click(await screen.findByRole('button', { name: 'New in Aa: Level columns' }));
    expect(await screen.findByRole('checkbox', { name: 'Level columns' })).toBeInTheDocument();
    expect(container.querySelector('.b-new')).toBeNull();
    expect(localStorage.getItem('reader-level-notice')).toBe('1');
  });

  it('shows no notice from 6 January 2027', async () => {
    vi.spyOn(Date, 'now').mockReturnValue(Date.UTC(2027, 0, 6));
    const { container } = await mountForNotice();
    await new Promise(r => setTimeout(r, 50));
    expect(container.querySelector('.b-new')).toBeNull();
    vi.mocked(Date.now).mockRestore();
  });

  // The shell's head, with Aa, as the page draws it before the reader mounts.
  function headWithAa(away: boolean) {
    const head = document.createElement('header');
    head.className = away ? 'b-rh b-rh-away' : 'b-rh';
    head.innerHTML = '<button type="button" data-aa>Aa</button>';
    document.body.prepend(head);
    let aa = new DOMRect(1100, away ? -44 : 8, 44, 44);
    const rect = vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function (this: HTMLElement) {
      return this.matches('[data-aa]') ? aa : new DOMRect();
    });
    return { head, moveAa: (r: DOMRect) => { aa = r; }, done: () => { rect.mockRestore(); head.remove(); } };
  }

  it('waits for a bar the shell hid before the reader mounted, and places the notice once it has slid back', async () => {
    const { head, moveAa, done } = headWithAa(true);
    const { container } = await mountForNotice();
    await new Promise(r => setTimeout(r, 50));
    expect(container.querySelector('.b-new')).toBeNull();
    // The bar starts back down: the button is still above the window when the reader hears of it.
    head.classList.remove('b-rh-away');
    window.dispatchEvent(new CustomEvent('reader-head-visibility'));
    await vi.waitFor(() => expect(container.querySelector('.b-new')).not.toBeNull());
    moveAa(new DOMRect(1100, 8, 44, 44));
    head.dispatchEvent(new Event('transitionend'));
    await vi.waitFor(() => expect(container.querySelector<HTMLElement>('.b-new')!.style.top).toBe('62px'));
    expect(container.querySelector<HTMLElement>('.b-new')!.style.right).toBe('12px');
    done();
  });

  it('steps aside while one of the bar\'s menus is open', async () => {
    const { head, done } = headWithAa(false);
    head.insertAdjacentHTML('afterbegin', '<details class="b-bkm"><summary>Book 1</summary><div class="b-menu"></div></details>');
    const { container } = await mountForNotice();
    await vi.waitFor(() => expect(container.querySelector('.b-new')).not.toBeNull());
    head.querySelector('details')!.open = true;
    await vi.waitFor(() => expect(container.querySelector('.b-new')).toBeNull());
    head.querySelector('details')!.open = false;
    await vi.waitFor(() => expect(container.querySelector('.b-new')).not.toBeNull());
    done();
  });

  it('gives focus to Aa when the notice is dismissed', async () => {
    const { done } = headWithAa(false);
    await mountForNotice();
    const dismiss = await screen.findByRole('button', { name: 'Dismiss' });
    dismiss.focus();
    await fireEvent.click(dismiss);
    expect(document.activeElement).toBe(document.querySelector('[data-aa]'));
    done();
  });

  it('shows the meeting-line carets in level mode in Both view only', async () => {
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function (this: HTMLElement) {
      if (this.matches('.greek-col, .greek-col > .lc-content')) return new DOMRect(80, 0, 400, 900);
      if (this.matches('.english-col, .english-col > .lc-content')) return new DOMRect(544, 0, 400, 600);
      if (this.matches('.line-num')) return new DOMRect(80, 300, 12, 12);
      if (this.matches('.bk-num')) return new DOMRect(950, 300, 12, 12);
      return new DOMRect();
    });
    vi.spyOn(document.documentElement, 'scrollHeight', 'get').mockReturnValue(4000);
    const container = await mountLevelReader();
    await vi.waitFor(() => expect(container.querySelector('.greek-col')).toHaveClass('lc-follower'));
    expect(container.querySelectorAll('.lc-caret[aria-hidden="true"]')).toHaveLength(2);
    await fireEvent.click(screen.getByRole('checkbox', { name: 'Level columns' }));
    await vi.waitFor(() => expectNoLevelling(container));
    expect(container.querySelector('.lc-caret')).toBeNull();
  });

  it('reveals a citation and keyboard focus inside the taller Greek clip at 844×390', async () => {
    // A 2 px Greek offset on the row's first lines partly clips the line, at the middle line this geometry was built for.
    window.history.replaceState(null, '', '/EN/book/1?trans=ostwald&lcline=middle#1094a1');
    vi.spyOn(window, 'innerWidth', 'get').mockReturnValue(844);
    vi.spyOn(window, 'innerHeight', 'get').mockReturnValue(500);
    vi.spyOn(document.documentElement, 'clientHeight', 'get').mockReturnValue(390);
    vi.stubGlobal('CSS', Object.assign(Object.create(CSS), { supports: () => false }));
    vi.spyOn(document.documentElement, 'scrollHeight', 'get').mockReturnValue(1500);
    const rowTop = 1000;
    let scroll = 860;
    vi.spyOn(window, 'scrollY', 'get').mockImplementation(() => scroll);
    const jump = vi.spyOn(window, 'scrollTo').mockImplementation((options?: ScrollToOptions | number) => {
      if (typeof options === 'object' && options.top !== undefined) scroll = options.top;
    });
    const translate = (el: Element) =>
      Number.parseFloat(el.closest<HTMLElement>('.greek-col')?.style.getPropertyValue('--lc-y') || '0');
    const computed = window.getComputedStyle.bind(window);
    vi.spyOn(window, 'getComputedStyle').mockImplementation((el, pseudo) => {
      const style = computed(el, pseudo);
      // happy-dom's computed style refuses new properties, so the overrides sit in front of it.
      const over: Record<string, string> = {};
      if (el.matches('.greek-line')) Object.assign(over, { fontSize: '18px', lineHeight: '24px' });
      if (el.matches('.greek-col > .lc-content')) over.transform = `matrix(1, 0, 0, 1, 0, ${translate(el)})`;
      return new Proxy(style, {
        get: (target, key) => {
          if (typeof key === 'string' && key in over) return over[key];
          const value = Reflect.get(target, key);
          return typeof value === 'function' ? value.bind(target) : value;
        },
      });
    });
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function (this: HTMLElement) {
      const y = rowTop - scroll;
      if (this.matches('.greek-col')) return new DOMRect(40, y, 350, 380);
      if (this.matches('.greek-col > .lc-content')) return new DOMRect(40, y + translate(this), 350, 380);
      if (this.matches('.english-col, .english-col > .lc-content')) return new DOMRect(440, y, 350, 90);
      if (this.matches('.line-num')) return new DOMRect(40, y + 8 + translate(this), 12, 12);
      if (this.matches('.bk-num')) return new DOMRect(820, y + 6, 12, 12);
      if (this.matches('.greek-line, .tok')) return new DOMRect(40, y + translate(this), 30, 20);
      return new DOMRect();
    });
    const container = await mountLevelReader();
    const greek = container.querySelector<HTMLElement>('.greek-col')!;
    const citation = greek.querySelector<HTMLElement>('.greek-line')!;
    const token = greek.querySelector<HTMLElement>('.tok')!;
    await vi.waitFor(() => expect(greek).toHaveClass('lc-follower'));
    const shown = (el: HTMLElement) => {
      const rect = el.getBoundingClientRect();
      const clip = greek.getBoundingClientRect();
      return rect.top < Math.min(390, clip.bottom) && rect.bottom > Math.max(60, clip.top);
    };
    await vi.waitFor(() => expect(jump).toHaveBeenCalledWith(expect.objectContaining({ behavior: 'instant' })));
    // The first lines are the row's first pair, so the Greek sits 2 px up from the row's start.
    expect(scroll).toBeCloseTo(783);
    expect(shown(citation)).toBe(true);

    scroll = 851;
    await fireEvent.scroll(window);
    // Focus lands on a partially clipped line. It should move even though some text is visible.
    await vi.waitFor(() => {
      expect(shown(citation)).toBe(true);
      expect(greek.getBoundingClientRect().top - citation.getBoundingClientRect().top).toBeCloseTo(2);
    });
    jump.mockClear();
    token.focus();
    await vi.waitFor(() => expect(jump).toHaveBeenCalledWith(expect.objectContaining({ behavior: 'instant' })));
    expect(scroll).toBeCloseTo(783);
    await fireEvent.scroll(window);
    await vi.waitFor(() => expect(shown(citation)).toBe(true));
    expect(shown(token)).toBe(true);
  });

  it('restores the off preference and clears it on reset', async () => {
    localStorage.setItem('reader-level', '0');
    const container = await mountLevelReader();
    expect(await screen.findByRole('checkbox', { name: 'Level columns' })).not.toBeChecked();
    expectNoLevelling(container);
    await fireEvent.click(screen.getByRole('button', { name: /^Reset$/ }));
    const checkbox = screen.getByRole('checkbox', { name: 'Level columns' });
    expect(checkbox).toBeChecked();
    expect(localStorage.getItem('reader-level')).toBeNull();
    await fireEvent.click(checkbox);
    expect(localStorage.getItem('reader-level')).toBe('0');
  });

  it('starts off under reduced motion, stores only a choice that differs, and resets to off', async () => {
    vi.mocked(window.matchMedia).mockImplementation((query: string) => ({
      matches: query.includes('prefers-reduced-motion'), media: query, onchange: null,
      addListener: vi.fn(), removeListener: vi.fn(), addEventListener: vi.fn(), removeEventListener: vi.fn(), dispatchEvent: vi.fn(),
    }) as unknown as MediaQueryList);
    try {
      const container = await mountLevelReader();
      const checkbox = await screen.findByRole('checkbox', { name: 'Level columns' });
      expect(checkbox).not.toBeChecked();
      expectNoLevelling(container);
      expect(localStorage.getItem('reader-level')).toBeNull();
      await fireEvent.click(checkbox);
      expect(localStorage.getItem('reader-level')).toBe('1');
      await fireEvent.click(screen.getByRole('button', { name: /^Reset$/ }));
      expect(screen.getByRole('checkbox', { name: 'Level columns' })).not.toBeChecked();
      expect(localStorage.getItem('reader-level')).toBeNull();
    } finally {
      vi.mocked(window.matchMedia).mockImplementation((query: string) => ({
        matches: false, media: query, onchange: null,
        addListener: vi.fn(), removeListener: vi.fn(), addEventListener: vi.fn(), removeEventListener: vi.fn(), dispatchEvent: vi.fn(),
      }) as unknown as MediaQueryList);
    }
  });

  it('levels in the desktop layout too, with its switch in the settings sidebar', async () => {
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function (this: HTMLElement) {
      if (this.matches('.greek-col, .greek-col > .lc-content')) return new DOMRect(80, 0, 400, 500);
      if (this.matches('.english-col, .english-col > .lc-content')) return new DOMRect(544, 0, 400, 600);
      if (this.matches('.tok')) return new DOMRect(100, 250, 30, 20);
      return new DOMRect();
    });
    vi.spyOn(Range.prototype, 'getBoundingClientRect').mockReturnValue(new DOMRect(560, 300, 40, 20));
    vi.spyOn(document.documentElement, 'scrollHeight', 'get').mockReturnValue(4000);
    const container = await mountLevelReader(true, false);
    const greek = container.querySelector<HTMLElement>('.greek-col')!;
    await vi.waitFor(() => expect(greek).toHaveClass('lc-follower'));
    const sidebar = document.querySelector<HTMLElement>('.settings-sidebar')!;
    const toggle = within(sidebar).getByRole('checkbox', { name: 'Level columns' });
    expect(toggle).toBeChecked();
    await fireEvent.click(toggle);
    expect(localStorage.getItem('reader-level')).toBe('0');
    await vi.waitFor(() => expectNoLevelling(container));
  });

  it.each([
    ['greek', '?view=greek'],
    ['compare', '?trans=compare'],
  ])('leaves columns alone in %s mode', async (mode, query) => {
    window.history.replaceState(null, '', `/EN/book/1${query}`);
    const container = await mountLevelReader(mode !== 'greek');
    expect(container.querySelector(mode === 'greek' ? '.view-greek' : '.trans-compare')).toBeInTheDocument();
    // Greek only: the anchors are not even fetched.
    if (mode === 'greek') expect((await import('../lib/data')).fetchLevel).not.toHaveBeenCalled();
    expect(screen.queryByRole('checkbox', { name: 'Level columns' })).toBeNull();
    expectNoLevelling(container);
  });
});

it('B rereads the settled viewport on mount before opening Aa', async () => {
  const width = vi.spyOn(window, 'innerWidth', 'get').mockReturnValueOnce(980).mockReturnValue(844);
  render(Reader, { props: { work: 'EN', bookNum: 1, bookData: fixtureBook, b: true } });
  // The first read belongs to script init; mount must read the settled width.
  expect(width.mock.calls.length).toBeGreaterThanOrEqual(2);
  await fireEvent(window, new CustomEvent('toggle-settings'));
  expect(screen.queryByRole('group', { name: 'Word panel' })).toBeNull();
});

it('B refreshes the viewport whenever Aa or the translation picker opens', async () => {
  const width = vi.spyOn(window, 'innerWidth', 'get').mockReturnValue(1440);
  const picker = document.createElement('button');
  picker.dataset.readerPicker = '';
  document.body.append(picker);
  try {
    render(Reader, { props: { work: 'EN', bookNum: 1, bookData: fixtureBook, b: true } });
    await fireEvent(window, new CustomEvent('toggle-settings'));
    expect(screen.getByRole('group', { name: 'Word panel' })).toBeTruthy();
    await fireEvent(window, new CustomEvent('toggle-settings'));
    width.mockReturnValue(844);
    await fireEvent(window, new CustomEvent('toggle-settings'));
    expect(screen.queryByRole('group', { name: 'Word panel' })).toBeNull();
    width.mockReturnValue(390);
    width.mockClear();
    await fireEvent.click(picker);
    // Placement reads innerWidth once for this button; opening also refreshes vw.
    expect(width.mock.calls.length).toBeGreaterThanOrEqual(2);
    expect(screen.queryByRole('group', { name: 'Text and view settings' })).toBeNull();
  } finally { picker.remove(); }
});

describe('B reader fonts', () => {
  let cssLoadingDisabled: boolean;
  let disabledLoadingSucceeds: boolean;
  beforeEach(() => {
    const settings = (window as unknown as Window).happyDOM.settings;
    cssLoadingDisabled = settings.disableCSSFileLoading;
    disabledLoadingSucceeds = settings.handleDisabledFileLoadingAsSuccess;
    settings.disableCSSFileLoading = true;
    settings.handleDisabledFileLoadingAsSuccess = true;
  });

  afterEach(() => {
    localStorage.removeItem('reader-gfont');
    localStorage.removeItem('reader-efont');
    localStorage.removeItem('reader-full-greek');
    localStorage.removeItem('reader-running-greek');
    document.querySelectorAll('link[data-reader-font]').forEach((link) => link.remove());
    const settings = (window as unknown as Window).happyDOM.settings;
    settings.disableCSSFileLoading = cssLoadingDisabled;
    settings.handleDisabledFileLoadingAsSuccess = disabledLoadingSucceeds;
  });

  it('shows Greek choices in order, then the English font row, and loads faces only when picked', async () => {
    const { container } = render(Reader, { props: { work: 'EN', bookData: fixtureBook, b: true } });
    await fireEvent(window, new CustomEvent('toggle-settings'));
    const greek = screen.getByRole('group', { name: 'Greek font' });
    const english = screen.getByRole('group', { name: 'English font' });
    expect(within(greek).getAllByRole('button').map((button) => button.textContent?.trim()))
      .toEqual(['Literata αβγ', 'Gentium αβγ', 'Cardo αβγ']);
    expect(greek.previousElementSibling).toHaveClass('b-mk');
    expect(greek.previousElementSibling).toHaveTextContent('Greek font');
    expect(greek.nextElementSibling).toHaveClass('b-mk');
    expect(greek.nextElementSibling).toHaveTextContent('English font');
    expect(greek.nextElementSibling?.nextElementSibling).toBe(english);
    expect(english).toHaveClass('b-seg', 'wide');
    expect(within(english).getAllByRole('button').map((button) => button.textContent?.trim()))
      .toEqual(['Gentium Abc', 'Literata Abc', 'EB Garamond Abc']);
    expect(document.querySelector('link[data-reader-font]')).toBeNull();
    const body = container.querySelector('.reader-body');
    expect(body).toHaveAttribute('data-gfont', 'gentium');
    expect(body).toHaveAttribute('data-efont', 'gentium');

    await fireEvent.click(within(greek).getByRole('button', { name: 'Cardo αβγ' }));
    await fireEvent.click(within(english).getByRole('button', { name: 'EB Garamond Abc' }));
    expect(body).toHaveAttribute('data-gfont', 'cardo');
    expect(body).toHaveAttribute('data-efont', 'garamond');
    expect(localStorage.getItem('reader-gfont')).toBe('cardo');
    expect(localStorage.getItem('reader-efont')).toBe('garamond');
    expect(document.querySelector('link[data-reader-font="cardo"]')).toHaveAttribute('href',
      'https://fonts.googleapis.com/css2?family=Cardo:ital,wght@0,400;0,700;1,400&display=swap');
    expect(document.querySelector('link[data-reader-font="garamond"]')).toHaveAttribute('href',
      'https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,600;1,400&display=swap');

    await fireEvent.click(screen.getByRole('button', { name: /Reset/ }));
    expect(body).toHaveAttribute('data-gfont', 'gentium');
    expect(body).toHaveAttribute('data-efont', 'gentium');
    expect(localStorage.getItem('reader-gfont')).toBeNull();
    expect(localStorage.getItem('reader-efont')).toBeNull();
  });

  it('renders typography at display time, copies it without the dash joiner, and leaves the data alone', async () => {
    const book = structuredClone(fixtureBook);
    const original = "\"Don't\" stop  —\"yes\".";
    book.segments[0].third[0].text = original;
    const { container } = render(Reader, { props: { work: 'EN', bookData: book, b: true } });
    const prose = [...container.querySelectorAll<HTMLElement>('.b-ec .bk-seg')].find(el => el.textContent!.includes('stop'))!;
    expect(prose.textContent).toContain('“Don’t” stop\u2060—“yes”.');
    const range = document.createRange();
    range.selectNodeContents(prose);
    const selection = window.getSelection()!;
    selection.removeAllRanges();
    selection.addRange(range);
    const setData = vi.fn();
    await fireEvent.copy(prose, { clipboardData: { setData } });
    expect(setData).toHaveBeenCalledWith('text/plain', expect.stringContaining('“Don’t” stop—“yes”.'));
    expect(setData.mock.calls[0][1]).not.toContain('\u2060');
    selection.removeAllRanges();
    expect(book.segments[0].third[0].text).toBe(original);
  });

  it('leaves a copy with no dash joiner to the browser, edge spaces and all', async () => {
    const book = structuredClone(fixtureBook);
    book.segments[0].third[0].text = 'plain words here';
    const { container } = render(Reader, { props: { work: 'EN', bookData: book, b: true } });
    const prose = [...container.querySelectorAll<HTMLElement>('.b-ec .bk-seg')].find(el => el.textContent!.includes('plain'))!;
    const range = document.createRange();
    range.selectNodeContents(prose);
    const selection = window.getSelection()!;
    selection.removeAllRanges();
    selection.addRange(range);
    const setData = vi.fn();
    await fireEvent.copy(prose, { clipboardData: { setData } });
    expect(setData).not.toHaveBeenCalled();
    selection.removeAllRanges();
  });

  it('saves full Greek lines and resets the setting', async () => {
    const { unmount } = render(Reader, { props: { work: 'EN', bookData: fixtureBook, b: true } });
    await fireEvent(window, new CustomEvent('toggle-settings'));
    await fireEvent.click(screen.getByLabelText('Full Greek lines'));
    expect(localStorage.getItem('reader-full-greek')).toBe('1');
    unmount();
    render(Reader, { props: { work: 'EN', bookData: fixtureBook, b: true } });
    await fireEvent(window, new CustomEvent('toggle-settings'));
    expect(screen.getByLabelText('Full Greek lines')).toBeChecked();
    await fireEvent.click(screen.getByRole('button', { name: /Reset/ }));
    expect(screen.getByLabelText('Full Greek lines')).not.toBeChecked();
    expect(localStorage.getItem('reader-full-greek')).toBeNull();
  });

  it('keeps Bekker lines by default and runs them together, with chits, only when asked', async () => {
    const { container, unmount } = render(Reader, { props: { work: 'EN', bookData: fixtureBook, b: true } });
    const body = container.querySelector('.reader-body')!;
    expect(body).not.toHaveClass('running-greek');
    expect(container.querySelector('.b-chit')).toBeNull();
    await fireEvent(window, new CustomEvent('toggle-settings'));
    const layout = screen.getByRole('group', { name: 'Greek lines' });
    expect(within(layout).getByRole('button', { name: 'Line by line' })).toHaveAttribute('aria-pressed', 'true');
    await fireEvent.click(within(layout).getByRole('button', { name: 'Continuous prose' }));
    expect(within(layout).getByRole('button', { name: 'Continuous prose' })).toHaveAttribute('aria-pressed', 'true');
    expect(body).toHaveClass('running-greek');
    expect(localStorage.getItem('reader-running-greek')).toBe('1');
    // Full Greek lines means nothing while the lines run together.
    expect(screen.queryByLabelText('Full Greek lines')).toBeNull();
    // A chit for every numbered line, as cited: the column's letter and the line.
    const numbered = [...container.querySelectorAll('.b-gc .b-gl')].filter(g => g.querySelector('.b-ln')!.textContent);
    expect(numbered.length).toBeGreaterThan(0);
    for (const g of numbered) expect(g.querySelector('.b-chit')?.getAttribute('data-chit')).toMatch(/^[ab]\d+[a-z]?$/);
    // The chit carries no text, so a copied passage never holds it; each line
    // opens with a real space so copied lines keep their words apart.
    expect(container.querySelector('.b-chit')!.textContent).toBe('');
    expect(container.querySelector('.b-gc .b-gl')!.textContent!.endsWith(' ')).toBe(true);
    unmount();
    const again = render(Reader, { props: { work: 'EN', bookData: fixtureBook, b: true } });
    expect(again.container.querySelector('.reader-body')).toHaveClass('running-greek');
    await fireEvent(window, new CustomEvent('toggle-settings'));
    await fireEvent.click(screen.getByRole('button', { name: /Reset/ }));
    expect(again.container.querySelector('.reader-body')).not.toHaveClass('running-greek');
    expect(localStorage.getItem('reader-running-greek')).toBeNull();
  });

  it('cites the line a running-Greek selection ends on, not the next, when it stops between lines', async () => {
    // The space between two run-together lines belongs to the line it ends.
    // When it opened the next line instead, a selection released in the gap
    // cited (and the desktop painted) a line none of whose words it held.
    localStorage.setItem('reader-running-greek', '1');
    const book: BookData = structuredClone(fixtureBook);
    book.segments[0].greek = [
      { n: 1, text: 'λόγος ἀρετή', tokens: [{ t: 'λόγος', o: 0, k: 'logos' }, { t: 'ἀρετή', o: 6, k: 'areth' }] },
      { n: 2, text: 'ψυχή', tokens: [{ t: 'ψυχή', o: 0, k: 'psuxh' }] },
    ];
    const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book, b: true } });
    const first = container.querySelector<HTMLElement>('#L1094a-1')!;
    const toks = first.querySelectorAll('.tok');
    const last = toks[toks.length - 1];
    // The text node holding the one space between the two lines, wherever it sits.
    const walker = document.createTreeWalker(container.querySelector('.b-gc')!, NodeFilter.SHOW_TEXT);
    let gap: Node | null = null;
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      if (n.textContent === ' ' && (last.compareDocumentPosition(n) & Node.DOCUMENT_POSITION_FOLLOWING)
        && (n.parentNode as HTMLElement).classList.contains('greek-line')) { gap = n; break; }
    }
    expect(gap).not.toBeNull();
    const range = document.createRange();
    range.setStart(toks[0].firstChild!, 0);
    range.setEnd(gap!, 1);
    const selection = window.getSelection()!;
    selection.removeAllRanges();
    selection.addRange(range);
    const setData = vi.fn();
    await fireEvent.copy(first, { clipboardData: { setData } });
    expect(setData).toHaveBeenCalled();
    const copied = setData.mock.calls[0][1] as string;
    expect(copied).toMatch(/1094a1\)$/);
    expect(copied).not.toContain('1094a2');
    selection.removeAllRanges();
  });

  it('restores and loads saved Cardo and EB Garamond faces once', async () => {
    localStorage.setItem('reader-gfont', 'cardo');
    localStorage.setItem('reader-efont', 'garamond');
    const { container } = render(Reader, { props: { work: 'EN', bookData: fixtureBook, b: true } });
    expect(container.querySelector('.reader-body')).toHaveAttribute('data-gfont', 'cardo');
    expect(container.querySelector('.reader-body')).toHaveAttribute('data-efont', 'garamond');
    expect(document.querySelectorAll('link[data-reader-font]')).toHaveLength(2);
    await fireEvent(window, new CustomEvent('toggle-settings'));
    await fireEvent.click(screen.getByRole('button', { name: 'Cardo αβγ' }));
    await fireEvent.click(screen.getByRole('button', { name: 'EB Garamond Abc' }));
    expect(document.querySelectorAll('link[data-reader-font]')).toHaveLength(2);
  });

  it('adds no link for a face a stylesheet on the page already provides', async () => {
    const own = document.createElement('link');
    own.rel = 'stylesheet';
    own.href = '/fonts/fonts.css';
    own.dataset.readerFont = 'cardo garamond';
    document.head.append(own);
    localStorage.setItem('reader-gfont', 'cardo');
    const { container } = render(Reader, { props: { work: 'EN', bookData: fixtureBook, b: true } });
    expect(container.querySelector('.reader-body')).toHaveAttribute('data-gfont', 'cardo');
    await fireEvent(window, new CustomEvent('toggle-settings'));
    await fireEvent.click(screen.getByRole('button', { name: 'EB Garamond Abc' }));
    expect(container.querySelector('.reader-body')).toHaveAttribute('data-efont', 'garamond');
    expect([...document.querySelectorAll('link[data-reader-font]')]).toEqual([own]);
  });

  it('removes the retired didot preference when restoring Gentium', () => {
    localStorage.setItem('reader-gfont', 'didot');
    const { container } = render(Reader, { props: { work: 'EN', bookData: fixtureBook, b: true } });
    expect(container.querySelector('.reader-body')).toHaveAttribute('data-gfont', 'gentium');
    expect(localStorage.getItem('reader-gfont')).toBeNull();
    expect(document.querySelector('link[data-reader-font]')).toBeNull();
  });
});

it.each([false, true])('B joins column rows unless primary starts a paragraph (%s)', async (paraStart) => {
  const { fetchBook } = await import('../lib/data');
  const book: BookData = {
    book: 1,
    segments: [fixtureBook.segments[0], {
      id: 'seg2', column: '1094b',
      greek: [{ n: 1, text: 'δεύτερος', tokens: [] }],
      english: { text: 'Continued English.', notes: [], markers: [],
        bekker: [{ n: 1, offset: 0, real: true }], ...(paraStart ? { paraStart: true } : {}) },
    }],
  };
  vi.mocked(fetchBook).mockResolvedValueOnce(book);
  window.history.replaceState(null, '', '/EN/1?trans=rackham');
  const { container } = render(Reader, { props: { work: 'EN', bookNum: 1, b: true } });
  await screen.findByText('Continued English.');
  expect(container.querySelectorAll('.b-row')).toHaveLength(paraStart ? 2 : 1);
  expect([...container.querySelectorAll('.b-ln.col')].map(el => el.textContent)).toEqual(['1094a', '1094b']);
  expect(container.querySelector('#L1094b-1')).toBeTruthy();
  if (!paraStart) {
    const row = container.querySelector('.b-row')!;
    expect(row.querySelectorAll('.b-ln.col')).toHaveLength(2);
    expect(row.querySelectorAll('.english-col .overlay-prose')).toHaveLength(1);
    expect(row.querySelector('.para-br')).toBeNull();
    expect(row.querySelector('.english-col')?.textContent).toContain('here. 1094bContinued');
  }
});

it.each([700, 701])('B keeps column anchors and responsive ticks in English view at %spx', async (width) => {
  vi.spyOn(window, 'innerWidth', 'get').mockReturnValue(width);
  localStorage.setItem('reader-view', 'english');
  window.history.replaceState(null, '', '/EN/1?trans=rackham');
  const book: BookData = { book: 1, segments: [fixtureBook.segments[0], {
    id: 'seg2', column: '1094b', greek: [{ n: 1, text: 'δεύτερος', tokens: [] }],
    english: { text: 'Continued.', notes: [], markers: [], bekker: [
      { n: 1, offset: 0, real: true }, { n: 5, offset: 4, real: false },
    ] },
  }] };
  try {
    const { container } = render(Reader, { props: { work: 'EN', bookData: book, b: true } });
    await screen.findByText('Cont');
    expect(container.querySelectorAll('.b-row')).toHaveLength(1);
    expect(container.querySelectorAll('#col-1094b')).toHaveLength(1);
    const tick = container.querySelector('.english-col #col-1094b')!;
    expect(tick.classList.contains('col-num')).toBe(true);
    expect(tick.textContent).toBe(width > 700 ? '1094b' : '1');
    expect(container.querySelectorAll('.english-col .segment[id]')).toHaveLength(1);
  } finally {
    localStorage.removeItem('reader-view');
  }
});

// Review, 15 Nov: a joined column whose English starts after line 1, or has no
// tick at all, had no #col- target in English view, so links to it went nowhere.
it.each([
  ['starts at line 5', [{ n: 5, offset: 4, real: true }], '.english-col .bk-num#col-1094b'],
  ['has no tick', [], '.english-col .col-anchor#col-1094b'],
] as const)('B English view keeps a link target for a joined column whose English %s', async (_label, bekker, where) => {
  localStorage.setItem('reader-view', 'english');
  window.history.replaceState(null, '', '/EN/1?trans=rackham');
  const book: BookData = { book: 1, segments: [fixtureBook.segments[0], {
    id: 'seg2', column: '1094b', greek: [{ n: 1, text: 'δεύτερος', tokens: [] }],
    english: { text: 'Continued English.', notes: [], markers: [], bekker: [...bekker] },
  }] };
  try {
    const { container } = render(Reader, { props: { work: 'EN', bookData: book, b: true } });
    await screen.findByText(/English\./);
    expect(container.querySelectorAll('.b-row')).toHaveLength(1);
    expect(container.querySelectorAll('#col-1094b')).toHaveLength(1);
    expect(container.querySelector(where)).toBeTruthy();
    // The scroll spy reads each shown tick's own column and line.
    if (bekker.length) expect(container.querySelector('#col-1094b')).toHaveAttribute('data-cite', '1094b5');
  } finally {
    localStorage.removeItem('reader-view');
  }
});

// Fyfe's Poetics prints 1456a7-10 in 1455b and numbers only the 10: English only, #1456a7 went to the top of 1456a.
it('B English view opens a moved line that has no number at its run', async () => {
  localStorage.setItem('reader-view', 'english');
  window.history.replaceState(null, '', '/EN/1?trans=rackham#1094b7');
  const line = (n: number) => ({ n, text: 'λόγος', tokens: [] });
  const book: BookData = { book: 1, segments: [
    { ...fixtureBook.segments[0], greek: [line(1), line(33)], english: { text: 'First. Moved words. Then.', notes: [], markers: [],
      bekker: [{ n: 1, offset: 0, real: true }, { n: 10, offset: 7, real: true, column: '1094b' }], moved: [{ from: 7, to: 10, before: 33, column: '1094b' }] } },
    { id: 'seg2', column: '1094b', greek: [line(1), line(7), line(10), line(11)], english: { text: 'Next column.', notes: [], markers: [],
      bekker: [{ n: 1, offset: 0, real: true }], moved: [], away: [{ from: 7, to: 10, column: '1094a' }] } },
  ] };
  const went: (string | undefined)[] = [];
  const spy = vi.spyOn(Element.prototype, 'scrollIntoView').mockImplementation(function (this: Element) { went.push((this as HTMLElement).dataset.cite ?? this.id); });
  // The test page has no layout: the Greek is hidden in this view, the English is not.
  Object.defineProperty(HTMLElement.prototype, 'offsetParent', { configurable: true, get(this: HTMLElement) { return this.closest('.greek-col') ? null : document.body; } });
  try {
    render(Reader, { props: { work: 'EN', bookData: book, b: true } });
    await vi.waitFor(() => expect(went).toEqual(['1094b10']));
  } finally { spy.mockRestore(); delete (HTMLElement.prototype as { offsetParent?: unknown }).offsetParent; localStorage.removeItem('reader-view'); window.history.replaceState(null, '', '/'); }
});

it.each([false, true])('B Compare breaks when an overlay starts a paragraph (%s)', async (para) => {
  window.history.replaceState(null, '', '/EN/1?trans=compare');
  localStorage.setItem('reader-cmpl-EN', 'rackham');
  localStorage.setItem('reader-cmpr-EN', 'ross');
  const book: BookData = { book: 1, segments: [
    { ...fixtureBook.segments[0], ross: [{ chapter: '1', cont: false, text: 'Ross starts.', bekker: [{ n: 1, offset: 0, real: true }] }] },
    { id: 'seg2', column: '1094b', greek: [{ n: 1, text: 'δεύτερος', tokens: [] }],
      english: { text: 'Primary continues.', notes: [], markers: [], bekker: [{ n: 1, offset: 0, real: true }] },
      ross: [{ chapter: '1', cont: true, text: 'Ross continues.', ...(para ? { para: true } : {}), bekker: [{ n: 1, offset: 0, real: true }] }],
    },
  ] };
  try {
    const { container } = render(Reader, { props: { work: 'EN', bookData: book, b: true } });
    await screen.findByText('Ross continues.');
    expect(container.querySelectorAll('.b-row')).toHaveLength(para ? 2 : 1);
    expect(container.querySelectorAll('.english-col .overlay-prose')).toHaveLength(para ? 2 : 1);
    expect(container.querySelectorAll('.overlay-col .overlay-prose')).toHaveLength(para ? 2 : 1);
  } finally {
    localStorage.removeItem('reader-cmpl-EN');
    localStorage.removeItem('reader-cmpr-EN');
  }
});

// EN 1144b and 1158a: the Greek of the old chapter runs a few words into the column, and the translator
// opens the new one at its first word. The column's only piece is the new chapter's, printed once.
it.each([true, false])('prints a chapter opening once when the translation breaks at the column and the Greek runs over (levelling %s)', async (level) => {
  window.history.replaceState(null, '', '/EN/1');
  localStorage.setItem('reader-trans-EN', 'ostwald');
  if (!level) localStorage.setItem('reader-level', '0');
  const tok = (t: string, o: number) => ({ t, o, k: t });
  const book: BookData = { book: 1, segments: [
    { ...fixtureBook.segments[0], third: [{ chapter: '1', cont: false, text: 'The old chapter ends here.', bekker: [{ n: 1, offset: 0, real: true }] }] },
    { id: 'seg2', column: '1094b', greek: [{ n: 1, text: 'πέρας ἀρχή', tokens: [tok('πέρας', 0), tok('ἀρχή', 6)] }],
      chapterStarts: [{ chapter: '2', beforeLine: 1, wordIndex: 1, engOffset: 4, bekker: '1094b1' }],
      english: { text: 'End. Start.', notes: [], markers: [], bekker: [{ n: 1, offset: 0, real: true }] },
      third: [{ chapter: '2', cont: false, text: 'The new chapter opens here.', bekker: [{ n: 1, offset: 0, real: true }] }],
    } as BookData['segments'][number],
  ] };
  try {
    const { container } = render(Reader, { props: { work: 'EN', bookData: book, b: true } });
    await screen.findAllByText(/The new chapter opens here\./);
    const text = [...container.querySelectorAll('.english-col .bk-seg, .overlay-col .bk-seg')].map(e => e.textContent).join(' ');
    expect(text.match(/The new chapter opens here\./g)).toHaveLength(1);
    expect(text).toContain('The old chapter ends here.');
    expect(container.querySelector('.seg-row[data-chapter="2"]')?.textContent).toContain('The new chapter opens here.');
    // The Greek is whole: the run-over words stand with the old chapter.
    expect([...container.querySelectorAll('.greek-col .tok')].filter(e => /πέρας|ἀρχή/.test(e.textContent ?? ''))).toHaveLength(2);
  } finally { localStorage.removeItem('reader-level'); localStorage.removeItem('reader-trans-EN'); }
});
