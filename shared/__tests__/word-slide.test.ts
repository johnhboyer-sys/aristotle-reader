import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { offsetAt, planSlide, slidingBoxes, WordSlide, type Knot } from '../lib/word-slide';

// A chapter from scroll 1000 to 9000; the tapped word leaves after 300 px up or 400 px down.
const plan = (over = {}) => planSlide({ offset: -200, scroll: 5000, leaveUp: 300, leaveDown: 400, top: 1000, bottom: 9000, slack: 0, ...over });
const steepest = (knots: Knot[], a: number, b: number) => {
  let worst = 0;
  for (let s = a; s < b; s++) worst = Math.max(worst, Math.abs(offsetAt(knots, s + 1) - offsetAt(knots, s)));
  return worst;
};

describe('planSlide', () => {
  it('holds while the word is on screen and is let out by the scroll, half as fast as the page', () => {
    const k = plan()!;
    for (const s of [4700, 5000, 5400]) expect(offsetAt(k, s)).toBe(-200);
    expect(offsetAt(k, 5600)).toBe(-100);
    expect([offsetAt(k, 5800), offsetAt(k, 4300), offsetAt(k, 0), offsetAt(k, 1e6)]).toEqual([0, 0, 0, 0]);
    expect(steepest(k, 0, 9000)).toBeCloseTo(0.5);
  });
  it('is out before the chapter top shows when the column was slid up, and sooner than that never overlaps', () => {
    const k = plan({ scroll: 1250 })!;
    expect(offsetAt(k, 1250)).toBe(-200);
    expect(offsetAt(k, 1000)).toBe(0);
    expect(steepest(k, 0, 9000)).toBeLessThanOrEqual(2);           // three times the page at most
    // The other way there is nothing above to run into.
    expect(offsetAt(plan({ scroll: 1010, offset: 200, leaveUp: 5 })!, 1005)).toBe(200);
  });
  it('is out before the chapter end shows when the column was slid down, but for the blank there', () => {
    const k = plan({ offset: 200, scroll: 8800 })!;
    expect([offsetAt(k, 8800), offsetAt(k, 9000)]).toEqual([200, 0]);
    expect(offsetAt(plan({ offset: 200, scroll: 8800, slack: 150 })!, 9000)).toBeLessThanOrEqual(150.5);
    expect(offsetAt(plan({ offset: 200, scroll: 8990, slack: 250 })!, 9100)).toBe(200);
  });
  it('refuses where the text would lie over a heading', () => {
    expect(plan({ scroll: 1000 })).toBeNull();                      // the top is showing
    expect(plan({ scroll: 1099 })).toBeNull();                      // too close even at three times the page
    expect(plan({ scroll: 1101 })).not.toBeNull();
    expect(plan({ offset: 200, scroll: 9000 })).toBeNull();
    expect(plan({ offset: 200, scroll: 9000, slack: 199 })).toBeNull();
  });
  it('makes up for Level columns while the word is on screen, and only then', () => {
    const at = (s: number) => (s < 5000 ? 0 : s > 5200 ? 100 : (s - 5000) / 2);
    const k = plan({ sway: { at, knots: [5000, 5200] } })!;
    for (const s of [4800, 5000, 5100, 5200, 5350]) expect(offsetAt(k, s)).toBeCloseTo(-200 + at(s));
    expect([offsetAt(k, 4000), offsetAt(k, 6500)]).toEqual([0, 0]);
    // Moves that would carry the column over the chapter's top are caught too.
    const down = plan({ offset: 40, scroll: 1050, leaveUp: 300, top: 1000, sway: { at: (s: number) => s, knots: [900, 1000, 1050, 1100] } });
    if (down) for (let s = 0; s < 1000; s += 10) expect(offsetAt(down, s)).toBeGreaterThanOrEqual(-0.5);
  });
});

describe('WordSlide', () => {
  let el: HTMLElement;
  const settled = vi.fn(), active = vi.fn();
  const scrollTo = (y: number) => { Object.defineProperty(window, 'scrollY', { value: y, configurable: true }); };
  beforeEach(() => { vi.useFakeTimers(); el = document.createElement('div'); document.body.append(el); settled.mockClear(); active.mockClear(); scrollTo(5000);
    (el as unknown as { animate: unknown }).animate = vi.fn(() => ({ cancel: vi.fn() })); });
  afterEach(() => { el.remove(); vi.useRealTimers(); vi.unstubAllGlobals(); });

  it('sets the offset, eases to it, says when it has stopped, and leaves nothing behind', () => {
    const slide = new WordSlide(() => false, settled, active);
    slide.move([el], plan()!);
    expect(el.style.translate).toBe('0px -200px');
    expect(active).toHaveBeenLastCalledWith(true);
    expect(vi.mocked(el.animate).mock.calls[0][0]).toEqual([{ translate: '0px 200px' }, { translate: '0px 0px' }]);
    expect(slide.moving).toBe(true);
    vi.advanceTimersByTime(400);
    expect([slide.moving, settled.mock.calls.length]).toEqual([false, 1]);
    slide.release();
    expect(slide.active).toBe(true);                                // on its way home
    vi.advanceTimersByTime(400);
    expect([slide.active, el.style.translate]).toEqual([false, '']);
    expect(active).toHaveBeenLastCalledWith(false);
  });
  it('moves at once for a reader who asks for less motion', () => {
    vi.stubGlobal('matchMedia', () => ({ matches: true }));
    const slide = new WordSlide(() => false, settled, active);
    slide.move([el], plan()!);
    expect(el.animate).not.toHaveBeenCalled();
    expect([el.style.translate, slide.moving]).toEqual(['0px -200px', false]);
    slide.release();
    expect([slide.active, el.style.translate]).toEqual([false, '']);
  });
  it('comes off to let the page be measured, and goes back', () => {
    const slide = new WordSlide(() => false, settled, active);
    slide.move([el], plan()!, { still: true });
    const putBack = slide.lift();
    expect([slide.active, el.style.translate]).toEqual([false, '']);
    putBack();
    expect([slide.active, el.style.translate]).toEqual([true, '0px -200px']);
    slide.release(true);
    expect(slide.active).toBe(false);
  });
});

describe('slidingBoxes', () => {
  const at = (el: Element, left: number, width: number) => { el.getBoundingClientRect = () => ({ left, right: left + width, top: 0, bottom: 10, width, height: 10 }) as DOMRect; };
  const page = (lc = '') => {
    const body = document.createElement('div');
    body.innerHTML = ['1', '1', '2'].map((c) => `<div class="seg-row ${lc}" data-chapter="${c}"><div class="greek-col"><div class="lc-content"></div></div><div class="english-col"><div class="lc-content"></div></div></div>`).join('');
    body.querySelectorAll('.greek-col').forEach((e) => at(e, 0, 100)); body.querySelectorAll('.english-col').forEach((e) => at(e, 120, 100));
    return body;
  };
  it('is the column in every row of the chapter, or the box inside it that Level columns moves', () => {
    let body = page();
    expect(slidingBoxes(body, body.querySelector('.english-col')!)).toEqual([...body.querySelectorAll('[data-chapter="1"] > .english-col')]);
    body = page('lc-row');
    expect(slidingBoxes(body, body.querySelector('.greek-col')!)).toEqual([...body.querySelectorAll('[data-chapter="1"] > .greek-col > .lc-content')]);
  });
  it('is nothing where the columns are stacked', () => {
    const body = page();
    at(body.querySelector('.english-col')!, 0, 100);
    expect(slidingBoxes(body, body.querySelector('.english-col')!)).toBeNull();
  });
});
