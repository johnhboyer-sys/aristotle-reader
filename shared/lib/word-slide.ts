// Word links: a tapped word whose partner is far away has the partner's column slid until the two are level. The slide
// is an offset of its own (`translate`), added to whatever Level columns does with `transform`, so neither undoes the
// other. It holds while the tapped word is on screen. Past that it is let out by the scroll itself, half as fast as
// the page, so the columns are true again further on and coming back finds the pair level. A column is never slid over
// its chapter's top or bottom while that shows, so no text is cut off or lies over a heading.

/** Offsets at scroll positions, straight between them and constant outside. */
export type Knot = [scroll: number, offset: number];

export interface SlidePlan {
  offset: number;        // what makes the pair level
  scroll: number;        // now
  leaveUp: number;       // px to scroll up until the tapped word goes out at the foot of the window
  leaveDown: number;     // px to scroll down until it goes out at the top
  top: number;           // below this scroll the chapter's top shows
  bottom: number;        // above this scroll the chapter's end shows
  slack: number;         // blank below the column's text, which it may slide down into
  /** Level columns' own movement between the two columns, as the page scrolls: made up for, so the pair stays level. */
  sway?: { at: (scroll: number) => number; knots: readonly number[] };
}

const EASY = 2;          // px scrolled for each px let out: the column passes at half to one and a half times the page
const STEEPEST = 0.5;    // near a chapter's end, where the way out always runs with the scroll: three times the page
const STEPS = 6;         // on the way out, where the sway fades too and the path is a curve

/** The offset over the whole scroll, or null where the column cannot slide that far. */
export function planSlide(plan: SlidePlan): Knot[] | null {
  const { offset, scroll, leaveUp, leaveDown, top, bottom, sway } = plan;
  const slack = Math.max(0, plan.slack);
  const zero = sway?.at(scroll) ?? 0;
  const full = (s: number) => offset + (sway ? sway.at(s) - zero : 0);
  if (!offset && !sway) return [];
  // Held from a to b, out by a0 and b0. `limit`: where the way out must be over at the latest.
  const side = (leave: number, limit: number, size: number): [hold: number, out: number] | null => {
    const free = Math.max(0, leave);
    if (free + size * EASY <= limit) return [free, free + size * EASY];
    if (size * EASY <= limit) return [limit - size * EASY, limit];
    return size * STEEPEST <= limit ? [0, limit] : null;
  };
  const build = (upLimit: number, downLimit: number): Knot[] | null => {
    const within = (sway?.knots ?? []).filter((s) => s > scroll - leaveUp && s < scroll + leaveDown);
    const size = Math.max(Math.abs(offset), ...within.map((s) => Math.abs(full(s))));
    const up = side(leaveUp, upLimit, size), down = side(leaveDown, downLimit, size);
    if (!up || !down) return null;
    const [a, a0, b, b0] = [scroll - up[0], scroll - up[1], scroll + down[0], scroll + down[1]];
    const at = new Set([a0, a, b, b0]);
    if (sway) {
      for (const s of sway.knots) if (s > a0 && s < b0) at.add(s);
      for (let i = 1; i < STEPS; i++) { at.add(a0 + (a - a0) * i / STEPS); at.add(b + (b0 - b) * i / STEPS); }
    }
    const share = (s: number) => (s < a ? (s - a0) / (a - a0) : s > b ? (b0 - s) / (b0 - b) : 1);
    return [...at].sort((x, y) => x - y).map((s) => [s, s <= a0 || s >= b0 ? 0 : full(s) * share(s)]);
  };
  // Up is barred while the chapter's top shows, and down, past the slack, while its end does.
  const fits = (knots: Knot[]) => offsetAt(knots, top) >= -0.5 && offsetAt(knots, bottom) <= slack + 0.5
    && knots.every(([s, v]) => (s >= top || v >= -0.5) && (s <= bottom || v <= slack + 0.5));
  for (const [up, down] of [[Infinity, Infinity], offset < 0 ? [scroll - top, Infinity] : [Infinity, bottom - scroll], [scroll - top, bottom - scroll]]) {
    const knots = build(up, down);
    if (knots && fits(knots)) return knots;
  }
  // Down into blank space, the way out need not be over by the chapter's end.
  if (offset > 0 && offset > slack && !sway && bottom > scroll) {
    const over = offset - slack, room = bottom - scroll;
    if (over * STEEPEST <= room) {
      const rate = Math.min(EASY, room / over), free = Math.max(0, Math.min(leaveDown, room - over * rate));
      const [a, b] = [scroll - Math.max(0, leaveUp), scroll + free];
      return [[a - offset * EASY, 0], [a, offset], [b, offset], [b + offset * rate, 0]];
    }
  }
  return null;
}

