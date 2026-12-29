// Where a line number stands twice (repeated-lines.test.ts), the passage beside a hit, placed by its word
// (lib/level-window): the Greek beside an English word is the line level with it and not its namesake, and an English
// number is tied to the line it means. Small fixtures, then every place the corpus has.
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import type { BookData, GreekLine, Segment } from '../lib/data';
import { englishPlace, translationTexts } from '../lib/english-hit';
import { levelEnglish, levelLine, levelPlaces, numberOrder } from '../lib/level-window';
import { pairContext, pairEnglishWindow, pairGreekBoth, pairGreekWindow, pairUnits, printedAt, unitAtEnglish, unitAtGreek, type PairUnit } from '../lib/paired-hit';
import { englishWords } from '../lib/search';
import { getWork } from '../lib/works';

const T = { id: 'main', slot: 'english' as const };
type Spec = [name: string, text: string];
// "20", "20a", "20~2": the line's number, letter and standing.
const line = ([name, text]: Spec): GreekLine => {
  const [, n, sub, again] = /^(\d+)([a-z])?(?:~(\d))?$/.exec(name)!;
  return { n: Number(n), ...(sub ? { sub } : {}), ...(again ? { again: Number(again) } : {}), text,
    tokens: [...text.matchAll(/[α-ω]+/g)].map(m => ({ t: m[0], o: m.index!, k: m[0] })) };
};
const named = (l?: { n: number; sub?: string; again?: number } | null) => l && `${l.n}${l.sub ?? ''}${l.again ? `~${l.again}` : ''}`;

describe('pairGreekBoth, where a number stands twice', () => {
  const seg = { id: '1:1a', column: '1a', english: null, greek: ([['15', 'α'], ['16', 'β'], ['9', 'γ'], ['10', 'δ'], ['16~2', 'ε'], ['17', 'ζ'], ['18', 'η']] as Spec[]).map(line) } as Segment;
  const both = (a: string, b: string, context: '1' | '3') =>
    pairGreekBoth(seg, { greek: seg.greek } as unknown as PairUnit, line([a, '']), line([b, '']), context).greek.map(named);
  it('shows the line it is given, not its namesake', () => {
    expect(both('16~2', '16', '1')).toEqual(['16~2']);
    expect(both('16', '16', '1')).toEqual(['16']);
    expect(both('16~2', '16', '3')).toEqual(['10', '16~2', '17']);
    expect(both('16', '16', '3')).toEqual(['15', '16', '9']);
  });
  it('takes the other place, a number alone, for the nearer of the two', () => {
    expect(both('17', '16', '3')).toEqual(['10', '16~2', '17', '18']);
    expect(both('15', '16', '3')).toEqual(['15', '16', '9']);
  });
});

describe('a column printed out of number order', () => {
  const order = (...specs: Spec[]) => {
    const greek = specs.map(line);
    const words = greek.flatMap(l => l.tokens.map(t => t.t));
    return numberOrder(greek)?.map(i => words[i]).join(' ') ?? null;
  };
  it('is put in it, each word once', () => {
    expect(order(['1', 'α'], ['2', 'β'], ['5', 'ε ζ'], ['3', 'γ'], ['4', 'δ'], ['6', 'η'])).toBe('α β γ δ ε ζ η');
    expect(order(['3', 'γ'], ['1', 'α'], ['2', 'β'])).toBe('α β γ');
  });
  it("moves the words in the editor's brackets, wherever they open and close", () => {
    expect(order(['1', 'α'], ['5', '<ε,> β'], ['2', 'γ'], ['3', 'δ'], ['6', 'ζ'])).toBe('α β γ δ ε ζ');
    expect(order(['1', 'α'], ['4', 'δ'], ['5', 'ε. <β'], ['2', 'γ>.'], ['5~2', 'ζ'])).toBe('α β γ δ ε ζ');
  });
  it('is nothing where the numbers rise, once or twice the same', () => {
    expect(order(['1', 'α'], ['2', 'β'], ['2a', 'γ'], ['2~2', 'δ'], ['3', 'ε'])).toBeNull();
  });
});

