// The English beside a Greek search hit, and the Greek beside an English one, placed by the hit's word. The place is
// read between the Bekker numbers on either side of it, counting words, where paired-hit's pairEnglishWindow counts
// lines and takes a word for its line's start.
//
// A work whose English numbers are guesses (PAIRED_WORKS) goes by the level-column pairs as well: a Greek word and
// the English word that renders it, several to a line (lib/data fetchLevel). They would serve every work a little
// better, but cost a slow phone one to two seconds before its first results
// (docs/search-counting/english-beside). They are approximate, so numbers that are no guess check them.
//
// All this only says where a passage is cut. Nothing here marks a word. Every answer can be null, and the caller
// then goes by the line.
import type { BookData, ChapterStart, LevelAnchor, LevelData, Segment } from './data';
import { plainEnglish } from './english-hit';
import { overlayPieces } from './english-place';
import type { LineName } from './greek-lines';
import { MATCHED, resolveWords } from './level-columns';
import { lineIndex, printedOrder } from './moved-lines';
import { cutWords, englishCount, MOST_ENGLISH, wordSpans } from './paired-hit';
import { englishWords, type EnglishWord } from './search';
import type { TranslationRef } from './works';

type Ref = Pick<TranslationRef, 'id' | 'slot'>;
type Tick = { n: number; offset: number; real: boolean; column?: string };

/** The works whose English Bekker numbers are mostly guesses, placed by the level-column pairs instead. */
export const PAIRED_WORKS: ReadonlySet<string> = new Set(['Isa']);

/** The widest gap between two pairs, in Greek words, that a hit is placed in: about six lines. */
export const MAX_GAP = 60;

/** How far past the Bekker numbers either side of the hit's line its place may fall, in English characters (about
 * ten words). Further, and the pairs have lost their way there: the numbers were checked, the pairs were not. */
export const SLACK = 60;
/** The same the other way: how far past those numbers' lines the Greek may fall, in Greek words. */
export const GREEK_SLACK = 7;

/** The fewest words of English shown either side of a place that may be the hit's; fewer beside a single line of
 * Greek. At 18 the right English was there in 99.3 hits of 100, at 22 in 99.5. */
export const ABOUT = 22;

interface Chapter {
  chapter: string;
  /** Its Greek, as places in the book's words: [from, to). */
  from: number; to: number;
  text: string;
  /** Where its words stand, once a passage has been cut from it. */
  words?: [number, number][];
  /** Greek word place, English character offset; both ascending. */
  pairs: [number, number][];
  /** The same for its Bekker numbers: the first word of the line, and where the number stands. */
  ticks: [number, number][];
}
/** A text of the translation in a segment, and the chapters' parts of it: the character `from` of the text stands at
 * `base` in its chapter's. */
interface Piece { text: string; words?: EnglishWord[]; cuts: { chapter: string; from: number; base: number }[] }
export interface LevelPlaces {
  /** Segment id → the place of its first Greek word. */
  first: Map<string, number>;
  /** Segment id → its texts, in the order the index counts their words (translationTexts). */
  pieces: Map<string, Piece[]>;
  chapters: Chapter[];
  t: Ref;
  /** In a column this translation has in another order than the Greek prints it (numberOrder): the place a Greek word
   * takes there, and back. The chapters' places are the translation's; everywhere else the two are the same. */
  turned: Map<number, number>;
  printed: Map<number, number>;
}

/** The pairs a book's level file holds for one translation. */
export function levelPairs(data: LevelData | null | undefined, t: Ref): LevelAnchor[] | undefined {
  const pairs: unknown = data?.t?.[t.slot === 'overlay' ? `overlay:${t.id}` : t.slot]?.a;
  if (!Array.isArray(pairs)) return undefined;
  return pairs.every(isPair) ? pairs : pairs.filter(isPair);
}
// A file is read as it comes: an entry of another shape is no pair, and the numbers place what it would have.
const isPlace = (x: unknown) => Number.isInteger(x) && (x as number) >= 0;
const isName = (x: unknown) => typeof x === 'string' || typeof x === 'number';
const isPair = (a: unknown): a is LevelAnchor => Array.isArray(a) && typeof a[0] === 'string' && isName(a[1])
  && isPlace(a[2]) && isName(a[3]) && isPlace(a[4]) && typeof a[5] === 'string';

