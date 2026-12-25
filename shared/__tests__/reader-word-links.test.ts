// The word-links switch in the reader: off it changes nothing, on it takes the first tap.
import { cleanup, fireEvent, render, screen } from '@testing-library/svelte';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { BookData } from '../lib/data';
import type { WordLinkData } from '../lib/word-links';

const tok = (t: string) => ({ t, o: 0, k: t });
const book: BookData = { book: 1, segments: [{
  id: '1:1094a', column: '1094a',
  greek: [{ n: 1, text: 'Πᾶσα τέχνη', tokens: [tok('Πᾶσα'), tok('τέχνη')] }, { n: 2, text: 'δοκεῖ.', tokens: [tok('δοκεῖ')] }],
  english: { text: 'Every art and every inquiry.', notes: [], markers: [], bekker: [{ n: 1, offset: 0, real: true }] },
  chapterStarts: [{ chapter: '1', beforeLine: 1, wordIndex: 0, engOffset: 0, bekker: '1094a1' }],
  third: [{ chapter: '1', cont: false, text: 'Every art[^1.1] seems good.', bekker: [{ n: 1, offset: 0, real: true }] }],
}] } as unknown as BookData;
const file: WordLinkData = { v: 1, work: 'EN', book: 1, translation: 'ostwald', groups: [{ chapters: ['1'], words: [4], units: [
  [[['1094a1', 0, 'Πᾶσα']], [[0, 'Every']], [], []],
  [[['1094a1', 1, 'τέχνη']], [[1, 'art']], [], []],
  [[['1094a2', 0, 'δοκεῖ']], [[2, 'seems']], [], []],
] }] };

vi.mock('../lib/data', async (original) => ({
  ...(await original<typeof import('../lib/data')>()),
  fetchChapters: vi.fn(async () => ({ '1': [{ chapter: '1', column: '1094a', line: '1', bekker: '1094a' }] })),
  fetchQuotations: vi.fn(async () => []),
  fetchLevel: vi.fn(async () => null),
  fetchWordLinks: vi.fn(async () => null),
}));
import * as data from '../lib/data';
import Reader from '../components/Reader.svelte';
import { WORKS } from '../lib/works';

const ANCHORS = { v: 1, t: { third: { src: 'haiku', a: [['1094a', '1', 0, '1', 2, 'art']] } } } as unknown as data.LevelData;

async function mount(store: Record<string, string> = {}, props = {}) {
  for (const [k, v] of Object.entries(store)) localStorage.setItem(k, v);
  const r = render(Reader, { props: { work: 'EN', bookNum: 1, bookData: book, b: true, ...props } });
  await new Promise((done) => setTimeout(done, 40));
  return r.container;
}
const body = (c: HTMLElement) => c.querySelector<HTMLElement>('.reader-body')!;
const greek = (c: HTMLElement, i: number) => c.querySelectorAll<HTMLElement>('.greek-col .tok')[i];
const lit = (c: HTMLElement) => [...c.querySelectorAll('[data-wl]')].map((e) => e.textContent);
const settings = () => fireEvent(window, new CustomEvent('toggle-settings'));
const ON = { 'reader-word-links': '1', 'reader-trans-EN': 'ostwald' };

