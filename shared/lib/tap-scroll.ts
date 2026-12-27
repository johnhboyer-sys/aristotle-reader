// Where the page goes after a tap on a word: nowhere if the word and its match are in sight, else the shortest way to
// where they are. The tapped word comes first, and its match as near as that allows.

/** A line of text by its top at any scroll position. A column that Level columns or a slide moves has its own way. */
export interface Placed { at: (scroll: number) => number; height: number; }

export interface Sight {
  scroll: number;       // now
  max: number;          // as far as the page goes
  top: number;          // the foot of the bar
  bottom: number;       // the foot of the window, or the top of the phone's word panel
  spare: number;        // kept clear at both edges, once the page has to move
}

const STEP = 2;
const SLOWEST = 4;      // Level columns can hold the Greek back to a quarter of the page's pace for a long way

/** The scroll position nearest to `scroll` that puts a line at `y`, or as near to it as the page goes. Tried outward in
 * steps, not by the line's own rate: Level columns lets it stand still for a stretch, where a rate leads nowhere. */
export function scrollPlacing(line: Placed, y: number, scroll: number, max: number): number {
  const off = (s: number) => Math.abs(line.at(s) - y);
  let best = scroll, least = off(scroll);
  const consider = (s: number) => { if (s >= 0 && s <= max && off(s) < least - 0.01) { best = s; least = off(s); } };
  const reach = SLOWEST * least + 400;
  for (let d = STEP; d <= reach && least > STEP; d += STEP) { consider(scroll + d); consider(scroll - d); }
  consider(0); consider(max);
  for (let d = STEP / 2, from = best; d >= 0.25; d /= 2, from = best) { consider(from + d); consider(from - d); }
  return best;
}

/** The scroll position to go to, or null to stay. */
export function tapScroll(word: Placed, match: Placed | null, { scroll, max, top, bottom, spare }: Sight): number | null {
  const miss = ({ at, height }: Placed, s: number, room: number) =>
    Math.max(0, top + room - at(s), at(s) + height - (bottom - room));
  if (!miss(word, scroll, 0) && !(match && miss(match, scroll, 0))) return null;
  // Too little room for a clear line at both edges (a short window): share what there is.
  const room = Math.max(0, Math.min(spare, (bottom - top - word.height) / 2));
  const reach = SLOWEST * (bottom + Math.max(Math.abs(word.at(scroll)), match ? Math.abs(match.at(scroll)) : 0));
  /** The nearest place with the least of the first cost, then of the second. */
  const least = (...costs: ((s: number) => number)[]) => {
    let best = scroll, least = costs.map((c) => c(scroll));
    const consider = (s: number) => {
      if (s < 0 || s > max) return;
      const here = costs.map((c) => c(s));
      const d = here.findIndex((v, i) => Math.abs(v - least[i]) > 0.01);
      if (d >= 0 && here[d] < least[d]) { best = s; least = here; }
    };
    // Outward, so the first place that costs nothing is the nearest.
    for (let d = STEP; d <= reach && least.some((v) => v > 0.01); d += STEP) { consider(scroll + d); consider(scroll - d); }
    consider(max); consider(0);
    return best;
  };
  const both = (margin: number) => (s: number) => miss(word, s, margin) + (match ? miss(match, s, margin) : 0);
  // Both in sight, with as much to spare as they leave; or else the word with its line to spare, and the match as near as it comes.
  let best = least(both(0), both(room));
  if (match && both(0)(best)) best = least((s) => miss(word, s, room), (s) => miss(match, s, 0));
  return Math.abs(best - scroll) < 1 ? null : best;
}
