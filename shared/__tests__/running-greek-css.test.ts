import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';

// happy-dom lays nothing out, so the running-Greek siglum is held here by its
// rule; the measured check is in the PR (#247): Chrome, column widths 480–1440.
const css = readFileSync(`${process.cwd()}/styles/b.css`, 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
const rule = (sel: string) => {
  const at = css.indexOf(`${sel} {`);
  return at < 0 ? '' : css.slice(at, css.indexOf('}', at));
};

describe('running Greek quotation sigla', () => {
  const sigla = rule('.dir-b .b-text.running-greek .b-gc .quotation-sigla');

  it('has a rule to check', () => {
    expect(sigla).not.toBe('');
  });

  it('stays on its quotation\'s line: inline before it is taken out of flow, no top', () => {
    // global.css makes it flex; a block-level static position is the next line.
    expect(sigla).toMatch(/display:\s*inline\s*;/);
    expect(sigla).toMatch(/top:\s*auto/);
  });

  it('is left out of a copy, so it cannot split two lines\' words', () => {
    expect(sigla).toMatch(/(^|[;{\s])user-select:\s*none/);
  });
});