describe('Reader word links', () => {
  // The page under test is Book 1, whichever books the site lists as ready.
  const ostwald = WORKS.find((w) => w.id === 'EN')!.translations.find((t) => t.id === 'ostwald')!;
  const listed = ostwald.wordLinks!;
  afterEach(() => { ostwald.wordLinks = listed; });
  beforeEach(() => {
    ostwald.wordLinks = [1];
    localStorage.clear();
    window.history.replaceState(null, '', '/EN/book/1');
    vi.mocked(data.fetchWordLinks).mockReset().mockResolvedValue(file);
    vi.mocked(data.fetchLevel).mockReset().mockResolvedValue(null);
  });
  afterEach(() => { cleanup(); localStorage.clear(); });

  it('off, the default: nothing is fetched, the text is not wrapped, and one tap opens the dictionary', async () => {
    const c = await mount();
    await settings();
    expect(screen.getByRole('checkbox', { name: 'Word links' })).not.toBeChecked();
    expect(data.fetchWordLinks).not.toHaveBeenCalled();
    expect(body(c).innerHTML).not.toMatch(/wl-/);
    await fireEvent.click(greek(c, 1));
    expect(await screen.findByRole('dialog')).toBeInTheDocument();
    expect(lit(c)).toEqual([]);
  });

  it('is offered only in the books listed as ready', async () => {
    expect(listed.length).toBeGreaterThan(0);
    const c = await mount(ON, { bookNum: 2, bookData: { ...book, book: 2 } });
    await settings();
    expect(screen.queryByRole('checkbox', { name: 'Word links' })).toBeNull();
    expect(data.fetchWordLinks).not.toHaveBeenCalled();
    expect(body(c).innerHTML).not.toMatch(/wl-/);
    await fireEvent.click(greek(c, 1));
    expect(await screen.findByRole('dialog')).toBeInTheDocument();
  });

  it('on: the first tap lights, the second opens the dictionary, closing puts the light out', async () => {
    const c = await mount(ON);
    await vi.waitFor(() => expect(c.querySelector('.wl-w')).not.toBeNull());
    await fireEvent.click(greek(c, 1));
    expect(lit(c)).toEqual(['τέχνη', 'art']);
    expect(screen.queryByRole('dialog')).toBeNull();
    await fireEvent.click(greek(c, 0));
    expect(lit(c)).toEqual(['Πᾶσα', 'Every']);
    expect(screen.queryByRole('dialog')).toBeNull();
    await fireEvent.click(greek(c, 0));
    expect(await screen.findByRole('dialog')).toBeInTheDocument();
    await fireEvent.keyDown(window, { key: 'Escape' });
    await vi.waitFor(() => expect(screen.queryByRole('dialog')).toBeNull());
    expect(lit(c)).toEqual([]);
  });

  it('an English word lights its Greek; Escape and empty space release it', async () => {
    const c = await mount(ON);
    await vi.waitFor(() => expect(c.querySelector('.wl-w')).not.toBeNull());
    const art = [...c.querySelectorAll('.wl-w')].find((w) => w.textContent === 'art')!;
    await fireEvent.click(art);
    expect(lit(c)).toEqual(['τέχνη', 'art']);
    await fireEvent.keyDown(window, { key: 'Escape' });
    expect(lit(c)).toEqual([]);
    await fireEvent.click(art);
    await fireEvent.click(body(c));
    expect(lit(c)).toEqual([]);
  });

  it('pointing lights without holding; a finger does not point', async () => {
    const c = await mount(ON);
    await vi.waitFor(() => expect(c.querySelector('.wl-w')).not.toBeNull());
    greek(c, 1).dispatchEvent(new PointerEvent('pointerover', { bubbles: true, pointerType: 'touch' }));
    expect(lit(c)).toEqual([]);
    greek(c, 1).dispatchEvent(new PointerEvent('pointerover', { bubbles: true, pointerType: 'mouse' }));
    expect(lit(c)).toEqual(['τέχνη', 'art']);
    greek(c, 0).dispatchEvent(new PointerEvent('pointerover', { bubbles: true, pointerType: 'mouse' }));
    // Every box is 0 by 0 here, so the arrow is up and the light waits before it moves.
    await vi.waitFor(() => expect(lit(c)).toEqual(['Πᾶσα', 'Every']));
  });

  it('is absent in a translation without links, in one language alone, and without the B design', async () => {
    for (const [store, props] of [[{ ...ON, 'reader-trans-EN': 'ross' }, {}], [{ ...ON, 'reader-view': 'greek' }, {}],
      [{ ...ON, 'reader-view': 'english' }, {}], [ON, { b: false }]] as const) {
      const c = await mount(store, props);
      await settings();
      expect(screen.queryByRole('checkbox', { name: 'Word links' })).toBeNull();
      expect(c.innerHTML).not.toMatch(/wl-w/);
      cleanup(); localStorage.clear();
    }
    expect(data.fetchWordLinks).not.toHaveBeenCalled();
  });

  it('lights the Ostwald column in Compare and leaves the other alone', async () => {
    const c = await mount({ ...ON, 'reader-trans-EN': 'compare', 'reader-cmpl-EN': 'rackham', 'reader-cmpr-EN': 'ostwald' });
    await vi.waitFor(() => expect(c.querySelector('[data-trans="ostwald"] .wl-w')).not.toBeNull());
    expect(c.querySelector('[data-trans="rackham"] .wl-w')).toBeNull();
  });

  it('a file that will not load leaves one tap opening the dictionary, and says so in Aa', async () => {
    vi.mocked(data.fetchWordLinks).mockResolvedValue(null);
    const c = await mount(ON);
    await fireEvent.click(greek(c, 1));
    expect(await screen.findByRole('dialog')).toBeInTheDocument();
    await settings();
    expect(await screen.findByText(/could not be loaded/)).toBeInTheDocument();
  });

  it('a tap on a footnote number is the footnote’s, not a word’s', async () => {
    const c = await mount(ON);
    await vi.waitFor(() => expect(c.querySelector('.wl-w')).not.toBeNull());
    await fireEvent.click(greek(c, 1));
    const marker = c.querySelector('.fn-marker')!;
    expect(marker.querySelector('.wl-w')).toBeNull();
    expect(marker.closest('.fn-anchor')!.textContent).toBe('art1');
  });

  it('remembers the switch, and Reset turns it off', async () => {
    await mount({ 'reader-trans-EN': 'ostwald' });
    await settings();
    await fireEvent.click(screen.getByRole('checkbox', { name: 'Word links' }));
    expect(localStorage.getItem('reader-word-links')).toBe('1');
    expect(screen.getByText('Literal: the Greek word’s own meaning')).toBeInTheDocument();
    await fireEvent.click(screen.getByRole('button', { name: 'Reset' }));
    expect(localStorage.getItem('reader-word-links')).toBeNull();
    expect(screen.queryByText('Literal: the Greek word’s own meaning')).toBeNull();
  });

  describe('the note at Aa', () => {
    const note = (c: HTMLElement) => c.querySelector('.b-new-go')?.textContent ?? null;
    it('names both while the Level columns note is due, and ending it ends both', async () => {
      vi.mocked(data.fetchLevel).mockResolvedValue(ANCHORS);
      const c = await mount({ 'reader-trans-EN': 'ostwald' });
      await vi.waitFor(() => expect(note(c)).toBe('New in Aa: Word links, Level columns'));
      await fireEvent.click(screen.getByRole('button', { name: 'Dismiss' }));
      expect(note(c)).toBeNull();
      expect([localStorage.getItem('reader-word-links-notice'), localStorage.getItem('reader-level-notice')]).toEqual(['1', '1']);
    });
    it('names word links alone to a reader who has closed the other, once', async () => {
      const c = await mount({ 'reader-trans-EN': 'ostwald', 'reader-level-notice': '1' });
      await vi.waitFor(() => expect(note(c)).toBe('New in Aa: Word links'));
      await settings();
      expect(localStorage.getItem('reader-word-links-notice')).toBe('1');
      cleanup();
      expect(note(await mount())).toBeNull();
    });
    it('is as it was in a translation without links, and leaves the word-links note for later', async () => {
      vi.mocked(data.fetchLevel).mockResolvedValue({ v: 1, t: { ross: { src: 'haiku', a: ANCHORS.t.third.a } } } as unknown as data.LevelData);
      const c = await mount({ 'reader-trans-EN': 'ross' });
      expect(note(c) === null || note(c) === 'New in Aa: Level columns').toBe(true);
      expect(localStorage.getItem('reader-word-links-notice')).toBeNull();
    });
  });
});