export function offsetAt(knots: readonly Knot[], scroll: number): number {
  if (!knots.length) return 0;
  if (scroll <= knots[0][0]) return knots[0][1];
  for (let i = 1; i < knots.length; i++) {
    const [s, v] = knots[i], [r, u] = knots[i - 1];
    if (scroll <= s) return s === r ? v : u + (v - u) * (scroll - r) / (s - r);
  }
  return knots[knots.length - 1][1];
}

const DURATION = 320;    // shorter than the word panel's own reflow (360), which holds the tapped word still meanwhile
const EASING = 'cubic-bezier(.4, 0, .2, 1)';
const shift = (y: number) => `0px ${y}px`;

interface Held { knots: Knot[]; base: Animation | null; ease: Animation | null; }

/** The columns now slid. One column is a list: with Level columns off a chapter is drawn in several rows. */
export class WordSlide {
  private held = new Map<HTMLElement, Held>();
  private frame = 0;
  private settled: ReturnType<typeof setTimeout> | undefined;

  /** `timeline`: the browser can run an animation on the scroll, so the way out does not wait for this script. */
  constructor(private timeline: () => boolean, private onSettled: () => void, private onActive: (on: boolean) => void) {}

  get active() { return this.held.size > 0; }
  get moving() { return this.settled !== undefined; }

  /** Where the column stands this moment, part-way through a move included. */
  now(el: HTMLElement): number {
    if (!this.held.has(el)) return 0;
    const y = parseFloat(getComputedStyle(el).translate?.split(' ')[1] ?? '');
    return Number.isFinite(y) ? y : 0;
  }
  /** Where it will stand once a move under way is over. */
  rest(el: HTMLElement): number { return offsetAt(this.held.get(el)?.knots ?? [], window.scrollY); }

  /** Where it will stand at another scroll position. */
  restAt(el: HTMLElement, scroll: number): number { return offsetAt(this.held.get(el)?.knots ?? [], scroll); }

  /** Moves columns to these offsets, from where they stand (or from `from`), in one go. An empty list is home. */
  move(els: readonly HTMLElement[], knots: Knot[], { still = false, from }: { still?: boolean; from?: number } = {}) {
    // Before anything is measured: text slid past the end of the book must not make the page longer (b.css).
    if (knots.length) this.onActive(true);
    const calm = still || !!window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    let moves = false;
    for (const el of els) {
      const start = from ?? this.now(el);
      this.drop(el);
      const here = offsetAt(knots, window.scrollY);
      const held: Held = { knots, base: null, ease: null };
      if (!knots.length && (calm || Math.abs(start) < 0.5 || !el.animate)) continue;
      this.held.set(el, held);
      if (knots.length) {
        el.style.translate = shift(here);
        held.base = this.onScroll(el, knots);
      }
      if (!calm && el.animate && Math.abs(start - here) >= 0.5) {
        // Added to the offset underneath, so scrolling during the move is not undone when it ends.
        held.ease = el.animate([{ translate: shift(start - here) }, { translate: shift(0) }],
          { duration: DURATION, easing: EASING, composite: 'add' });
        moves = true;
      }
    }
    if (this.active) window.addEventListener('scroll', this.follow, { passive: true });
    if (moves) {
      clearTimeout(this.settled);
      this.settled = setTimeout(this.settle, DURATION + 20);
    } else if (![...this.held.values()].some(({ ease }) => ease)) this.stop();
  }

