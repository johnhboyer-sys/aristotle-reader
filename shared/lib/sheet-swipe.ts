// Swiping the phone's word card (John, 1 January 2027). Down on the card closes it all; down on the dictionary entry,
// at its top, closes the entry; up on the card opens the entry.
//
// Touch events, not pointer events: on an iPhone only a cancelled touchmove keeps the passage from scrolling behind the
// card, and the entry from bouncing. The phone may take a touch over (its own pull-down gesture, near the foot of the
// screen): a swipe that had begun still counts, so touchcancel ends it as touchend does.

export interface SheetSwipe {
  /** The entry, when it is open. */
  entry: () => HTMLElement | null;
  /** The rows, which scroll when there are more than fit. */
  rows: () => HTMLElement | null;
  close: () => void;
  closeEntry: () => void;
  openEntry: () => void;
}

/** What a finished swipe asks for: 'down', 'up', or null for one too small to mean it. `dy` px over `ms`. */
export function swipeMeant(dy: number, ms: number): 'down' | 'up' | null {
  const far = Math.abs(dy), quick = far > 9 && far / Math.max(ms, 1) > 0.2;
  return far > 22 || quick ? (dy > 0 ? 'down' : 'up') : null;
}

const AWAY = 150;      // ms; the sheet's slide out of sight (b.css, .b-sheet)
const lessMotion = () => !!window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

export function sheetSwipe(sheet: HTMLElement, to: SheetSwipe) {
  let g: { x: number; y: number; at: number; dy: number; on: boolean; entry: HTMLElement | null; scroller: HTMLElement | null } | null = null;
  let timer: ReturnType<typeof setTimeout> | undefined;
  let moved: HTMLElement | null = null;       // what a finger has dragged, or a swipe is sending away
  /** Calls off a swipe, or the closing it asked for, and puts everything back: a second finger, or another word. */
  const reset = () => {
    clearTimeout(timer);
    g = null;
    if (moved) { moved.style.transition = ''; moved.style.transform = ''; moved = null; }
  };

  const start = (e: TouchEvent) => {
    reset();
    if (e.touches.length !== 1) return;
    const target = e.target as Element, t = e.touches[0];
    const entry = to.entry(), rows = to.rows();
    const inEntry = entry?.contains(target) ? entry : null;
    const scroller = inEntry ?? (rows?.contains(target) && rows.scrollHeight > rows.clientHeight + 1 ? rows : null);
    g = { x: t.clientX, y: t.clientY, at: performance.now(), dy: 0, on: false, entry: inEntry, scroller };
  };
  const move = (e: TouchEvent) => {
    if (!g) return;
    const t = e.touches[0], dy = t.clientY - g.y;
    if (!g.on && g.scroller) {
      // It scrolls as usual, unless it is at its top and the finger goes down. A tremble the other way decides nothing
      // yet; once the phone is scrolling it, the move cannot be cancelled and is no longer ours.
      if (g.scroller.scrollTop > 0 || dy <= -5 || !e.cancelable) { g = null; return; }
      if (dy <= 0) return;
    }
    if (e.cancelable) e.preventDefault();
    if (!g.on && Math.abs(dy) < 5 && Math.abs(t.clientX - g.x) < 5) return;
    g.on = true;
    g.dy = dy;
    const el = moved = g.entry ?? sheet;
    el.style.transition = 'none';
    el.style.transform = dy > 0 ? `translateY(${dy}px)` : g.entry ? '' : `translateY(${Math.max(-14, dy / 5)}px)`;
  };
  const end = () => {
    const d = g;
    g = null;
    if (!d?.on) return;
    const el = d.entry ?? sheet, meant = swipeMeant(d.dy, performance.now() - d.at);
    el.style.transition = '';
    if (meant !== 'down') {
      el.style.transform = '';
      moved = null;
      if (meant === 'up' && !d.entry && !to.entry()) to.openEntry();
      return;
    }
    const done = d.entry ? to.closeEntry : to.close;
    if (lessMotion()) { done(); return; }
    el.style.transform = 'translateY(110%)';
    timer = setTimeout(() => { moved = null; done(); }, AWAY);
  };

  sheet.addEventListener('touchstart', start, { passive: true });
  sheet.addEventListener('touchmove', move, { passive: false });
  sheet.addEventListener('touchend', end);
  sheet.addEventListener('touchcancel', end);
  return {
    reset,
    destroy() {
      clearTimeout(timer);
      sheet.removeEventListener('touchstart', start);
      sheet.removeEventListener('touchmove', move);
      sheet.removeEventListener('touchend', end);
      sheet.removeEventListener('touchcancel', end);
    },
  };
}
