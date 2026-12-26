import { readFileSync } from 'node:fs';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { buildAnchors, curveAt, levelCurve, readingPoint } from '../lib/level-columns';
import { centreTarget, clearLevel, firstLineHalfLeading, focusIsVisible, levelViewportHeight, scrollToPlace, setupLevel, watchBekkerTick, type LeveledRow } from '../lib/level-layout';

const viewport = 390;
const documentHeight = 4000;
const top = 1000;
const view = { viewport, maxScroll: documentHeight - viewport };

function row(height = 600, followerHeight = 600, rowTop = top) {
  vi.spyOn(document.documentElement, 'scrollHeight', 'get').mockReturnValue(documentHeight);
  const body = document.createElement('div');
  body.innerHTML = `<div class="seg-row" data-chapter="1">
    <div class="greek-col"><div class="lc-content"><div id="L1a-1"><span class="tok">λόγος</span></div></div></div>
    <div class="english-col"><div class="lc-content"><div class="overlay-prose">The word</div></div></div>
  </div>`;
  document.body.append(body);
  const lead = body.querySelector<HTMLElement>('.english-col')!;
  const follower = body.querySelector<HTMLElement>('.greek-col')!;
  const prose = lead.querySelector<HTMLElement>('.overlay-prose')!;
  for (const [col, x, h] of [[lead, 500, height], [follower, 40, followerHeight]] as const) {
    for (const el of [col, col.firstElementChild!]) {
      vi.spyOn(el, 'getBoundingClientRect').mockReturnValue(new DOMRect(x, rowTop, 300, h));
    }
  }
  function tick(side: 'english' | 'greek', column: string, line: number, y: number, label = String(line), size = 12) {
    const marker = document.createElement('span');
    marker.className = side === 'english' ? 'bk-num' : 'line-num';
    marker.dataset.bekkerColumn = column;
    marker.dataset.bekkerLine = String(line);
    marker.textContent = label;
    if (side === 'english') prose.append(marker);
    else {
      const line = document.createElement('div');
      line.id = `L${column}-${marker.dataset.bekkerLine}`;
      follower.firstElementChild!.append(line);
      line.append(marker);
    }
    vi.spyOn(marker, 'getBoundingClientRect').mockReturnValue(new DOMRect(0, rowTop + y, size, size));
    return marker;
  }
  return { body, lead, follower, prose, tick };
}

