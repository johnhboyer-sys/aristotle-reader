// The phone's word card (John, 1 January 2027): a small sheet, every word a form could be, an entry that opens without
// moving anything, and a swipe that works from anywhere on it.
import { fireEvent, render } from '@testing-library/svelte';
import { tick } from 'svelte';
import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest';
import WordPopup from '../components/WordPopup.svelte';
import { lookupWord } from '../lib/data';
import { entryHeight, wordRows } from '../lib/word-rows';
import { sheetSwipe, swipeMeant } from '../lib/sheet-swipe';

const { look } = vi.hoisted(() => ({ look: vi.fn(async (_w: string, el: HTMLElement, o: { key?: string }) => { el.textContent = `entry ${o.key}`; }) }));
vi.mock('https://grammata.pages.dev/t8/lookup.js', () => ({ lookup: look }));
const A = (lemma: string, gloss: string, parse: string, lsj = [lemma]) => ({ lemma, gloss, parse, lsj });
const WORDS: Record<string, ReturnType<typeof A>[]> = {
  one: [A('fro/nhsis', 'practical wisdom', 'fem nom sg')],
  many: [A('no/os', 'intellect, mind', 'masc acc sg'), A('ne/w1', 'swim', 'pres part act masc voc sg (epic)'), A('ne/w1', 'swim', 'imperf ind act 1st sg'), A('ne/w2', 'spin', 'imperf ind act 1st sg')],
  none: [],
};
vi.mock('../lib/data', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../lib/data')>()),
  fetchLemmata: vi.fn(async () => ({ 'fro/nhsis': { slug: 'phronesis', head: 'φρόνησις', count: 201 }, 'no/os': { slug: 'noos', head: 'νόος', count: 131 } })),
  fetchLsjHeads: vi.fn(async () => ({ 'fro/nhsis': { head: 'φρόνησις' }, 'no/os': { head: 'νόος' }, 'ne/w1': { head: 'νέω', hom: 'A' }, 'ne/w2': { head: 'νέω', hom: 'B' } })),
  lookupWord: vi.fn(async (_w: string, k: string) => ({ analyses: WORDS[k], lsj: [] })),
}));

const settled = async () => { await vi.waitFor(() => expect(document.querySelector('.b-sheet')?.getAttribute('aria-busy')).toBe('false')); await tick(); await new Promise((r) => setTimeout(r, 5)); };
async function open(k: string, props = {}) {
  const onClose = vi.fn(), onStep = vi.fn(), onSettled = vi.fn();
  const r = render(WordPopup, { props: { work: 'EN', b: true, sheet: true, token: { t: 'νοῦν', k }, place: 'Book VI, chapter 6 · 1141a7', onClose, onStep, onSettled, ...props } });
  await settled();
  return { ...r, onClose, onStep, onSettled, $: (s: string) => r.container.querySelector<HTMLElement>(s)!, all: (s: string) => [...r.container.querySelectorAll<HTMLElement>(s)] };
}
const text = (e: Element) => { const c = e.cloneNode(true) as Element; c.querySelectorAll('.b-sh-off').forEach((x) => x.remove()); return c.textContent!.replace(/\s+/g, ' ').trim(); };
/** A swipe on `el` of `dy` px. Says whether the page was kept from scrolling. */
function swipe(el: HTMLElement, dy: number, last = 'touchend') {
  const ev = (type: string, y: number) => {
    const e = new Event(type, { bubbles: true, cancelable: true }) as Event & { touches: unknown[] };
    e.touches = /end|cancel/.test(type) ? [] : [{ clientX: 100, clientY: y }];
    el.dispatchEvent(e);
    return e.defaultPrevented;
  };
  ev('touchstart', 400);
  const held = [0.25, 0.5, 1].map((f) => ev('touchmove', 400 + dy * f));
  ev(last, 0);
  return held.every(Boolean);
}
const slid = () => new Promise((r) => setTimeout(r, 190));

beforeEach(() => { look.mockClear(); });
afterEach(() => { document.querySelectorAll('.reader-body').forEach((e) => e.remove()); });