// De Anima 430b in little: the first 20 goes on with a sentence, two supplied lines follow, the second opens one.
describe('an English number that stands for two lines', () => {
  const words = (n: number, w: string) => Array.from({ length: n }, () => w).join(' ');
  const greek = ([['15', `${words(6, 'α')},`], ['20', 'β β.'], ['20a', words(6, 'γ')], ['20b', `${words(6, 'γ')}.`], ['20~2', words(6, 'δ')], ['25', words(6, 'ε')]] as Spec[]).map(line);
  const book = (before: string, after: string): BookData => {
    const text = `${before} ${after} ${words(6, 'fine')}.`;
    return { book: 1, segments: [{ id: '1:1b', column: '1b', greek, english: { text, notes: [], markers: [], bekker: [
      { n: 15, offset: 0, real: true }, { n: 20, offset: before.length + 1, real: true }, { n: 25, offset: before.length + after.length + 2, real: true }] },
    chapterStarts: [{ chapter: '1', beforeLine: 15, wordIndex: 0, engOffset: 0, bekker: '' }] }] };
  };
  const lineOf = (b: BookData, word: string) => named(levelLine(levelPlaces(b, T, undefined)!, b.segments[0],
    englishWords(b.segments[0].english!.text).findIndex(w => w.word === word)));
  it('means the second where both open a sentence, and none of the English before is spread over the lines between', () => {
    const b = book(`Aaa ${words(5, 'aaa')} time space.`, `Points ${words(5, 'ddd')}.`);
    expect(['space', 'points'].map(w => lineOf(b, w))).toEqual(['20', '20~2']);
    expect(levelEnglish(levelPlaces(b, T, undefined)!, b.segments[0], 20, 20, 1)).toContain('Points');
  });
  it('means the first where the English goes on', () => {
    const b = book(`Aaa ${words(5, 'aaa')},`, `whether time or space. Points ${words(5, 'ddd')}.`);
    expect(lineOf(b, 'whether')).toBe('20');
  });
});

