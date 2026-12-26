import { describe, expect, it } from 'vitest';
import { resolveHomePlace } from '../lib/home-resume';

// Metaphysics VII.3 ends with 1029b3-12, and VII.4 opens at 1029b1.
const chapters = { 7: [
  { chapter: '3', column: '1028b', line: '33', bekker: '1028b33–1029b12', tail: { column: '1029b', from: 3, to: 12 } },
  { chapter: '4', column: '1029b', line: '1', bekker: '1029b1–1030b13' },
] };
const columns = { '1029b': [{ book: 7, lo: 1, hi: 34 }] };

describe('a saved place in lines that end a chapter out of order', () => {
  it('names the chapter the line is printed in', () => {
    const of = (cite: string) => resolveHomePlace(7, cite, chapters, columns).chapter;
    expect(['1029b1', '1029b2', '1029b3', '1029b5', '1029b12', '1029b13'].map(of))
      .toEqual(['4', '4', '3', '3', '3', '4']);
  });
});