afterEach(() => {
  document.body.replaceChildren();
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

describe('Bekker row setup', () => {
  it.each([
    { query: '', dev: true, third: true, swing: false },
    { query: '?lcline=third&lcswing=0', dev: true, third: true, swing: false },
    { query: '?lcline=middle', dev: true, third: false, swing: false },
    { query: '?lcswing=1', dev: true, third: true, swing: true },
    { query: '?lcline=middle&lcswing=1', dev: true, third: false, swing: true },
    { query: '?lcline=other&lcswing=other', dev: true, third: true, swing: false },
    { query: '?lcline=middle&lcswing=1', dev: false, third: true, swing: false },
  ])('reads $query with DEV=$dev', ({ query, dev, third, swing }) => {
    vi.stubEnv('DEV', dev);
    vi.spyOn(window.location, 'search', 'get').mockReturnValue(query);
    const { body, follower, tick } = row(1000, 1000);
    const line = follower.querySelector('div[id]') as HTMLElement;
    line.className = 'greek-line';
    line.style.lineHeight = '30px';
    tick('english', '1a', 1, 150);
    tick('greek', '1a', 1, 150);
    tick('english', '1a', 5, 400);
    tick('greek', '1a', 5, 420);
    tick('english', '1a', 10, 600);
    tick('greek', '1a', 10, 530);
    tick('english', '1a', 15, 800);
    tick('greek', '1a', 15, 800);
    const [match] = setupLevel(body, [], viewport);
    expect(match.lineHeight).toBe(30);
    const origin = top - viewport * (third ? 1 / 3 : 1 / 2);
    expect(curveAt(match.curve, origin)).toBeCloseTo(0, 8);
    // 20 px is within a 30 px line: the Greek does not move for it.
    expect(curveAt(match.curve, origin + 350)).toBeCloseTo(0, 8);
    // 70 px, on one pair alone: only the swing switch moves the Greek out and back for it.
    expect(curveAt(match.curve, origin + 600)).toBeCloseTo(swing ? 70 : 0, 8);
    expect(curveAt(match.curve, origin + 800)).toBeCloseTo(0, 8);
    expect(centreTarget(20, { viewport, inset: 40 })).toBe(third ? 120 : 205);
  });

  // Grok review of #252: in a short window the meeting line falls under the controls.
  it('never puts a cited line under the controls', () => {
    window.history.replaceState(null, '', '/');
    expect(centreTarget(20, { viewport: 420, inset: 160 })).toBe(160);
    expect(centreTarget(20, { viewport: 714, inset: 60 })).toBe(228);
  });

  it('keeps the first ticks level when setting up the first visible row', () => {
    const { body, lead, tick } = row(1800, 1000, 180);
    tick('english', '1a', 1, 12);
    tick('greek', '1a', 1, 12);
    tick('english', '1a', 5, 900);
    tick('greek', '1a', 5, 500);
    const [match] = setupLevel(body, [], 844);
    expect(lead.style.getPropertyValue('--lc-english-top')).toBe('');
    expect(curveAt(match.curve, 0)).toBe(0);
    expect(curveAt(match.curve, 180 + 900 - 844 / 3)).toBeCloseTo(400, 8);
  });

  it('remeasures maximum scroll after giving the final row more room', () => {
    vi.spyOn(window.location, 'search', 'get').mockReturnValue('?lcline=middle');
    const { body, follower, tick } = row(700, 600);
    tick('english', '1a', 5, 490);
    tick('greek', '1a', 5, 490);
    tick('english', '1a', 10, 650);
    tick('greek', '1a', 10, 570);
    const boxHeight = () => parseFloat(follower.style.getPropertyValue('--lc-height')) || 700;
    vi.spyOn(document.documentElement, 'scrollHeight', 'get').mockImplementation(() => top + Math.round(boxHeight()));
    const [match] = setupLevel(body, [], 400);
    expect(boxHeight()).toBeGreaterThan(700);
    expect(curveAt(match.curve, 1290)).toBeCloseTo(0, 8);
    expect(curveAt(match.curve, document.documentElement.scrollHeight - 400)).toBeCloseTo(80, 8);
  });

  it.each(['1', '1b'])('matches %s by source column across hidden ticks and a long run', label => {
    const { body, tick, follower } = row();
    tick('greek', '1a', 1, 30, '1a');
    tick('greek', '1b', 1, 90, '1b').style.display = 'none';
    tick('greek', '1b', 1, 100, '1b', 0);
    for (let n = 2; n <= 9; n++) tick('greek', '1a', n, 20 * n);
    tick('greek', '1b', 1, 250, '1b');
    tick('greek', '1b', 5, 350);
    tick('english', '1b', 5, 20).style.display = 'none';
    tick('english', '1b', 1, 240, label);
    tick('english', '1b', 5, 340);
    const [match] = setupLevel(body, [['1a', '1', 0, '1', 1, 'word']], viewport);
    expect(match?.follower).toBe(follower);
    expect(match.anchors.slice(1, -1)).toEqual([[240, 250], [340, 350]]);
  });

  it('gives the English no top padding, and does not move for an English-ahead pair at the row top', () => {
    const { body, lead, tick } = row(600, 650);
    tick('english', '1a', 5, 50);
    tick('greek', '1a', 5, 145);
    tick('english', '1a', 10, 400);
    tick('greek', '1a', 10, 495);
    const [match] = setupLevel(body, [], viewport);
    expect(lead.style.getPropertyValue('--lc-english-top')).toBe('');
    expect(match.height).toBe(600);
    // The Greek cannot rise 95 px while the row's top is on screen, and a move
    // after the number has crossed would end with no pair at the line.
    const origin = top - viewport / 3;
    expect(match.curve.locks).toEqual([[0, 0], [400, 495]]);
    for (let s = top - viewport; s <= top; s++) expect(curveAt(match.curve, s)).toBe(0);
    expect(curveAt(match.curve, origin + 150)).toBe(0);
    // The next pair that asks for the same shift is met as it crosses.
    expect(curveAt(match.curve, origin + 400)).toBeCloseTo(-95, 6);
  });

  it('grows the row and follower box without shifting the English lock', () => {
    const { body, lead, follower, tick } = row();
    tick('english', '1a', 5, 540);
    tick('greek', '1a', 5, 440);
    const boxHeight = () => parseFloat(follower.style.getPropertyValue('--lc-height')) || 600;
    // With the old page length the English tick never reaches mid-screen.
    vi.spyOn(document.documentElement, 'scrollHeight', 'get').mockImplementation(() => 1650 + boxHeight() - 600);
    const [match] = setupLevel(body, [], viewport);
    expect(follower.classList.contains('lc-follower')).toBe(true);
    expect(boxHeight()).toBe(700);
    expect(match.height).toBe(600);
    expect(match.curve.hi).toBe(top + 700);
    expect(match.curve.locks).toEqual([[0, 0], [540, 440]]);
    expect(lead.style.getPropertyValue('--lc-english-top')).toBe('');
    clearLevel([match]);
    expect(follower.style.getPropertyValue('--lc-height')).toBe('');
  });

  it('uses visible Bekker pairs when word coverage is missing', () => {
    const { body, tick } = row();
    tick('english', '1a', 1, 200);
    tick('greek', '1a', 1, 230);
    expect(setupLevel(body, [['1a', '1', 0, '1', 0, 'absent']], viewport)[0]?.anchors)
      .toEqual([[0, 0], [200, 230], [600, 600]]);
    expect(setupLevel(body, [], viewport)[0]?.anchors).toEqual([[0, 0], [200, 230], [600, 600]]);
  });

  it('falls back to verified words when the number pair falls outside the row', () => {
    const { body, tick, follower } = row();
    tick('english', '1a', 5, 600);
    tick('greek', '1a', 5, 200);
    vi.spyOn(follower.querySelector('.tok')!, 'getBoundingClientRect').mockReturnValue(new DOMRect(40, 1190, 80, 20));
    vi.spyOn(Range.prototype, 'getBoundingClientRect').mockReturnValue(new DOMRect(500, 1170, 80, 20));
    expect(setupLevel(body, [['1a', '1', 0, '1', 1, 'word']], viewport)[0]?.anchors)
      .toEqual([[0, 0], [180, 200], [600, 600]]);
  });

  it('leaves a verified word lock unmet rather than pad the English when the Greek must rise near the top', () => {
    const { body, lead, follower } = row(1000);
    vi.spyOn(follower.querySelector('.tok')!, 'getBoundingClientRect').mockReturnValue(new DOMRect(40, top + 480, 80, 20));
    vi.spyOn(Range.prototype, 'getBoundingClientRect').mockReturnValue(new DOMRect(500, top + 370, 80, 20));
    const [match] = setupLevel(body, [['1a', '1', 0, '1', 1, 'word']], 844);
    expect(lead.style.getPropertyValue('--lc-english-top')).toBe('');
    expect(match.anchors.slice(1, -1)).toEqual([[380, 490]]);
    expect(match.curve.locks).toEqual([[0, 0]]);
    for (let s = top - 844; s <= top + 1000; s++) expect(curveAt(match.curve, s)).toBeGreaterThanOrEqual(-1e-8);
  });

  it('ignores a visibility-hidden tick that still has a rectangle', () => {
    const { body, tick } = row();
    tick('english', '1a', 5, 240).style.visibility = 'hidden';
    tick('greek', '1a', 5, 240);
    tick('english', '1a', 10, 340);
    tick('greek', '1a', 10, 340);
    expect(setupLevel(body, [], viewport)[0].anchors.slice(1, -1)).toEqual([[340, 340]]);
  });

  it('reaches one Bekker target per rendered Greek line in a short row', () => {
    vi.spyOn(window.location, 'search', 'get').mockReturnValue('?lcline=middle');
    const { body, tick } = row(340, 310);
    for (const [line, en, gr] of [[1, 100, 100], [5, 145, 157], [10, 170, 157], [15, 262, 232]]) {
      tick('english', '1a', line, en);
      tick('greek', '1a', line, gr);
    }
    const [match] = setupLevel(body, [['1a', '1', 0, '1', 1, 'word']], viewport);
    expect(match.anchors.slice(1, -1)).toEqual([[100, 100], [170, 157], [262, 232]]);
    const alignment = (x: number, y: number) => {
      const scroll = top + x - viewport / 2;
      expect(readingPoint(scroll, { ...view, read: 1 / 2 }) - top).toBe(x);
      return Math.abs(curveAt(match.curve, scroll) - x + y);
    };
    for (const [x, y] of match.curve.locks) expect(alignment(x, y)).toBeLessThanOrEqual(1);
    expect(match.curve.locks).toEqual([[0, 0], [100, 100], [170, 157], [262, 232]]);
    expect(alignment(145, 157)).toBeGreaterThan(1);
  });

  it.each([true, false])('keeps the column-start tick in either DOM order (start first: %s)', startFirst => {
    const { tick, prose } = row();
    const start = () => tick('english', '12b', 1, 150);
    const end = () => tick('english', '12a', 40, startFirst ? 150.5 : 149.5);
    const [first, second] = startFirst ? [start(), end()] : [end(), start()];
    const prior = startFirst ? second : first;
    let remeasure = () => {};
    vi.stubGlobal('ResizeObserver', class {
      constructor(callback: () => void) { remeasure = callback; }
      observe = vi.fn();
      unobserve = vi.fn();
      disconnect = vi.fn();
    });
    const firstAction = watchBekkerTick(first);
    const secondAction = watchBekkerTick(second);
    remeasure();
    expect([...prose.querySelectorAll('[data-overprinted]')]).toEqual([prior]);
    vi.mocked(prior.getBoundingClientRect).mockReturnValue(new DOMRect(0, top + 120, 20, 12));
    remeasure();
    expect(prose.querySelector('[data-overprinted]')).toBeNull();
    firstAction?.destroy();
    secondAction?.destroy();
  });

  // The numbers end 10px left of the text, whose left edge is at 700; `near` is the right edge of the column before it.
  const share = (near: number, numbers: [column: string, line: number, label: string][], widths: Record<string, number>) => {
    const { body, tick, prose } = row();
    const ticks = numbers.map(([column, line, label]) => {
      const el = tick('english', column, line, 150, label);
      vi.spyOn(el, 'getBoundingClientRect').mockReturnValue(new DOMRect(652, 150, 38, 15));
      return el;
    });
    vi.spyOn(prose, 'getBoundingClientRect').mockReturnValue(new DOMRect(700, 0, 500, 900));
    vi.spyOn(body.querySelector('.greek-col')!, 'getBoundingClientRect').mockReturnValue(new DOMRect(60, 0, near - 60, 900));
    let of: Node | undefined;
    vi.spyOn(Range.prototype, 'selectNodeContents').mockImplementation(node => { of = node; });
    vi.spyOn(Range.prototype, 'getBoundingClientRect').mockImplementation(() => new DOMRect(0, 0, widths[of!.textContent!], 15));
    let remeasure = () => {};
    vi.stubGlobal('ResizeObserver', class {
      constructor(callback: () => void) { remeasure = callback; }
      observe = vi.fn(); unobserve = vi.fn(); disconnect = vi.fn();
    });
    const actions = ticks.map(el => watchBekkerTick(el));
    remeasure();
    const out = ticks.map(el => 'overprinted' in el.dataset ? 'hidden' : el.style.getPropertyValue('--bk-step') || '0');
    actions.forEach(a => a?.destroy());
    return out;
  };
  it('sets two numbers on one line side by side, in the order of the text', () => {
    expect(share(610, [['983b', 1, '983b'], ['983b', 5, '5']], { '983b': 34, 5: 8 })).toEqual(['-14px', '0']);
    expect(share(610, [['755a', 36, '36'], ['755b', 1, '755b']], { 36: 17, '755b': 34 })).toEqual(['-40px', '0']);
  });
  it('hides the lesser where the column before leaves no room, and never a column start', () => {
    expect(share(645, [['983b', 1, '983b'], ['983b', 5, '5']], { '983b': 34, 5: 8 })).toEqual(['0', 'hidden']);
    expect(share(645, [['755a', 36, '36'], ['755b', 1, '755b']], { 36: 17, '755b': 34 })).toEqual(['hidden', '0']);
  });
  it('fits what it can of three', () => {
    expect(share(630, [['1a', 35, '35'], ['1b', 1, '1b'], ['1b', 5, '5']], { 35: 17, '1b': 17, 5: 8 })).toEqual(['-37px', '-14px', '0']);
    expect(share(645, [['1a', 35, '35'], ['1b', 1, '1b'], ['1b', 5, '5']], { 35: 17, '1b': 17, 5: 8 })).toEqual(['-23px', '0', 'hidden']);
  });

  it.each([true, false])("keeps a chapter's opening tick over a plain one on the same line (opening first: %s)", openingFirst => {
    const { tick, prose } = row();
    const opening = () => { const t = tick('english', '1a', 16, 150, 'a16'); t.dataset.bekkerOpen = ''; return t; };
    const plain = () => tick('english', '1a', 17, openingFirst ? 150.5 : 149.5);
    const [first, second] = openingFirst ? [opening(), plain()] : [plain(), opening()];
    const hidden = openingFirst ? second : first;
    let remeasure = () => {};
    vi.stubGlobal('ResizeObserver', class {
      constructor(callback: () => void) { remeasure = callback; }
      observe = vi.fn();
      unobserve = vi.fn();
      disconnect = vi.fn();
    });
    const a = watchBekkerTick(first);
    const b = watchBekkerTick(second);
    remeasure();
    expect([...prose.querySelectorAll('[data-overprinted]')]).toEqual([hidden]);
    a?.destroy();
    b?.destroy();
  });

  it('keeps the three matches that cross an early English tick', () => {
    const { body, tick } = row();
    for (const [line, en] of [[1, 100], [5, 200], [10, 300], [15, 400]]) {
      tick('english', '1a', line, en);
    }
    for (const [line, gr] of [[5, 200], [10, 300], [15, 400], [1, 510]]) tick('greek', '1a', line, gr);
    expect(setupLevel(body, [], viewport)[0].anchors.slice(1, -1)).toEqual([[200, 200], [300, 300], [400, 400]]);
  });

  it('lets the LIS choose a shared Greek line when the later tick crosses another pair', () => {
    const { body, tick } = row();
    for (const [line, en, gr] of [[1, 100, 100], [5, 200, 200], [10, 250, 100], [15, 300, 300]]) {
      tick('english', '1a', line, en);
      tick('greek', '1a', line, gr);
    }
    expect(setupLevel(body, [], viewport)[0].anchors.slice(1, -1)).toEqual([[100, 100], [200, 200], [300, 300]]);
  });

  it('aligns tick rects when the two content boxes start at different heights', () => {
    const { body, lead, follower, tick } = row();
    vi.mocked(lead.firstElementChild!.getBoundingClientRect).mockReturnValue(new DOMRect(500, top + 4, 300, 596));
    vi.mocked(follower.firstElementChild!.getBoundingClientRect).mockReturnValue(new DOMRect(40, top + 2, 300, 598));
    tick('english', '1a', 5, 240);
    tick('greek', '1a', 5, 240);
    const [match] = setupLevel(body, [], viewport);
    expect(curveAt(match.curve, top + 240 - viewport / 2)).toBeCloseTo(0, 8);
  });
});

function withCurve(curve: LeveledRow['curve'], height = 400, followerHeight = height): LeveledRow {
  const { body, lead, follower } = row(height, followerHeight);
  return { row: body.firstElementChild as HTMLElement, lead, follower, height, followerHeight, anchors: [], curve };
}

it.each([
  { line: 'first', offset: 0 },
  { line: 'last', offset: 360 },
])('shows all 20 px of the $line Greek line within the root viewport and below the header', ({ offset }) => {
  vi.spyOn(document.documentElement, 'clientHeight', 'get').mockReturnValue(viewport);
  vi.spyOn(window, 'innerHeight', 'get').mockReturnValue(500);
  vi.spyOn(window, 'scrollY', 'get').mockReturnValue(0);
  const area = { viewport: levelViewportHeight(), inset: 44 };
  const anchors = buildAnchors([[42, 56]], 90, 380);
  const curve = levelCurve({ top, height: 90, followerHeight: 380, anchors }, { ...view, ...area });
  const rowState = withCurve(curve, 90, 380);
  const target = rowState.follower.querySelector('.tok')!;
  vi.spyOn(target, 'getBoundingClientRect').mockReturnValue(new DOMRect(40, top + offset, 30, 20));
  const scroll = scrollToPlace([rowState], target, area)!;
  const translate = curveAt(curve, scroll);
  const targetTop = top + offset - scroll + translate;
  const clearTop = top - scroll + (translate < 0 ? 22.5 : 0);
  const shown = Math.min(targetTop + 20, viewport) - Math.max(targetTop, 44, clearTop);
  expect(shown).toBeCloseTo(20, 8);
  expect(targetTop).toBeCloseTo(120, 1);
  expect(levelViewportHeight()).toBe(390);
});

it('rejects focus below the clip or viewport and inside the active fade', () => {
  const state = withCurve({ lo: 0, hi: 1, s: [0, 1], t: [0, 0], locks: [] });
  const clip = vi.mocked(state.follower.getBoundingClientRect);
  clip.mockReturnValue(new DOMRect(40, 80, 300, 250));
  const area = { viewport, inset: 44 };
  const target = (y: number) => new DOMRect(40, y, 30, 20);
  const content = state.follower.firstElementChild as HTMLElement;
  content.style.transform = 'matrix(1, 0, 0, 1, 0, -10)';
  expect(focusIsVisible(state, target(100), area)).toBe(false);
  expect(focusIsVisible(state, target(112), area)).toBe(true);
  expect(focusIsVisible(state, target(320), area)).toBe(false);
  clip.mockReturnValue(new DOMRect(40, 0, 300, 450));
  expect(focusIsVisible(state, target(30), area)).toBe(false);
  expect(focusIsVisible(state, target(380), area)).toBe(false);
  content.style.transform = 'none';
  clip.mockReturnValue(new DOMRect(40, 80, 300, 250));
  expect(focusIsVisible(state, target(100), area)).toBe(true);
});

it('lands a citation at the scroll position where the fade clears', () => {
  vi.spyOn(window.location, 'search', 'get').mockReturnValue('?lcline=middle');
  const state = withCurve({ lo: 650, hi: 1050, s: [650, 1050], t: [-20, 20], locks: [] });
  const target = state.follower.querySelector('.tok')!;
  vi.spyOn(target, 'getBoundingClientRect').mockReturnValue(new DOMRect(40, top + 10, 30, 20));
  expect(scrollToPlace([state], target, { viewport, inset: 44 })).toBe(850);
});

it('reserves the right margin for English ticks on a landscape phone', () => {
  const css = readFileSync(`${process.cwd()}/styles/b.css`, 'utf8');
  const landscape = css.split('@media (min-width: 701px) and (max-width: 960px) and (max-height: 500px) {').at(-1)!;
  const margin = landscape.match(/\.b-text\[data-view="both"\] \{ padding-right: (\d+)px; \}/);
  const tick = landscape.match(/\.b-text\[data-view="both"\] \.b-ec \.bk-num \{ left: auto; right: -(\d+)px;/);
  expect(margin).not.toBeNull();
  expect(tick).not.toBeNull();
  expect(Number(margin![1])).toBeGreaterThan(Number(tick![1]));
  expect(css).toMatch(/\.bk-num\[data-overprinted\] \{ visibility: hidden; \}/);
});

it('sets no English top padding in any style sheet', () => {
  for (const sheet of ['global.css', 'b.css']) {
    expect(readFileSync(`${process.cwd()}/styles/${sheet}`, 'utf8')).not.toMatch(/--lc-english-top/);
  }
});

it('leaves an unfaded band in the follower mask', () => {
  const css = readFileSync(`${process.cwd()}/styles/global.css`, 'utf8');
  expect(css).toMatch(/\.lc-follower::before \{[^}]*height: min\(32px, 25%\)/);
  expect(css).not.toContain('var(--lc-fade-bottom');
});

it('measures first-line half-leading from the Greek line and caps the allowance at 6 px', () => {
  const { follower } = row();
  const line = follower.querySelector('div[id]') as HTMLElement;
  line.className = 'greek-line';
  line.style.fontSize = '18px';
  line.style.lineHeight = '25.2px';
  expect(firstLineHalfLeading(follower)).toBeCloseTo(3.6);
  line.style.lineHeight = '32px';
  expect(firstLineHalfLeading(follower)).toBe(6);
});