// The real books, where the corpus is built.
const DIST = resolve(process.cwd(), '../build/dist');
const real = (work: string, n: number): BookData => JSON.parse(readFileSync(`${DIST}/${work}/book-0${n}.json`, 'utf8'));
describe.skipIf(!existsSync(`${DIST}/Phys/book-05.json`))('the six places (needs the built corpus)', () => {
  const at = (work: string, n: number, column: string, id: string) => {
    const book = real(work, n), t = getWork(work)!.translations.find(x => x.id === id)!;
    return { book, t, ix: pairUnits(book, [t]), places: levelPlaces(book, t, undefined), seg: book.segments.find(s => s.column === column)! };
  };
  // What Search.svelte draws beside each way.
  const greekBeside = ({ book, t, ix, places, seg }: ReturnType<typeof at>, phrase: string, context: '1' | '3' = '1') => {
    const host = [seg, ...book.segments].find(s => translationTexts(s, t).join(' ').includes(phrase))!;
    const text = translationTexts(host, t).join(' ');
    const words = englishWords(text), pos = words.findIndex(w => w.start === text.indexOf(phrase));
    const unit = unitAtEnglish(ix, host, t, pos), home = book.segments.find(s => s.column === unit.section)!;
    const n = englishPlace(host, t, [pos], [words[pos].word], false)!.line;
    const level = home === host && places ? levelLine(places, host, pos) : null;
    const display = pairContext(ix, home, unit, context);
    const win = level ? pairGreekBoth(home, display, level, { n }, context) : pairGreekWindow(home, display, n, context);
    return win.greek.map(l => `${home.column}${named(l)}`);
  };
  const englishBeside = ({ book, t, ix, places, seg }: ReturnType<typeof at>, name: string) => {
    const l = seg.greek.find(x => named(x) === name)!, pos = seg.greek.slice(0, seg.greek.indexOf(l)).reduce((n, x) => n + x.tokens.length, 0);
    const from = printedAt(book.segments, seg, t, l.n, l.again);
    return (places && levelEnglish(places, seg, pos, pos, 20)) || pairEnglishWindow(from.seg, t, pairContext(ix, seg, unitAtGreek(ix, seg, pos), '1'), from.line, 20);
  };

  it.each([
    ['APr', 2, '68a', 'jenkinson', 'syllogisms have been put', '68a11'],
    ['APr', 2, '68a', 'jenkinson', 'When A belongs to the whole', '68a16~2'],
    ['APr', 2, '68a', 'owen', 'when A is present with the whole', '68a16~2'],
    ['APr', 2, '68a', 'owen', 'impossible; as if what', '68a16'],
    ['DA', 3, '430b', 'smith', 'Points and similar', '430b20~2'],
    ['DA', 3, '430b', 'smith', 'temporal or spatial', '430b20'],
    ['DA', 3, '430b', 'wallace', 'whether it be so in time', '430b20'],
    ['Phys', 3, '205a', 'hardie', 'This indeed is the reason', '205a25~2'],
    ['Phys', 3, '205b', 'hardie', 'there would be an empty', '205b1'],
    ['Phys', 3, '205b', 'hardie', 'Anaxagoras gives', '205b1~2'],
    ['Phys', 5, '226b', 'hardie', 'Things are said to be in contact', '226b23'],
    ['Phys', 5, '226b', 'hardie', "contrary that is 'last'", '226b27'],
    ['Phys', 5, '227a', 'hardie', "continuous' is a subdivision", '227a10~2'],
  ] as const)('%s %i, %s in %s: beside "%s" stands %s', (work, n, column, id, phrase, want) => {
    expect(greekBeside(at(work, n, column, id), phrase)).toEqual([want]);
  });
  it('puts the end of the sentence borrowed into 226b beside the first 227a10', () => {
    expect(greekBeside(at('Phys', 5, '227a', 'hardie'), 'must imply a pair of contraries', '3')).toContain('227a10');
  });
  it.each([
    ['APr', 2, '68a', 'jenkinson', '16', 'But this is impossible'],
    ['APr', 2, '68a', 'jenkinson', '16~2', 'When A belongs to the whole'],
    ['APr', 2, '68a', 'owen', '16~2', 'when A is present with the whole'],
    ['DA', 3, '430b', 'smith', '20', 'whether temporal or spatial'],
    ['DA', 3, '430b', 'smith', '20~2', 'Points and similar'],
    ['DA', 3, '430b', 'wallace', '20', 'whether it be so in time or space'],
    ['Phys', 3, '205a', 'hardie', '25~2', 'none of the physicists'],
    ['Phys', 3, '205b', 'hardie', '1', 'an empty space'],
    ['Phys', 3, '205b', 'hardie', '1~2', 'Anaxagoras'],
    ['Phys', 5, '226b', 'hardie', '27', 'it is the contrary'],
    ['Phys', 5, '227a', 'hardie', '10', 'pair of contraries'],
    ['Phys', 5, '227a', 'hardie', '10~2', "The 'continuous'"],
  ] as const)('%s %i, %s in %s: beside %s stands "%s"', (work, n, column, id, name, want) => {
    expect(englishBeside(at(work, n, column, id), name)).toContain(want);
  });

  // Two columns no translation's list of moved lines names. Ross prints 70a10 before 3, and 68a9-10 after 16; both
  // translators have Bekker's order at 70a, and at 68a Jenkinson has it and Owen Ross's. The answers are read from
  // the Greek and the English, not from what the page shows.
  it.each([
    // δύο γὰρ συλλογισμοὶ σύγκεινται; πάλιν εἰ παντὶ; εἰ δὲ τὸ Α, καὶ τὸ Γ; τοῦτο δ' ἀδύνατον
    ['68a', 'jenkinson', 'two syllogisms have been put', ['11']],
    ['68a', 'jenkinson', 'Again if A or B belongs', ['11', '12']],
    ['68a', 'jenkinson', 'But if A then C', ['15']],
    ['68a', 'jenkinson', 'But this is impossible', ['16']],
    // τὸ ἄφθαρτον ἀγένητον, ἀνάγκη τὸ γενόμενον φθαρτὸν καὶ τὸ φθαρτὸν γεγονέναι
    ['68a', 'jenkinson', 'it is necessary that what is created', ['9']],
    ['68a', 'jenkinson', 'what is corruptible', ['10']],
    ['68a', 'owen', 'for two syllogisms are', ['11']],
    ['68a', 'owen', 'But if A is, C also', ['15']],
    ['68a', 'owen', 'the corruptible begotten', ['10']],
    // εἰκὸς δὲ καὶ σημεῖον οὐ ταὐτόν; τὸ μισεῖν τοὺς φθονοῦντας; τοῦτο σημεῖόν ἐστι τοῦ γεγονέναι ἢ εἶναι
    ['70a', 'jenkinson', 'A probability and a sign', ['10']],
    ['70a', 'jenkinson', 'the envious hate', ['5', '6']],
    ['70a', 'jenkinson', "is a sign of the other's being", ['9']],
    ['70a', 'jenkinson', 'enthymeme is a syllogism', ['10']],
    ['70a', 'jenkinson', 'sign may be taken in three', ['11']],
    ['70a', 'jenkinson', 'she has milk is in the first', ['14']],
    ['70a', 'owen', 'Likelihood and sign', ['10']],
    ['70a', 'owen', 'the envious hate', ['5', '6']],
    ['70a', 'owen', 'is a sign of a thing happening', ['9']],
    ['70a', 'owen', 'Enthymeme is a syllogism', ['10']],
    ['70a', 'owen', 'sign is assumed triply', ['11']],
    ['70a', 'owen', 'has milk is from the first', ['14']],
  ] as const)('%s, printed out of number order, in %s: beside "%s" stands %s', (column, id, phrase, want) => {
    const beside = greekBeside(at('APr', 2, column, id), phrase);
    expect(want.map(l => `${column}${l}`)).toContain(beside[0]);
    expect(beside).toHaveLength(1);
  });
  it.each([
    ['68a', 'jenkinson', '11', 'two syllogisms have been put together'],
    ['68a', 'jenkinson', '15', 'But if A then C'],
    ['68a', 'jenkinson', '9', 'it is necessary that what is created'],
    ['68a', 'owen', '11', 'for two syllogisms are conjoined'],
    ['68a', 'owen', '15', 'But if A is, C also will be'],
    ['68a', 'owen', '10', 'the corruptible begotten'],
    // The words printed as line 10 stand before chapter 27, and the sentence they are in the English of it.
    ['70a', 'jenkinson', '10', 'Now an enthymeme is a syllogism'],
    ['70a', 'jenkinson', '3', 'a sign are not identical'],
    ['70a', 'jenkinson', '9', "is a sign of the other's being"],
    ['70a', 'jenkinson', '11', 'a sign may be taken in three ways'],
    ['70a', 'owen', '10', 'Now an Enthymeme is a syllogism'],
    ['70a', 'owen', '3', 'sign, however, are not the same'],
    ['70a', 'owen', '9', 'this is a sign of a thing happening'],
    ['70a', 'owen', '11', 'a sign is assumed triply'],
  ] as const)('%s, printed out of number order, in %s: beside %s stands "%s"', (column, id, name, want) => {
    expect(englishBeside(at('APr', 2, column, id), name)).toContain(want);
  });
  it('turns only the columns a translation contradicts', () => {
    const turned = ['jenkinson', 'owen'].map(id => {
      const { book, places } = at('APr', 2, '68a', id);
      return book.segments.filter(s => places!.turned.has(places!.first.get(s.id)!)).map(s => s.column);
    });
    expect(turned).toEqual([['68a', '70a'], ['70a']]);
  });
  it('shows no English word a line other than the one level with it', () => {
    let examined = 0;
    const wrong: string[] = [];
    for (const [work, n, column] of [['APr', 2, '68a'], ['DA', 3, '430b'], ['Phys', 3, '205b']] as const) for (const t of getWork(work)!.translations.filter(x => !x.private)) {
      const { places, seg } = at(work, n, column, t.id);
      englishWords(translationTexts(seg, t).join(' ')).forEach((w, i) => {
        const level = levelLine(places!, seg, i);
        if (!level) return;
        examined++;
        const shown = pairGreekBoth(seg, { greek: seg.greek } as unknown as PairUnit, level, { n: level.n }, '1').greek[0];
        if (named(shown) !== named(level)) wrong.push(`${column} ${t.id} ${w.word}: ${named(shown)}, not ${named(level)}`);
      });
    }
    expect(wrong).toEqual([]);
    expect(examined).toBeGreaterThan(2000);
  });
});
