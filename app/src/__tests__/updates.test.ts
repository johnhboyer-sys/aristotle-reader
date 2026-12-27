import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { bodyHtml, inlineHtml, longDate, newsLine, pictures, shortDate, updates } from '../lib/updates';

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
    expect(inlineHtml('[note](/EN/**a**) and *b*')).toBe('<a href="/EN/%2A%2Aa%2A%2A">note</a> and <em>b</em>');
    expect(inlineHtml('**see *this* now**')).toBe('<strong>see <em>this</em> now</strong>');
    expect(inlineHtml('[a](javascript:b)')).toBe('[a](javascript:b)');
  });
  it('keep an address whole when it holds brackets', () => {
    const wiki = 'https://en.wikipedia.org/wiki/Physics_(Aristotle)';
    expect(inlineHtml(`[*Physics*](${wiki}).`)).toBe(`<a href="${wiki}"><em>Physics</em></a>.`);
    expect(inlineHtml(`(see [a](${wiki}#V_(3)_x) and [b](/EN/))`, '/x')).toBe(`(see <a href="${wiki}#V_(3)_x">a</a> and <a href="/x/EN/">b</a>)`);
    expect(inlineHtml('[a](/x(y) z')).toBe('<a href="/x(y">a</a> z');       // a bracket with no pair: as before
    expect(inlineHtml('[a](https://) [b](/)')).toBe('[a](https://) <a href="/">b</a>');
    expect(inlineHtml('[a](/one)(two)')).toBe('<a href="/one">a</a>(two)');
  });
  it('head the home page with the newest, and with nothing when there is none', () => {
    expect(newsLine([{ date: '2026-12-26', title: 'The *new* site', body: 'x' }, { date: '2026-11-16', title: 'Old', body: 'x' }], '/x'))
      .toEqual({ href: '/x/updates/#2026-12-26', text: 'Updated December 26: The new site' });
    expect(newsLine([])).toBeNull();
    // The page itself must not reach for a first post that may not be there.
    expect(readFileSync(join(process.cwd(), 'src/pages/index.astro'), 'utf8')).not.toMatch(/updates\[0\]/);
  });
  it('print two stars as bold, and a line that is all bold as a heading', () => {
    expect(bodyHtml('**Why?**\nWords.\n\n**The swap.** A *line*\n- **b**'))
      .toBe('<h3>Why?</h3><p>Words.</p><p><strong>The swap.</strong> A <em>line</em></p><ul><li><strong>b</strong></li></ul>');
    expect(bodyHtml('**Why *Politics* matters**\n**One** and **two**\nA **bold *title* here**'))
      .toBe('<h3>Why <em>Politics</em> matters</h3><p><strong>One</strong> and <strong>two</strong></p><p>A <strong>bold <em>title</em> here</strong></p>');
    for (const u of updates) expect(bodyHtml(u.body)).not.toMatch(/\*|\]\(/);
  });
  it('show only pictures that are in public/updates', () => {
    const body = 'A\n\n![The *old* card](/updates/old-review.png)\n\nB';
    expect(pictures(body)).toEqual(['/updates/old-review.png']);
    expect(bodyHtml(body, '/x', () => [10, 20])).toContain('<img src="/x/updates/old-review.png" alt="Screenshot; the caption below describes it" width="10" height="20" /></a><figcaption>The <em>old</em> card</figcaption>');
    for (const u of updates) for (const path of pictures(u.body)) {
      expect(existsSync(join(process.cwd(), 'public', path)), path).toBe(true);
    }
  });
  it('give the day whatever the time zone', () => {
    expect(longDate('2026-12-26')).toBe('December 26, 2026');
    expect(shortDate('2026-11-16')).toBe('November 16');
  });
});