// A column's chapter starts in the order of its English; one without a place there, after the last that opens on a line
// before it.
function startsInEnglish(seg: Segment): ChapterStart[] {
  const starts = seg.chapterStarts ?? [];
  const out = starts.filter(c => c.engOffset != null).sort((a, b) => a.engOffset - b.engOffset);
  const greek = (c: ChapterStart) => lineIndex(seg.greek, c.beforeLine) * 1000 + (c.wordIndex ?? 0);
  for (const c of starts.filter(x => x.engOffset == null).sort((a, b) => greek(a) - greek(b))) {
    let i = out.length;
    while (i && greek(out[i - 1]) > greek(c)) i--;
    out.splice(i, 0, c);
  }
  return out;
}

// `opens`: a sentence of the English begins at the number.
type Text = { text: string; ticks: { line: string; at: number; opens: boolean }[] };
const sentenceEnds = (before: string, stop: RegExp) => stop.test(before.trimEnd());
const ENGLISH_STOP = /[.?!][’”'")\]]*$/, GREEK_STOP = /[.;\u037e][>\])]*$/;

// The length of a stretch as the reader sees it. Most hold no footnote or section mark, and are as long as they are.
const shownLength = (text: string, from: number, to: number) =>
  text.slice(from, to).includes('[') ? plainEnglish(text.slice(from, to)).length : to - from;
// A translation's text by chapter, its pieces joined across the columns, as the pairs' word numbers count it. A
// chapter whose start the English does not place is left out, and the one before it, whose end that would be.
function chapterTexts(book: Pick<BookData, 'segments'>, t: Ref, pieces: Map<string, Piece[]>): Map<string, Text> {
  const out = new Map<string, Text>();
  const unsure = new Set<string>();
  let chapter = 'null';
  for (const seg of book.segments) {
    const own: Piece[] = [];
    pieces.set(seg.id, own);
    const add = (whole: string, ticks: Tick[] = [], from = 0, to = whole.length) => {
      const raw = plainEnglish(whole.slice(from, to));
      const text = raw.trim();
      if (!text) return;
      const into = out.get(chapter) ?? out.set(chapter, { text: '', ticks: [] }).get(chapter)!;
      if (into.text) into.text += ' ';
      const base = into.text.length - (raw.length - raw.trimStart().length);
      own.at(-1)!.cuts.push({ chapter, from, base });
      // A column whose numbers are mostly guesses (the Isagoge's) has none to go by: its first is no surer.
      if (ticks.filter(tick => !tick.real).length * 2 > ticks.length) ticks = [];
      for (const tick of ticks) {
        // Only a number the translator's text really has, and this column's own.
        if (tick.real && !tick.column && tick.offset >= from && tick.offset < to) {
          into.ticks.push({ line: `${seg.column} ${tick.n}`, at: base + shownLength(whole, from, tick.offset),
            opens: sentenceEnds(whole.slice(from, tick.offset), ENGLISH_STOP) });
        }
      }
      into.text += text;
    };
    if (t.slot !== 'english') {
      for (const piece of overlayPieces(seg, t)) { chapter = String(piece.chapter); own.push({ text: piece.text, cuts: [] }); add(piece.text, piece.bekker); }
      continue;
    }
    const { text, bekker } = seg.english ?? { text: '' };
    own.push({ text, cuts: [] });
    let at = 0;
    for (const cut of startsInEnglish(seg)) {
      // In a column with no English the chapter opens all the same, and the next column's English is its own.
      if (seg.english && cut.engOffset == null) { unsure.add(chapter); unsure.add(String(cut.chapter)); }
      else if (seg.english) { add(text, bekker, at, cut.engOffset); at = cut.engOffset; }
      chapter = String(cut.chapter);
    }
    add(text, bekker, at);
  }
  for (const c of unsure) out.delete(c);
  return out;
}

/** Where an editor prints lines out of the order of their numbers, the column's words in that order, for a translator
 * who kept it: Ross sets Prior Analytics 70a10 before 3, and 68a9-10 after 16. The lines moved are the fewest that
 * leave the rest rising; of a line, the words moved are those in the editor's angle brackets, which can open in the
 * line before (68a16) and close inside the last (70a10). Null where the numbers rise as they stand. */
export function numberOrder(greek: Segment['greek']): number[] | null {
  if (greek.every((l, i) => !i || greek[i - 1].n <= l.n)) return null;
  // The longest run of rising numbers stays: for each line, the length of the best that ends there, and its last but one.
  const best: number[] = [], back: number[] = [];
  greek.forEach((l, i) => {
    best[i] = 1; back[i] = -1;
    for (let j = 0; j < i; j++) if (greek[j].n <= l.n && best[j] >= best[i]) { best[i] = best[j] + 1; back[i] = j; }
  });
  const kept = new Set<number>();
  for (let i = best.indexOf(Math.max(...best)); i >= 0; i = back[i]) kept.add(i);
  const at: number[] = [0];
  for (const l of greek) at.push(at.at(-1)! + l.tokens.length);
  const wordsTo = (i: number, offset: number) => at[i] + greek[i].tokens.filter(t => t.o < offset).length;
  const runs: { from: number; to: number; before: number }[] = [];
  for (let i = 0; i < greek.length; i++) {
    if (kept.has(i)) continue;
    let end = i;
    while (end + 1 < greek.length && !kept.has(end + 1)) end++;
    const ahead = i ? greek[i - 1].text : '';
    const opens = ahead.lastIndexOf('<'), closes = greek[end].text.lastIndexOf('>');
    const next = greek.findIndex((l, k) => kept.has(k) && l.n > greek[i].n);
    runs.push({ from: opens > ahead.lastIndexOf('>') ? wordsTo(i - 1, opens) : at[i],
      to: closes < 0 ? at[end + 1] : wordsTo(end, closes), before: at[next < 0 ? greek.length : next] });
    i = end;
  }
  const out: number[] = [];
  for (let w = 0; w <= at.at(-1)!; w++) {
    for (const run of runs) if (run.before === w) for (let k = run.from; k < run.to; k++) out.push(k);
    if (w < at.at(-1)! && !runs.some(run => w >= run.from && w < run.to)) out.push(w);
  }
  return out;
}

/** One translation's pairs and Bekker numbers, tied to this book's text. Null where there are neither. */
export function levelPlaces(book: Pick<BookData, 'segments' | 'turnFlow'>, t: Ref, anchors: readonly LevelAnchor[] | undefined): LevelPlaces | null {
  if (book.turnFlow) return null;
  const first = new Map<string, number>();
  const lines = new Map<string, number>();          // `${column} ${line}` → the place of its first word
  // The same for the second standing of a number, where that opens a sentence and the first does not. The English
  // number means one or the other as its translator divides the text: at De Anima 430b20 Smith's opens on "Points
  // and similar instances" (the second), Wallace's goes on "whether it be so in time or space" (the first).
  // `ended`: where the first stopped, when only lettered lines of the same number stand between the two (430b20a and
  // b, words the editor supplies). The English before the number stops there, and none of it is spread over them.
  const seconds = new Map<string, { at: number; ended?: number }>();
  let opens = true;
  const opening = new Set<string>();
  const starts: { chapter: string; at: number }[] = [];
  let n = 0;
  for (const seg of book.segments) {
    first.set(seg.id, n);
    const at = seg.greek.map(line => {
      const own = n;
      const key = `${seg.column} ${line.n}${line.sub ?? ''}`;
      if (!lines.has(key)) { lines.set(key, own); if (opens) opening.add(key); }
      else if (opens && !opening.has(key) && !seconds.has(key)) {
        const i = seg.greek.findIndex(l => l.n === line.n && l.sub === line.sub);
        const supplied = seg.greek.slice(i + 1, seg.greek.indexOf(line)).every(l => l.n === line.n);
        seconds.set(key, { at: own, ...(supplied ? { ended: lines.get(key)! + seg.greek[i].tokens.length } : {}) });
      }
      opens = sentenceEnds(line.text, GREEK_STOP);
      n += line.tokens.length;
      return own;
    });
    for (const c of seg.chapterStarts ?? []) {
      starts.push({ chapter: String(c.chapter), at: (at[lineIndex(seg.greek, c.beforeLine)] ?? n) + (c.wordIndex ?? 0) });
    }
  }
  const pieces = new Map<string, Piece[]>();
  const texts = chapterTexts(book, t, pieces);
  // A column the Greek prints out of number order, where this translation's own numbers rise and so contradict it, is
  // taken in number order. One whose numbers follow the Greek (Owen's at 68a: 5, 15, 10, 20) is left as it stands.
  const turned = new Map<number, number>(), printed = new Map<number, number>();
  for (const seg of book.segments) {
    const order = printedOrder(seg) ? null : numberOrder(seg.greek);
    if (!order) continue;
    const own = [...texts.values()].flatMap(c => c.ticks).map(tick => tick.line).filter(l => l.startsWith(`${seg.column} `) && lines.has(l));
    const rise = (values: number[]) => values.every((v, i) => !i || values[i - 1] < v);
    if (!rise(own.map(l => parseInt(l.slice(seg.column.length + 1), 10))) || rise(own.map(l => lines.get(l)!))) continue;
    const base = first.get(seg.id)!;
    order.forEach((from, to) => { turned.set(base + from, base + to); printed.set(base + to, base + from); });
  }
  const placeOf = (greek: number) => turned.get(greek) ?? greek;
  for (const start of starts) start.at = placeOf(start.at);
  const byChapter = new Map<string, LevelAnchor[]>();
  for (const a of anchors ?? []) (byChapter.get(String(a[3])) ?? byChapter.set(String(a[3]), []).get(String(a[3]))!).push(a);
  starts.sort((a, b) => a.at - b.at);
  const chapters = starts.flatMap(({ chapter, at }, i): Chapter[] => {
    const english = texts.get(chapter);
    if (!english) return [];
    const to = starts[i + 1]?.at ?? n;
    // Pairs whose words do not stand where they say were made for another text: the numbers alone, then.
    let own = byChapter.get(chapter) ?? [];
    const found = own.length ? resolveWords([{ textContent: english.text }], own.map(a => ({ word: a[4], text: a[5] }))) : [];
    if (found.filter(w => w && w.distance <= 3).length < MATCHED * own.length) own = [];
    // In order in both languages, as the pairs are written; one that isn't is passed over.
    const ascending = (points: [number, number][]) => {
      const out: [number, number][] = [];
      for (const [g, e] of points) {
        const last = out.at(-1);
        if (g >= at && g < to && (!last || (g > last[0] && e >= last[1]))) out.push([g, e]);
      }
      return out;
    };
    const pairs = ascending(own.flatMap((a, k) => {
      const line = lines.get(`${a[0]} ${a[1]}`);
      const word = found[k];
      return line === undefined || !word || word.distance > 3 ? [] : [[placeOf(line + a[2]), word.start] as [number, number]];
    }));
    const ticks = ascending(english.ticks.flatMap(({ line, at, opens }) => {
      const second = opens ? seconds.get(line) : undefined;
      const places = second ? [second.ended, second.at] : [lines.get(line)];
      return places.filter(place => place !== undefined).map((place): [number, number] => [placeOf(place), at]);
    }));
    return pairs.length || ticks.length ? [{ chapter, from: at, to, text: english.text, pairs, ticks }] : [];
  });
  return chapters.length ? { first, pieces, chapters, t, turned, printed } : null;
}

// The characters of the chapter's English that may stand level with a Greek place, the likeliest first: read
// between the pairs on either side of it, and between the Bekker numbers. The numbers alone in a gap between
// pairs, or where they rule the pairs' place out.
function levelWith(chapter: Chapter, at: number): number[] {
  // The chapter's own ends are level with each other.
  const around = (points: [number, number][]) => {
    const all: [number, number][] = [[chapter.from - 1, 0], ...points, [chapter.to, chapter.text.length]];
    const k = all.findIndex(([g]) => g > at);
    return [all[k - 1], all[k]];
  };
  const between = ([before, after]: [number, number][]) =>
    before[1] + (after[1] - before[1]) * (at - before[0]) / (after[0] - before[0]);
  const numbers = around(chapter.ticks);
  const byNumbers = chapter.ticks.length ? [between(numbers)] : [];
  const pairs = around(chapter.pairs);
  if (!chapter.pairs.length || pairs[1][0] - pairs[0][0] > MAX_GAP) return byNumbers;
  const place = between(pairs);
  return place < numbers[0][1] - SLACK || place > numbers[1][1] + SLACK ? byNumbers : [place, ...byNumbers];
}

/** The English to print beside a Greek hit whose words run from `first` to `last` (word places in the segment, as
 * the index counts them): a passage about them, sized to the `greekWords` shown, that runs on into the next column
 * where the chapter does, and stretched, to 80 words at most, where the pairs and the numbers put a word in
 * different places. Null where neither can say: a chapter without them, or a column whose English is printed out
 * of the order of its lines. */
export function levelEnglish(places: LevelPlaces, seg: Segment, first: number, last: number, greekWords: number): string | null {
  const base = places.first.get(seg.id);
  if (base === undefined || (places.t.slot === 'english' && printedOrder(seg))) return null;
  const [from, to] = [first, last].map(word => places.turned.get(base + word) ?? base + word);
  const chapter = places.chapters.find(c => from >= c.from && from < c.to);
  if (!chapter) return null;
  const ends = [levelWith(chapter, from), levelWith(chapter, Math.max(chapter.from, Math.min(to, chapter.to - 1)))];
  if (ends.some(e => !e.length)) return null;
  return cutWords(chapter.text, (words, wordAt) => {
    const [a, b] = ends.map(e => wordAt(e[0])).sort((x, y) => x - y);
    const count = Math.min(words, englishCount(greekWords));
    const middle = Math.max(0, Math.min(Math.floor((a + b) / 2) - Math.floor(count / 2), words - count));
    const others = ends.flat().map(wordAt);
    const about = Math.min(ABOUT, Math.round(count * .6));
    const from = Math.max(0, Math.min(middle, Math.min(...others) - about));
    const to = Math.min(words, Math.max(middle + count, Math.max(...others) + about + 1));
    if (to - from <= MOST_ENGLISH) return [from, to];
    // Too far apart to show both: as much toward the other as there is room for.
    const start = Math.max(from, Math.min(Math.floor((a + b) / 2) - MOST_ENGLISH / 2, to - MOST_ENGLISH));
    return [start, start + MOST_ENGLISH];
  }, chapter.words ??= wordSpans(chapter.text));
}

/** The line of a segment's Greek level with an English word: `wordPos` counts the words of the translation's texts
 * there, as the index does, with its standing where its number stands twice. Where the Greek stands in the column before or after, the line of this one nearest it.
 * Null where neither the pairs nor the numbers can say, as levelEnglish. */
export function levelLine(places: LevelPlaces, seg: Segment, wordPos: number): LineName | null {
  const base = places.first.get(seg.id);
  if (base === undefined || !seg.greek.length || (places.t.slot === 'english' && printedOrder(seg))) return null;
  let left = wordPos;
  for (const piece of places.pieces.get(seg.id) ?? []) {
    const words = piece.words ??= englishWords(piece.text);
    if (left >= words.length) { left -= words.length; continue; }
    const { start } = words[left];
    const cut = piece.cuts.filter(c => c.from <= start).at(-1);
    const chapter = cut && places.chapters.find(c => c.chapter === cut.chapter);
    if (!chapter) return null;
    const level = greekLevelWith(chapter, cut.base + shownLength(piece.text, cut.from, start));
    if (level === null) return null;
    const at = places.printed.get(level) ?? level;
    let n = base;
    return seg.greek.find(line => (n += line.tokens.length) > at) ?? seg.greek.at(-1)!;
  }
  return null;
}

// levelWith the other way: the Greek place level with a character of the chapter's English. Between the Bekker
// numbers in a gap between pairs, or where they rule the pairs' place out.
function greekLevelWith(chapter: Chapter, at: number): number | null {
  const around = (points: [number, number][]) => {
    const all: [number, number][] = [[chapter.from, 0], ...points, [chapter.to, chapter.text.length + 1]];
    const k = all.findIndex(([, e]) => e > at);
    return [all[k - 1], all[k]];
  };
  const between = ([before, after]: [number, number][]) =>
    before[0] + (after[0] - before[0]) * (at - before[1]) / (after[1] - before[1]);
  const inside = (place: number) => Math.min(Math.floor(place), chapter.to - 1);
  const numbers = around(chapter.ticks);
  if (!numbers[0] || !numbers[1]) return null;
  const byNumbers = chapter.ticks.length ? inside(between(numbers)) : null;
  const pairs = around(chapter.pairs);
  if (!chapter.pairs.length || pairs[1][0] - pairs[0][0] > MAX_GAP) return byNumbers;
  const place = between(pairs);
  return place < numbers[0][0] - GREEK_SLACK || place > numbers[1][0] + GREEK_SLACK ? byNumbers : inside(place);
}
