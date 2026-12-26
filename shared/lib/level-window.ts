// The English beside a Greek search hit, and the Greek beside an English one, placed by the level-column pairs: a
// Greek word and the English word that renders it, several to a line, for each translation (lib/data fetchLevel).
// The hit's place is read off the pairs
// on either side of it, where the Bekker numbers alone (paired-hit pairEnglishWindow) stand five lines apart.
//
// The pairs are approximate, so they only say where the passage is cut. Nothing here marks a word.
// Every answer can be null, and the caller then goes by the numbers.
import type { BookData, LevelAnchor, LevelData, Segment } from './data';
import { plainEnglish } from './english-hit';
import { overlayPieces } from './english-place';
import { MATCHED, resolveWords } from './level-columns';
import { lineIndex, printedOrder } from './moved-lines';
import { cutEnglish } from './paired-hit';
import { englishWords } from './search';
import type { TranslationRef } from './works';

type Ref = Pick<TranslationRef, 'id' | 'slot'>;
type Tick = { n: number; offset: number; real: boolean; column?: string };

/** The widest gap between two pairs, in Greek words, that a hit is placed in: about six lines. */
export const MAX_GAP = 60;

/** How far past the Bekker numbers either side of the hit's line its place may fall, in English characters (about
 * ten words). Further, and the pairs have lost their way there: the numbers were checked, the pairs were not. */
export const SLACK = 60;
/** The same the other way: how far past those numbers' lines the Greek may fall, in Greek words. */
export const GREEK_SLACK = 7;

/** Words of English shown about the hits of a shared passage, both sides together. */
const ABOUT = 20;

interface Chapter {
  chapter: string;
  /** Its Greek, as places in the book's words: [from, to). */
  from: number; to: number;
  text: string;
  /** Greek word place, English character offset; both ascending. */
  pairs: [number, number][];
  /** The same for its Bekker numbers: the first word of the line, and where the number stands. */
  ticks: [number, number][];
}
/** A text of the translation in a segment, and the chapters' parts of it: the character `from` of the text stands at
 * `base` in its chapter's. */
interface Piece { text: string; cuts: { chapter: string; from: number; base: number }[] }
export interface LevelPlaces {
  /** Segment id → the place of its first Greek word. */
  first: Map<string, number>;
  /** Segment id → its texts, in the order the index counts their words (translationTexts). */
  pieces: Map<string, Piece[]>;
  chapters: Chapter[];
  t: Ref;
}

/** The pairs a book's level file holds for one translation. */
export const levelPairs = (data: LevelData | null | undefined, t: Ref): LevelAnchor[] | undefined =>
  data?.t[t.slot === 'overlay' ? `overlay:${t.id}` : t.slot]?.a;

type Text = { text: string; ticks: { line: string; at: number }[] };

// A translation's text by chapter, its pieces joined across the columns, as the pairs' word numbers count it.
function chapterTexts(book: Pick<BookData, 'segments'>, t: Ref, pieces: Map<string, Piece[]>): Map<string, Text> {
  const out = new Map<string, Text>();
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
      for (const tick of ticks) {
        // Only a number the translator's text really has, and this column's own.
        if (tick.real && !tick.column && tick.offset >= from && tick.offset < to) {
          into.ticks.push({ line: `${seg.column} ${tick.n}`, at: base + plainEnglish(whole.slice(from, tick.offset)).length });
        }
      }
      into.text += text;
    };
    if (t.slot !== 'english') {
      for (const piece of overlayPieces(seg, t)) { chapter = String(piece.chapter); own.push({ text: piece.text, cuts: [] }); add(piece.text, piece.bekker); }
      continue;
    }
    if (!seg.english) continue;
    const { text, bekker } = seg.english;
    own.push({ text, cuts: [] });
    let at = 0;
    const cuts = (seg.chapterStarts ?? []).filter(c => c.engOffset != null).sort((a, b) => a.engOffset - b.engOffset);
    for (const cut of cuts) {
      add(text, bekker, at, cut.engOffset);
      at = cut.engOffset;
      chapter = String(cut.chapter);
    }
    add(text, bekker, at);
  }
  return out;
}

/** One translation's pairs, tied to this book's text. Null where there are none, or too few of their words stand
 * where the pairs say: they were made for another text. */