describe('what the sheet says', () => {
  it('one word: the headword, meaning and parse, its entry and its uses', async () => {
    const s = await open('one');
    expect(text(s.$('.b-sh-row'))).toBe('φρόνησις practical wisdom fem nom sg');
    expect(text(s.$('.b-sh-f'))).toBe('LSJ entry 201 times in Aristotle');
    expect(s.$('.b-sh-f a').getAttribute('href')).toBe('/lemma/phronesis/');
  });
  it('several words: a row for each, with every meaning and every parse', async () => {
    const s = await open('many');
    expect(s.all('.b-sh-row').map(text)).toEqual([
      'νόος intellect, mind masc acc sg',
      // LSJ's two νέω share a row, and the epic reading comes last
      'νέω swim / spin imperf ind act 1st sg · pres part act masc voc sg (epic only)',
    ]);
  });
  it('an unanalysed word shows itself and its place only (R-E1)', async () => {
    const s = await open('none');
    expect(text(s.$('.b-side-b'))).toBe('νοῦν Book VI, chapter 6 · 1141a7');
    expect(s.$('.b-sh-lsj')).toBeNull();
    expect(s.$('.b-sh-grab')).toBeNull();
  });
  it('a failed lookup says so', async () => {
    vi.mocked(lookupWord).mockRejectedValueOnce(new Error('offline'));
    const s = await open('one');
    expect(s.$('.b-err').textContent).toBe('Lookup failed');
  });
  it('every button has a name, and the steps work', async () => {
    const s = await open('many');
    for (const b of s.all('button')) expect(b.getAttribute('aria-label') || b.textContent!.trim()).toBeTruthy();
    await fireEvent.click(s.$('[aria-label="Next word"]'));
    expect(s.onStep).toHaveBeenCalledWith(1);
  });
  it('tells the reader when it has the height of a word, each time', async () => {
    const s = await open('one');
    expect(s.onSettled).toHaveBeenCalledTimes(1);
    await s.rerender({ token: { t: 'νοῦν', k: 'many' } });
    await settled();
    expect(s.onSettled).toHaveBeenCalledTimes(2);
  });
  it('says the next word to a screen reader, and not the first, which has the focus', async () => {
    const s = await open('one');
    expect(s.$('[role="status"]').textContent).toBe('');
    await s.rerender({ token: { t: 'νοῦν', k: 'many' } });
    await settled();
    expect(s.$('[role="status"]').textContent).toBe('νοῦν: νόος, intellect, mind, masc acc sg; νέω, swim / spin, imperf ind act 1st sg, pres part act masc voc sg');
  });
  it('the desktop panel is not the sheet', async () => {
    const r = render(WordPopup, { props: { work: 'EN', b: true, token: { t: 'νοῦν', k: 'one' }, onClose: vi.fn() } });
    await vi.waitFor(() => expect(r.container.querySelector('.b-card')).toBeTruthy());
    expect(r.container.querySelector('.b-sheet')).toBeNull();
  });
});