  /** Everything home. */
  release(still = false) {
    if (this.held.size) this.move([...this.held.keys()], [], { still });
  }

  /** Takes every offset off, so that the page can be measured as it is laid out. The call it returns puts them back. */
  lift(): () => void {
    const was = [...this.held].map(([el, { knots }]) => ({ el, knots, from: this.now(el) }));
    for (const { el } of was) this.drop(el);
    this.stop();
    return () => {
      for (const { el, knots, from } of was) {
        // A column that Level columns has begun or ceased to clip is moved by another box now.
        if (el.isConnected && slidingBox(el.closest<HTMLElement>('.seg-row > *') ?? el) === el) this.move([el], knots, { from });
      }
    };
  }

  private onScroll(el: HTMLElement, knots: Knot[]): Animation | null {
    const Timeline = (window as unknown as { ScrollTimeline?: new (o: object) => AnimationTimeline }).ScrollTimeline;
    const max = document.documentElement.scrollHeight - document.documentElement.clientHeight;
    if (!this.timeline() || !Timeline || !el.animate || max < 1) return null;
    const inside = knots.filter(([s]) => s > 0 && s < max);
    const frames = [[0, offsetAt(knots, 0)], ...inside, [max, offsetAt(knots, max)]]
      .map(([s, v]) => ({ offset: s / max, translate: shift(v) }));
    return el.animate(frames, { fill: 'both', timeline: new Timeline({ source: document.documentElement, axis: 'block' }) });
  }
  // Also the value underneath where the scroll drives an animation: it shows until the browser has started one.
  private follow = () => {
    if (this.frame) return;
    this.frame = requestAnimationFrame(() => {
      this.frame = 0;
      for (const [el, { knots }] of this.held) if (knots.length) el.style.translate = shift(offsetAt(knots, window.scrollY));
    });
  };
  private settle = () => { this.settled = undefined; this.tidy(); this.onSettled(); };
  private drop(el: HTMLElement) {
    const held = this.held.get(el);
    held?.base?.cancel();
    held?.ease?.cancel();
    if (held) el.style.removeProperty('translate');
    this.held.delete(el);
  }
  private stop() {
    clearTimeout(this.settled);
    this.settled = undefined;
    this.tidy();
  }
  private tidy() {
    for (const [el, { knots }] of this.held) if (!knots.length) this.drop(el);
    if (this.active) return;
    this.onActive(false);
    window.removeEventListener('scroll', this.follow);
    if (this.frame) cancelAnimationFrame(this.frame);
    this.frame = 0;
  }
}

/** The boxes that slide when this column does: its chapter's, or null where the columns are stacked. */
export function slidingBoxes(body: HTMLElement, column: HTMLElement): HTMLElement[] | null {
  const row = column.closest<HTMLElement>('.seg-row');
  if (!row) return null;
  const { left, right } = column.getBoundingClientRect();
  for (const other of row.children) {
    if (other === column) continue;
    const r = other.getBoundingClientRect();
    if (r.width && r.height && r.right > left + 1 && r.left < right - 1) return null;
  }
  const at = [...row.children].indexOf(column);
  const boxes: HTMLElement[] = [];
  for (const each of body.querySelectorAll<HTMLElement>('.seg-row[data-chapter]')) {
    if (each.dataset.chapter !== row.dataset.chapter) continue;
    const box = each.children[at] as HTMLElement | undefined;
    if (box) boxes.push(slidingBox(box));
  }
  return boxes;
}
/** Level columns clips the Greek column and moves the box inside it; without it that inner box has no layout. */
export function slidingBox(column: HTMLElement): HTMLElement {
  const inner = column.parentElement?.classList.contains('lc-row') && column.querySelector<HTMLElement>(':scope > .lc-content');
  return inner || column;
}
