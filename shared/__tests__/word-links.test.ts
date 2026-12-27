import { beforeEach, describe, expect, it } from 'vitest';
import { WordLinks, wrapWords, type WordLinkData } from '../lib/word-links';
import { curlyEnglishHtml } from '../lib/typography';

const words = (html: string) => {
  const el = document.createElement('div');
  el.innerHTML = html;
  const out: string[] = [];
  for (const w of el.querySelectorAll<HTMLElement>('.wl-w')) if ('j' in w.dataset) out[out.length - 1] += w.textContent; else out.push(w.textContent!);
  return { out, text: el.textContent };
};

describe('wrapWords', () => {
  it('keeps the text as it was and leaves spaces outside every span', () => {
    const html = 'Every art, or <em>applied</em> science<button class="fn-marker" data-fn="1.1">1</button> — the end.';
    const wrapped = wrapWords(html);
    const plain = document.createElement('div');
    plain.innerHTML = html;
    expect(words(wrapped).text).toBe(plain.textContent);
    expect(words(wrapped).out).toEqual(['Every', 'art', 'or', 'applied', 'science', 'the', 'end']);
    // A space inside a span stops the browser hyphenating the next word.
    const el = document.createElement('div');
    el.innerHTML = wrapped;
    for (const s of el.querySelectorAll('.wl-w, .wl-g')) expect(s.textContent).not.toMatch(/\s/);
    expect(el.querySelector('button')!.innerHTML).toBe('1');
  });
  it('counts a word a search mark divides once, and one an italic divides twice', () => {
    expect(words(wrapWords('vir<mark>tue</mark> is')).out).toEqual(['virtue', 'is']);
    expect(words(wrapWords('<em>poly</em>theism')).out).toEqual(['poly', 'theism']);
  });
  it('counts as the pipeline counts, through curly quotes and entities', () => {
    const raw = `'Man's good' &amp; "one-sided" men's`;
    expect(words(wrapWords(curlyEnglishHtml(raw))).out).toHaveLength(raw.replace('&amp;', '&').match(/[A-Za-z’'-]+/g)!.length);
  });
});

const PAGE = `
<div class="seg-row" data-chapter="1">
  <div class="greek-col">
    <div class="greek-line" id="L1094a-1"><span class="line-text"><span class="tok">Πᾶσα</span> <span class="tok">τέχνη</span>· </span></div>
    <div class="greek-line" id="L1094a-2"><span class="line-text"><span class="tok">παρ’</span> <span class="tok">αὐτὰς</span>.</span></div>
    <div class="greek-line cont" id="L1094a-2-c"><span class="line-text"><span class="tok">ἄλλο</span></span></div>
  </div>
  <div class="english-col" data-trans="ostwald"><div class="overlay-prose">EN</div></div>
</div>`;
const seg = (html: string) => `<span class="bk-seg">${wrapWords(html)}</span>`;
const data = (over: Partial<WordLinkData['groups'][0]> = {}): WordLinkData => ({
  v: 1, work: 'EN', book: 1, translation: 'ostwald', groups: [{
    chapters: ['1'], words: [8], units: [
      [[['1094a1', 1, 'τέχνη']], [[1, 'art']], [[2, 'or'], [3, 'craft']], []],
      [[['1094a2', 0, "παρ'"], ['1094a2', 1, 'αὐτὰς']], [[4, 'beyond']], [], [[5, 'the'], [6, 'activity']]],
      [[['1094a2', 2, 'ἄλλο']], [], [], []],
    ], ...over }],
});
let body: HTMLElement;
const draw = (english: string) => { body.innerHTML = PAGE.replace('EN', english); };
const marks = (kind: string) => [...body.querySelectorAll(`[data-wl="${kind}"]`)].map((e) => e.textContent);
const tok = (form: string) => [...body.querySelectorAll<HTMLElement>('.tok')].find((t) => t.textContent === form)!;

describe('WordLinks', () => {
  it('counts one word where a number stands just before its apostrophe', () => {
    // The page curls each run by itself, so the "'s" after a Bekker number opens with ‘.
    draw(seg('Every art') + seg('‘s or craft, beyond the activity'));
    const d = data({ words: [7], units: [[[['1094a1', 1, 'τέχνη']], [[1, "art's"]], [[2, 'or']], []]] });
    const links = new WordLinks(body, d);
    expect(links.report).toEqual({ links: 2, skipped: 0, chaptersOut: [] });
    // A quotation that opens at a number is still a word of its own.
    draw(seg('Every art ') + seg('‘or craft, beyond the activity'));
    expect(new WordLinks(body, data({ words: [7], units: [[[['1094a1', 1, 'τέχνη']], [[1, 'art']], [[2, 'or']], []]] })).report.links).toBe(2);
  });

  it('keeps the sentence dark for a word without English, by its nearest neighbour that has some (τινὰ, 1094a5)', () => {
    const greek = (n: number, words: string) => `<div class="greek-line" id="L1094a-${n}"><span class="line-text">${words.split(' ').map((w) => w.replace(/^([^.·,]+)(.*)$/, '<span class="tok">$1</span>$2')).join(' ')}</span></div>`;
    body.innerHTML = `<div class="seg-row" data-chapter="1"><div class="greek-col">${greek(4, 'ἔργα τινά.')}${greek(5, "ὧν δ’ εἰσὶ τέλη τινὰ παρὰ τὰς πράξεις, βελτίω. τε μέν.")}</div>
      <div class="english-col" data-trans="ostwald"><div class="overlay-prose">${seg('It is a product. In cases where the end lies beyond the action it is better. More.')}</div></div></div>`;
    // It 0, product 3, In 4, beyond 10, action 12, better 15, More 16.
    const links = new WordLinks(body, { v: 1, work: 'EN', book: 1, translation: 'ostwald', groups: [{ chapters: ['1'], words: [17], units: [
      [[['1094a4', 0, 'ἔργα']], [[3, 'product']], [], []],
      [[['1094a4', 1, 'τινά']], [], [], []],
      [[['1094a5', 3, 'τέλη']], [], [], [[16, 'More']]],            // only Supplied: a poor guide to the place
      [[['1094a5', 4, 'τινὰ']], [], [], []],
      [[['1094a5', 5, 'παρὰ'], ['1094a5', 6, 'τὰς'], ['1094a5', 7, 'πράξεις']], [[10, 'beyond'], [12, 'action']], [], []],
      [[['1094a5', 9, 'τε']], [], [], []], [[['1094a5', 10, 'μέν']], [], [], []],
    ] }] });
    expect(links.report).toEqual({ links: 4, skipped: 0, chaptersOut: [] });
    const dark = (sel: string) => [...body.querySelectorAll(`${sel}[data-wl-ctx]`)].map((e) => e.textContent).join(' ');
    links.show(tok('τινὰ'));
    expect(body.hasAttribute('data-wl-on')).toBe(true);
    expect(dark('.tok')).toBe('ὧν δ’ εἰσὶ τέλη τινὰ παρὰ τὰς πράξεις βελτίω');
    expect(dark('.wl-w')).toBe('In cases where the end lies beyond the action it is better');
    expect([...body.querySelectorAll('[data-wl]')].map((e) => e.textContent)).toEqual(['τινὰ']);    // no English lights
    expect([links.partners(), links.spoken()]).toEqual([[], 'No English for this word']);
    // A sentence in which no word has English: nothing fades, as before.
    links.show(tok('τε'));
    expect([body.hasAttribute('data-wl-on'), dark('.tok'), dark('.wl-w')]).toEqual([false, '', '']);
  });

  it('names the nearest Literal partner to bring level, or the nearest of any kind when none is Literal', () => {
    draw(seg('Every art or craft, beyond the activity itself'));
    const links = new WordLinks(body, data({ units: [
      [[['1094a1', 1, 'τέχνη']], [[1, 'art'], [6, 'activity']], [[2, 'or']], []],
      [[['1094a2', 1, 'αὐτὰς']], [], [[4, 'beyond']], [[5, 'the']]],
    ] }));
    const place = (el: Element, top: number) => { el.getClientRects = () => [{ top, height: 10 }] as unknown as DOMRectList; };
    const word = (t: string) => [...body.querySelectorAll('.wl-w')].find((e) => e.textContent === t)!;
    place(tok('τέχνη'), 100); place(tok('αὐτὰς'), 100);
    place(word('art'), 400); place(word('or'), 110); place(word('activity'), 300); place(word('beyond'), 50); place(word('the'), 120);
    links.show(tok('τέχνη'));
    expect(links.nearest()?.textContent).toBe('activity');        // the Loose "or" is nearer, but it is not Literal
    links.show(tok('αὐτὰς'));
    expect(links.nearest()?.textContent).toBe('the');
    links.show(word('art') as HTMLElement);
    expect(links.nearest()).toBe(tok('τέχνη'));
    links.clear();
    expect(links.nearest()).toBeNull();
  });

  beforeEach(() => {
    body = document.createElement('div');
    draw(seg('Every art or craft. beyond the acti') + seg('vity ends'));
  });

  it('lights a wrong word for nobody: a changed word loses its link and only its own', () => {
    draw(seg('Every skill or craft. beyond the activity ends'));
    const links = new WordLinks(body, data());
    expect(links.report).toEqual({ links: 5, skipped: 1, chaptersOut: [] });
    links.show(tok('τέχνη'));
    expect(marks('lit')).toEqual(['τέχνη']);
    expect(marks('loose')).toEqual(['or', 'craft']);
  });
  it('leaves a chapter out when a word was added inside it', () => {
    draw(seg('Every fine art or craft. beyond the activity ends'));
    const links = new WordLinks(body, data());
    expect(links.report.chaptersOut).toEqual(['1']);
    expect(links.wordAt(tok('τέχνη'))).toBeNull();
  });
  it('allows text after the chapter, as the page prints it at some column breaks', () => {
    draw(seg('Every art or craft. beyond the activity ends') + ' ' + seg('Next chapter here'));
    expect(new WordLinks(body, data()).report).toEqual({ links: 6, skipped: 0, chaptersOut: [] });
  });
  it('leaves a chapter out when one of its words is gone', () => {
    draw(seg('Every art or craft. beyond the activity'));
    expect(new WordLinks(body, data()).report.chaptersOut).toEqual(['1']);
  });
  it('skips a unit whose Greek does not match', () => {
    tok('τέχνη').textContent = 'πρᾶξις';
    expect(new WordLinks(body, data()).report).toMatchObject({ links: 3, skipped: 3 });
  });

  it('joins a word that a Bekker number divides, and reads both parts of a divided line', () => {
    const links = new WordLinks(body, data());
    expect(links.report).toEqual({ links: 6, skipped: 0, chaptersOut: [] });
    links.show(tok('αὐτὰς'));
    expect(marks('lit')).toEqual(['παρ’', 'αὐτὰς', 'beyond']);
    expect(marks('sup')).toEqual(['the', 'acti', 'vity']);
  });
  it('lights both ways, with the sentence kept and the rest faded', () => {
    const links = new WordLinks(body, data());
    links.show(tok('τέχνη'));
    expect(body.hasAttribute('data-wl-on')).toBe(true);
    expect([...body.querySelectorAll('.tok[data-wl-ctx]')].map((t) => t.textContent)).toEqual(['Πᾶσα', 'τέχνη']);
    expect([...body.querySelectorAll('.wl-w[data-wl-ctx]')].map((t) => t.textContent)).toEqual(['Every', 'art', 'or', 'craft']);
    expect(links.spoken()).toBe('Literal: art. Loose: or craft');
    const craft = [...body.querySelectorAll<HTMLElement>('.wl-w')].find((w) => w.textContent === 'craft')!;
    links.show(craft);
    expect(links.partners()).toEqual([tok('τέχνη')]);
    links.clear();
    expect(body.innerHTML).not.toMatch(/data-wl/);
  });
  it('a Greek word without English lights alone and fades nothing', () => {
    const links = new WordLinks(body, data());
    expect(links.show(tok('ἄλλο'))).toBe(true);
    expect(body.hasAttribute('data-wl-on')).toBe(false);
    expect(links.away(0, 100)).toBeNull();
  });
  it('points the way when every partner is out of sight', () => {
    const links = new WordLinks(body, data());
    links.show(tok('τέχνη'));
    const at = (y: number) => body.querySelectorAll<HTMLElement>('.wl-w').forEach((w) => { w.getBoundingClientRect = () => new DOMRect(0, y, 10, 20); });
    at(900); expect(links.away(60, 700)).toMatchObject({ up: false, text: 'art or craft' });
    at(-50); expect(links.away(60, 700)).toMatchObject({ up: true });
    at(300); expect(links.away(60, 700)).toBeNull();
  });
});
