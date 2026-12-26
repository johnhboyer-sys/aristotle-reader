import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { bodyHtml, inlineHtml, longDate, pictures, shortDate, updates } from '../lib/updates';

describe('updates', () => {
  it('are dated once each, newest first, with words in every post', () => {
    const dates = updates.map(u => u.date);
    expect(dates.length).toBeGreaterThan(0);
    expect(dates).toEqual([...new Set(dates)].sort().reverse());
    for (const u of updates) {
      expect(u.date).toMatch(/^\d{4}-\d{2}-\d{2}$/);
      expect(u.title.trim()).not.toBe('');
      expect(u.body.trim()).not.toBe('');
    }
  });
  it('hold no unfinished draft', () => {
    for (const u of updates) expect(u.body).not.toMatch(/goes here/i);
  });
  it('print bullets, italics, and links, and escape the rest', () => {
    expect(bodyHtml('One <b>\n\n- *Ethics*\n- two', '')).toBe('<p>One &lt;b&gt;</p><ul><li><em>Ethics</em></li><li>two</li></ul>');
    expect(inlineHtml('[*Politics*](/Pol/book/1/)', '/x')).toBe('<a href="/x/Pol/book/1/"><em>Politics</em></a>');
    expect(inlineHtml('[a](javascript:b)')).toBe('[a](javascript:b)');
  });
  it('show only pictures that are in public/updates', () => {
    const body = 'A\n\n![The *old* card](/updates/old-review.png)\n\nB';
    expect(pictures(body)).toEqual(['/updates/old-review.png']);
    expect(bodyHtml(body, '/x', () => [10, 20])).toContain('<img src="/x/updates/old-review.png" alt="Screenshot of a review card" width="10" height="20" /></a><figcaption>The <em>old</em> card</figcaption>');
    for (const u of updates) for (const path of pictures(u.body)) {
      expect(existsSync(fileURLToPath(new URL(`../../public${path}`, import.meta.url))), path).toBe(true);
    }
  });
  it('give the day whatever the time zone', () => {
    expect(longDate('2026-12-26')).toBe('December 26, 2026');
    expect(shortDate('2026-11-16')).toBe('November 16');
  });
});