describe('the entry opens without moving anything', () => {
  it('leaves the card as it was, and has its height before the entry comes', async () => {
    const s = await open('one');
    const rows = s.$('.b-side-b'), before = rows.outerHTML, scrollTo = vi.spyOn(window, 'scrollTo'), scrollBy = vi.spyOn(window, 'scrollBy');
    let arrive = () => {};
    look.mockImplementationOnce((_w, el) => new Promise<void>((done) => { arrive = () => { el.textContent = 'late '.repeat(400); done(); }; }));
    await fireEvent.click(s.$('.b-sh-lsj'));
    const clip = s.$('.b-sh-clip'), height = s.$('.b-sh-entry').style.height;
    expect(parseInt(height)).toBeGreaterThan(0);
    await vi.waitFor(() => expect(look).toHaveBeenCalled());
    arrive();
    await vi.waitFor(() => expect(s.$('.b-sh-entry').textContent).toContain('late'));
    expect(s.$('.b-sh-entry').style.height).toBe(height);
    expect(s.$('.b-side-b')).toBe(rows);                     // the same element, with the same words
    expect(rows.outerHTML).toBe(before);
    expect(clip.parentElement).toBe(s.$('.b-sheet'));
    expect(text(s.$('.b-sh-lsj'))).toBe('Hide entry');
    await fireEvent.click(s.$('.b-sh-lsj'));
    expect(s.$('.b-sh-entry')).toBeNull();
    expect(scrollTo).not.toHaveBeenCalled();
    expect(scrollBy).not.toHaveBeenCalled();
  });
  it('passes LSJ its keys: both entries of a headword that has two', async () => {
    const s = await open('many');
    await fireEvent.click(s.all('.b-sh-row')[1]);
    await vi.waitFor(() => expect(look.mock.calls.map((c) => c[2].key)).toEqual(['ne/w1', 'ne/w2']));
    expect(s.all('.grammata-mount').map(text)).toEqual(['entry ne/w1', 'entry ne/w2']);
    expect(s.all('.b-sh-row').map((r) => r.getAttribute('aria-expanded'))).toEqual(['false', 'true']);
  });
  it('closes on the next word, and a late failure of the old one does not touch the new one', async () => {
    const s = await open('one');
    let fail = () => {};
    const quiet = vi.spyOn(console, 'error').mockImplementation(() => {});
    look.mockImplementationOnce(() => new Promise<void>((_, no) => { fail = () => no(new Error('late')); }));
    await fireEvent.click(s.$('.b-sh-lsj'));
    await vi.waitFor(() => expect(look).toHaveBeenCalledTimes(1));
    const old = s.$('.grammata-mount');
    await s.rerender({ token: { t: 'νοῦν', k: 'many' } });
    await settled();
    expect(s.$('.b-sh-entry')).toBeNull();
    await fireEvent.click(s.$('.b-sh-row'));
    await vi.waitFor(() => expect(text(s.$('.grammata-mount'))).toBe('entry no/os'));
    fail();
    await new Promise((r) => setTimeout(r, 10));
    expect(text(s.$('.grammata-mount'))).toBe('entry no/os');
    expect(old.textContent).toBe('');
    quiet.mockRestore();
  });
  it('the button keeps the room of both its labels, so that what stands beside it stays', async () => {
    const s = await open('one');
    const labels = () => [...s.$('.b-sh-lsj').children].map((e) => [e.textContent, e.className]);
    expect(labels()).toEqual([['LSJ entry', ''], ['Hide entry', 'b-sh-off']]);
    await fireEvent.click(s.$('.b-sh-lsj'));
    expect(labels()).toEqual([['LSJ entry', 'b-sh-off'], ['Hide entry', '']]);
  });
  it('gives the focus back to its button when it is closed from inside', async () => {
    const s = await open('one');
    await fireEvent.click(s.$('.b-sh-lsj'));
    s.$('.b-sh-entry').focus();
    await fireEvent.keyDown(window, { key: 'Escape' });
    await tick();
    expect(document.activeElement).toBe(s.$('.b-sh-lsj'));
  });
  it('Escape closes the entry, then the card', async () => {
    const s = await open('one');
    await fireEvent.click(s.$('.b-sh-lsj'));
    await fireEvent.keyDown(window, { key: 'Escape' });
    expect(s.$('.b-sh-entry')).toBeNull();
    expect(s.onClose).not.toHaveBeenCalled();
    await fireEvent.keyDown(window, { key: 'Escape' });
    expect(s.onClose).toHaveBeenCalledTimes(1);
  });
  it('stops short of the tapped word where that leaves a readable panel, and otherwise covers it', () => {
    expect(entryHeight(540, 60, 200)).toBe(334);      // the word's foot at 200: the panel begins just below
    expect(entryHeight(540, 60, 100)).toBe(360);      // never taller than it need be
    expect(entryHeight(540, 60, 480)).toBe(300);      // no room: over the word
    expect(entryHeight(330, 60, 300)).toBe(265);      // a tall card: up to the page's head
    expect(entryHeight(540, 60, -20)).toBe(300);      // the word is off the screen
  });
});