export function levelPlaces(book: Pick<BookData, 'segments' | 'turnFlow'>, t: Ref, anchors: readonly LevelAnchor[] | undefined): LevelPlaces | null {
  if (!anchors?.length || book.turnFlow) return null;
  const first = new Map<string, number>();
  const lines = new Map<string, number>();          // `${column} ${line}` → the place of its first word
  const starts: { chapter: string; at: number }[] = [];
  let n = 0;
  for (const seg of book.segments) {
    first.set(seg.id, n);
    const at = seg.greek.map(line => {
      const own = n;
      const key = `${seg.column} ${line.n}${line.sub ?? ''}`;
      if (!lines.has(key)) lines.set(key, own);
      n += line.tokens.length;
      return own;
    });
    for (const c of seg.chapterStarts ?? []) {
      starts.push({ chapter: String(c.chapter), at: (at[lineIndex(seg.greek, c.beforeLine)] ?? n) + (c.wordIndex ?? 0) });
    }
  }
  const byChapter = new Map<string, LevelAnchor[]>();
  for (const a of anchors) (byChapter.get(String(a[3])) ?? byChapter.set(String(a[3]), []).get(String(a[3]))!).push(a);
  const pieces = new Map<string, Piece[]>();
  const texts = chapterTexts(book, t, pieces);
  starts.sort((a, b) => a.at - b.at);
  const chapters = starts.flatMap(({ chapter, at }, i): Chapter[] => {
    const own = byChapter.get(chapter);
    const english = texts.get(chapter);
    if (!own || !english) return [];
    const to = starts[i + 1]?.at ?? n;
    const found = resolveWords([{ textContent: english.text }], own.map(a => ({ word: a[4], text: a[5] })));
    if (found.filter(w => w && w.distance <= 3).length < MATCHED * own.length) return [];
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
      return line === undefined || !word || word.distance > 3 ? [] : [[line + a[2], word.start] as [number, number]];
    }));
    const ticks = ascending(english.ticks.flatMap(({ line, at }) => lines.has(line) ? [[lines.get(line)!, at] as [number, number]] : []));
    return pairs.length ? [{ chapter, from: at, to, text: english.text, pairs, ticks }] : [];
  });
  return chapters.length ? { first, pieces, chapters, t } : null;
}

// The character of the chapter's English that stands level with a Greek place, read between the pairs on either
// side of it. Null in a gap between pairs, or where the Bekker numbers rule the place out.
function levelWith(chapter: Chapter, at: number): number | null {
  // The chapter's own ends are level with each other.
  const around = (points: [number, number][]) => {
    const all: [number, number][] = [[chapter.from - 1, 0], ...points, [chapter.to, chapter.text.length]];
    const k = all.findIndex(([g]) => g > at);
    return [all[k - 1], all[k]];
  };
  const [before, after] = around(chapter.pairs);
  if (after[0] - before[0] > MAX_GAP) return null;
  const place = before[1] + (after[1] - before[1]) * (at - before[0]) / (after[0] - before[0]);
  const [above, below] = around(chapter.ticks);
  return place < above[1] - SLACK || place > below[1] + SLACK ? null : place;
}

/** The English to print beside a Greek hit whose words run from `first` to `last` (word places in the segment, as
 * the index counts them): a passage about them, sized to the `greekWords` shown, that runs on into the next column
 * where the chapter does. Null where the pairs cannot say: a chapter without them, a gap in them, a place the
 * Bekker numbers rule out, or a column whose English is printed out of the order of its lines. */
export function levelEnglish(places: LevelPlaces, seg: Segment, first: number, last: number, greekWords: number): string | null {
  const base = places.first.get(seg.id);
  if (base === undefined || (places.t.slot === 'english' && printedOrder(seg))) return null;
  const chapter = places.chapters.find(c => base + first >= c.from && base + first < c.to);
  if (!chapter) return null;
  const from = levelWith(chapter, base + first);
  const to = last === first ? from : levelWith(chapter, Math.min(base + last, chapter.to - 1));
  if (from === null || to === null) return null;
  // Hits that share a passage: their English from the first to the last, and some words about it.
  const span = to > from ? chapter.text.slice(from, to).split(/\s+/).length + ABOUT : 0;
  return cutEnglish(chapter.text, (from + to) / 2, greekWords, span);
}

/** The line of a segment's Greek level with an English word: `wordPos` counts the words of the translation's texts
 * there, as the index does. Where the Greek stands in the column before or after, the line of this one nearest it.
 * Null where the pairs cannot say, as levelEnglish. */
export function levelLine(places: LevelPlaces, seg: Segment, wordPos: number): { n: number; sub?: string } | null {
  const base = places.first.get(seg.id);
  if (base === undefined || !seg.greek.length || (places.t.slot === 'english' && printedOrder(seg))) return null;
  let left = wordPos;
  for (const piece of places.pieces.get(seg.id) ?? []) {
    const words = englishWords(piece.text);
    if (left >= words.length) { left -= words.length; continue; }
    const { start } = words[left];
    const cut = piece.cuts.filter(c => c.from <= start).at(-1);
    const chapter = cut && places.chapters.find(c => c.chapter === cut.chapter);
    if (!chapter) return null;
    const at = greekLevelWith(chapter, cut.base + plainEnglish(piece.text.slice(cut.from, start)).length);
    if (at === null) return null;
    let n = base;
    return seg.greek.find(line => (n += line.tokens.length) > at) ?? seg.greek.at(-1)!;
  }
  return null;
}

// levelWith the other way: the Greek place level with a character of the chapter's English.
function greekLevelWith(chapter: Chapter, at: number): number | null {
  const around = (points: [number, number][]) => {
    const all: [number, number][] = [[chapter.from, 0], ...points, [chapter.to, chapter.text.length + 1]];
    const k = all.findIndex(([, e]) => e > at);
    return [all[k - 1], all[k]];
  };
  const [before, after] = around(chapter.pairs);
  if (!before || !after || after[0] - before[0] > MAX_GAP) return null;
  const place = before[0] + (after[0] - before[0]) * (at - before[1]) / (after[1] - before[1]);
  const [above, below] = around(chapter.ticks);
  return place < above[0] - GREEK_SLACK || place > below[0] + GREEK_SLACK ? null : Math.min(Math.floor(place), chapter.to - 1);
}
