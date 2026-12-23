// A translation's italics come beside its text (EnglishChunk.italics), so the
// words themselves hold no markup. The reader marks them with two private-use
// characters in the run it is about to draw, and turns those into tags last.
const OPEN = '\uE000';
const CLOSE = '\uE001';

/** The runs of a flow whose joined text begins at `from`, italics marked. */
export function markItalics<T extends { text: string | null }>(parts: T[], from: number, italics: [number, number][] = []): T[] {
  if (!italics.length) return parts;
  let at = from;
  return parts.map(part => {
    if (part.text === null) return part;
    const start = at;
    at += part.text.length;
    let text = '';
    let done = 0;
    for (const [a, b] of italics) {
      const lo = Math.max(a - start, done);
      const hi = Math.min(b - start, part.text.length);
      if (lo >= hi) continue;
      text += part.text.slice(done, lo) + OPEN + part.text.slice(lo, hi) + CLOSE;
      done = hi;
    }
    return done ? { ...part, text: text + part.text.slice(done) } : part;
  });
}

/** Marked italics as tags. A run is marked open and closed, so they balance. */
export function italicTags(html: string): string {
  return html.replaceAll(OPEN, '<em>').replaceAll(CLOSE, '</em>');
}
