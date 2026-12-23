import { describe, expect, it } from 'vitest';
import { italicTags, markItalics } from '../lib/italics';
import { markEnglishHtml } from '../lib/english-hit';
import { curlyEnglishHtml } from '../lib/typography';

const draw = (parts: { text: string | null }[], units: string[][] = []) =>
  parts.map(p => p.text === null ? '|' : curlyEnglishHtml(italicTags(markEnglishHtml(p.text, units, false)))).join('');

describe('italics beside the text', () => {
  const text = "soul 'qua' form\nand the body";
  const parts = [{ text: "soul 'qua' form" }, { text: '\n' }, { text: null }, { text: 'and the body' }];

  it('leaves the runs alone when a translation has none', () => {
    expect(markItalics(parts, 0)).toBe(parts);
  });

  it('marks the run its offset falls in, counted from the start of the slice', () => {
    const shifted = [[106, 109], [124, 128]] as [number, number][];
    expect(text.slice(6, 9) + text.slice(24, 28)).toBe('quabody');
    expect(draw(markItalics(parts, 100, shifted))).toBe('soul ‘<em>qua</em>’ form\n|and the <em>body</em>');
  });

  it('ignores a run outside the slice and closes one at its edge', () => {
    expect(draw(markItalics([{ text: 'form' }], 11, [[0, 4], [11, 20]]))).toBe('<em>form</em>');
  });

  it('keeps search marks inside the italics', () => {
    expect(draw(markItalics(parts, 0, [[6, 9]]), [['qua']])).toBe('soul ‘<em><mark>qua</mark></em>’ form\n|and the body');
  });
});