describe('the swipe', () => {
  const where = ['.b-sh-l', '.b-sh-p', '.b-sh-f', '.b-sh-lsj', '.b-sh-top', '.b-x'];
  it.each(where)('down from %s closes the card, and the passage is kept still', async (sel) => {
    const s = await open('one');
    expect(swipe(s.$(sel), 60)).toBe(true);
    await slid();
    expect(s.onClose).toHaveBeenCalledTimes(1);
  });
  it('a swipe the phone takes over still closes the card', async () => {
    const s = await open('one');
    swipe(s.$('.b-sh-l'), 40, 'touchcancel');
    await slid();
    expect(s.onClose).toHaveBeenCalledTimes(1);
  });
  it('up opens the entry; down on the entry closes the entry alone', async () => {
    const s = await open('one');
    swipe(s.$('.b-sh-l'), -50);
    await tick();
    expect(s.$('.b-sh-entry')).toBeTruthy();
    expect(swipe(s.$('.b-sh-entry'), 60)).toBe(true);        // at its top: no bounce
    await slid();
    expect(s.$('.b-sh-entry')).toBeNull();
    expect(s.onClose).not.toHaveBeenCalled();
  });
  it('an entry that has been scrolled, scrolls', async () => {
    const s = await open('one');
    await fireEvent.click(s.$('.b-sh-lsj'));
    s.$('.b-sh-entry').scrollTop = 90;
    expect(swipe(s.$('.b-sh-entry'), 60)).toBe(false);
    await slid();
    expect(s.$('.b-sh-entry')).toBeTruthy();
  });
  it('a swipe sends away the word it was meant for, and not the next one', async () => {
    const s = await open('one');
    swipe(s.$('.b-sh-l'), 60);
    await s.rerender({ token: { t: 'νοῦν', k: 'many' } });
    await settled();
    await slid();
    expect(s.onClose).not.toHaveBeenCalled();
    expect(s.$('.b-sheet').style.transform).toBe('');
  });
  it('a second finger puts the sheet back', async () => {
    const s = await open('one'), el = s.$('.b-sh-l');
    const ev = (type: string, touches: [number, number][]) => el.dispatchEvent(Object.assign(new Event(type, { bubbles: true, cancelable: true }), { touches: touches.map(([clientX, clientY]) => ({ clientX, clientY })) }));
    ev('touchstart', [[100, 400]]); ev('touchmove', [[100, 415]]);
    expect(s.$('.b-sheet').style.transform).toBe('translateY(15px)');
    ev('touchstart', [[100, 415], [200, 400]]);
    expect([s.$('.b-sheet').style.transform, s.$('.b-sheet').style.transition]).toEqual(['', '']);
    ev('touchend', []);
    expect(s.onClose).not.toHaveBeenCalled();
  });
  it('a tremble upward before a swipe down on the entry does not lose the swipe', async () => {
    const s = await open('one');
    await fireEvent.click(s.$('.b-sh-lsj'));
    const el = s.$('.b-sh-entry');
    const ev = (type: string, y?: number) => { const e = Object.assign(new Event(type, { bubbles: true, cancelable: true }), { touches: y === undefined ? [] : [{ clientX: 100, clientY: y }] }); el.dispatchEvent(e); return e.defaultPrevented; };
    ev('touchstart', 300);
    expect(ev('touchmove', 298)).toBe(false);
    expect(ev('touchmove', 340)).toBe(true);
    ev('touchend');
    await slid();
    expect(s.$('.b-sh-entry')).toBeNull();
  });
  it('a small, slow drag goes back', () => {
    expect(swipeMeant(16, 400)).toBeNull();
    expect(swipeMeant(16, 60)).toBe('down');
    expect(swipeMeant(23, 2000)).toBe('down');
    expect(swipeMeant(-30, 200)).toBe('up');
    expect(swipeMeant(6, 5)).toBeNull();
  });
  it('a tap is not a swipe', () => {
    const el = document.createElement('div'), to = { entry: () => null, rows: () => null, close: vi.fn(), closeEntry: vi.fn(), openEntry: vi.fn() };
    const a = sheetSwipe(el, to);
    swipe(el, 3);
    expect(el.style.transform).toBe('');
    expect(to.close).not.toHaveBeenCalled();
    a.destroy();
  });
});

describe('a tap on the passage', () => {
  const pointer = (type: string, el: Element, y = 50) => {
    const e = new MouseEvent(type, { bubbles: true, clientX: 50, clientY: y });
    Object.defineProperty(e, 'isPrimary', { value: true });
    el.dispatchEvent(e);
  };
  it('closes the card without a click, which an iPhone may not send; a drag does not, nor a Greek word', async () => {
    const s = await open('one');
    const body = document.body.appendChild(Object.assign(document.createElement('div'), { className: 'reader-body', innerHTML: '<p>plain</p><span class="tok">νοῦς</span>' }));
    pointer('pointerdown', body.querySelector('.tok')!); pointer('pointerup', body.querySelector('.tok')!);
    pointer('pointerdown', body.querySelector('p')!); pointer('pointerup', body.querySelector('p')!, 120);
    expect(s.onClose).not.toHaveBeenCalled();
    pointer('pointerdown', body.querySelector('p')!); pointer('pointerup', body.querySelector('p')!);
    expect(s.onClose).toHaveBeenCalledTimes(1);
  });
});

describe('wordRows', () => {
  const card = (head: string, hom: string, gloss: string, rows: [string, string][]) => ({ id: head + hom, head, hom, gloss, rows: rows.map(([text, dialect]) => ({ text, dialect })) });
  it('keeps a homograph letter only for a headword that stands alone', () => {
    expect(wordRows([card('ὅς', 'A', 'who', [['a', '']]), card('νέω', 'A', 'swim', []), card('νέω', 'B', 'spin', [])]).map((r) => r.hom)).toEqual(['A', '']);
  });
  it('says a shared meaning or parse once, and leaves no stray stroke for a blank', () => {
    const [r] = wordRows([card('x', 'A', 'go', [['p', '']]), card('x', 'B', '', [['p', '']]), card('x', 'C', 'go', [['q', 'epic only']])]);
    expect([r.gloss, r.rows.length, r.cards.length]).toEqual(['go', 2, 3]);
  });
});
