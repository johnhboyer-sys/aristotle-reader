// Pairing a search hit with its counterpart in the other language: the Greek
// a matched English word translates, or the English of a matched Greek word.
//
// The unit both sides share is a turn of the book's turnFlow, cut to one
// Stephanus section. A section alone is too coarse (a whole section of English
// under one word) and a turn alone too long (Timaeus' monologue runs pages).
// The Greek of a turn runs from its pin `g` to the next turn's; its English is
// cut where `es` says each section begins. A book with no turn flow falls back
// to Bekker tick spans, or a section when it has no ticks.
//
// Pure: no Svelte, no fetching. Ported between the sister readers as one file.
import type { BookData, Segment } from './data';
import { englishPlace, overlayPieces, plainEnglish, translationTexts } from './english-hit';
import { sameLine, type LineName } from './greek-lines';
import { FOREIGN, awayLine, foreignColumn, placeIn, printedOrder, tickLine } from './moved-lines';
import { englishWords } from './search';
import type { TranslationRef } from './works';

type Ref = Pick<TranslationRef, 'id' | 'slot'>;
type Book = Pick<BookData, 'segments' | 'turnFlow'>;

/** English shown under a Greek hit: at most this many words, from the start
 * of the unit. */
export const PAIR_ENGLISH_WORDS = 60;
/** Greek shown under an English hit: at most this many lines, from the start
 * of the unit. */
export const PAIR_GREEK_LINES = 3;

/** One aligned unit of a book: a turn's part inside one section, or (with no
 * turn flow to go by) a whole section. */
export interface PairUnit {
  section: string;                                                  // column token
  greek: { n: number; sub?: string; again?: number; from: number; to: number; text: string }[];   // line spans
  english: Record<string, string>;                                  // translation id → text
  /** The turn the unit is cut from; -1 for a whole section. */
  turn: number;
  /** Token index, within its section, of the unit's first Greek word. */
  first: number;
}

// A text the index counted words through, and the unit each part belongs to.
// `si` is the section a part falls in, for when that section has no unit.
interface Filed { text: string; cuts: { o: number; si: number; unit: PairUnit | undefined }[] }

export interface PairIndex {
  units: PairUnit[];
  /** @internal */ book: Book;
  /** @internal */ translations: Ref[];
  /** @internal Segment id → the unit of each Greek token, in token order. */
  owners: Map<string, PairUnit[]>;
  /** @internal Column → its units, in order. */
  bySection: Map<string, PairUnit[]>;
  /** @internal Translation id → segment id → the texts filed there, in order. */
  filed: Map<string, Map<string, Filed[]>>;
  /** @internal Segment id → whether the reference translation's turn slices
   * join to the section's text. */
  joins: Map<string, boolean>;
  /** @internal Segment id → its whole-section unit. */
  whole: Map<string, PairUnit>;
  /** @internal `${translation id} ${segment id}` → unitPieces, once asked for. */
  pieces: Map<string, UnitPiece[] | null>;
}

/** A stretch of a translation's text for a segment that lies in one unit, and
 * how many words the index counted in it. */
export interface UnitPiece { text: string; unit: PairUnit; words: number }

/** A whole Greek line as a unit's span. */
export const lineSpan = (l: Segment['greek'][number]): PairUnit['greek'][number] =>
  ({ n: l.n, sub: l.sub, again: l.again, from: 0, to: l.text.length, text: l.text });
const wholeLine = (l: Segment['greek'][number]) => ({ ...lineSpan(l), text: l.text.trim() });

// A turn's English cut where each section begins. `c` is the section a piece
// opens, or undefined when it carries on in the section before it.
function cutBySection(text: string, es?: { o: number; c: string }[] | null) {
  const out: { from: number; to: number; c?: string }[] = [];
  let at = 0;
  let c: string | undefined;
  for (const m of es ?? []) {
    if (m.o < at || m.o > text.length) continue;
    if (m.o > at) out.push({ from: at, to: m.o, c });
    c = m.c;
    at = m.o;
  }
  out.push({ from: at, to: text.length, c });
  return out;
}

/** The aligned units of a book, and what the lookups below need. */
export function pairUnits(book: Book, translations: Ref[]): PairIndex {
  const segs = book.segments;
  const turns = book.turnFlow?.turns ?? [];
  const index: PairIndex = {
    units: [], book, translations,
    owners: new Map(), bySection: new Map(), filed: new Map(), joins: new Map(), whole: new Map(),
    pieces: new Map(),
  };
  // As turnTranslationTexts reads it, so an overlay is filed where the
  // pipeline filed it.
  const col = new Map(segs.map((s, i) => [s.column, i]));

  // Turns with a Greek pin, as (section, line, offset), in order.
  const pins: { turn: number; si: number; li: number; o: number }[] = [];
  turns.forEach((t, turn) => {
    const si = t.g ? col.get(t.g.c) : undefined;
    if (si === undefined) return;
    const lines = segs[si].greek;
    const li = lines.findIndex(l => l.n >= t.g!.n);
    pins.push(li < 0 ? { turn, si, li: lines.length, o: 0 }
      : { turn, si, li, o: lines[li].n === t.g!.n ? t.g!.o : 0 });
  });

  if (!pins.length) {
    for (const seg of segs) {
      const ticks = seg.english?.bekker ?? [];
      const order = printedOrder(seg);
      if (order) {
        const units = movedUnits(seg, order, translations, segs);
        index.units.push(...units);
        index.bySection.set(seg.column, units);
        index.owners.set(seg.id, seg.greek.flatMap(l => l.tokens.map(() => units.find(u => u.greek.some(g => sameLine(g, l)))!)));
        continue;
      }
      const starts = [...new Set([seg.greek[0]?.n ?? 1, ...ticks.map(t => t.n)])].sort((a,b) => a-b);
      const units = starts.map((n, i): PairUnit => {
        const end = starts[i+1] ?? Infinity;
        const greek = seg.greek.filter(l => l.n >= n && l.n < end);
        const unit: PairUnit = { section: seg.column, turn: -1,
          first: seg.greek.filter(l => l.n < n).reduce((sum,l) => sum+l.tokens.length,0),
          greek: greek.map(wholeLine), english:{} };
        for (const t of translations) unit.english[t.id] = bekkerEnglish(seg, t, n, end);
        return unit;
      }).filter(u => u.greek.length);
      index.units.push(...units);
      index.bySection.set(seg.column, units);
      index.owners.set(seg.id, seg.greek.flatMap(l => l.tokens.map(() => units.find(u => u.greek.some(g => sameLine(g, l)))!)));
    }
    return index;
  }

  // Every Greek token goes to the last pin at or before it; a turn's tokens in
  // one section are one unit. Tokens before the first pin join the first turn.
  const cells = new Map<string, PairUnit>();   // `${turn}:${si}`
  let p = 0;
  segs.forEach((seg, si) => {
    const own: PairUnit[] = [];
    seg.greek.forEach((line, li) => {
      let open: { unit: PairUnit; span: PairUnit['greek'][number] } | undefined;
      const spans: PairUnit['greek'] = [];
      line.tokens.forEach((tok, ti) => {
        for (let next = pins[p + 1]; next && (next.si < si
          || (next.si === si && (next.li < li || (next.li === li && next.o <= tok.o))));
          next = pins[p + 1]) p++;
        const key = `${pins[p].turn}:${si}`;
        let unit = cells.get(key);
        if (!unit) {
          unit = { section: seg.column, greek: [], english: {}, turn: pins[p].turn, first: own.length };
          cells.set(key, unit);
          index.units.push(unit);
          (index.bySection.get(seg.column) ?? index.bySection.set(seg.column, []).get(seg.column)!).push(unit);
        }
        if (open?.unit !== unit) {
          if (open) open.span.to = tok.o;
          const span = { n: line.n, sub: line.sub, again: line.again, from: ti ? tok.o : 0, to: line.text.length, text: '' };
          unit.greek.push(span);
          spans.push(span);
          open = { unit, span };
        }
        own.push(unit);
      });
      for (const span of spans) span.text = line.text.slice(span.from, span.to).trim();
    });
    index.owners.set(seg.id, own);
  });

  // An English piece goes to its own turn's unit in its section. Where that
  // turn has no Greek in the section (its English runs a few words past its
  // Greek, or it is an English-only residual), the piece joins the nearest
  // turn's unit there, the earlier one on a tie.
  const attach = (turn: number, si: number, id: string, text: string): PairUnit | undefined => {
    let unit = cells.get(`${turn}:${si}`);
    if (!unit) {
      for (const u of index.bySection.get(segs[si].column) ?? []) {
        if (!unit || Math.abs(u.turn - turn) < Math.abs(unit.turn - turn)) unit = u;
      }
    }
    const piece = text.trim();
    if (unit && piece) unit.english[id] = unit.english[id] ? `${unit.english[id]} ${piece}` : piece;
    return unit;
  };
  const file = (id: string, si: number, f: Filed) => {
    const bySeg = index.filed.get(id) ?? index.filed.set(id, new Map()).get(id)!;
    (bySeg.get(segs[si].id) ?? bySeg.set(segs[si].id, []).get(segs[si].id)!).push(f);
  };

  for (const t of translations) {
    if (t.slot === 'english') {
      // The reference translation: a section's text is its turn slices in
      // order. A slice opens in the section the English before it ended in,
      // which need not be the section of the turn's Greek pin.
      let si = 0;
      const lead = book.turnFlow?.leadE;
      if (lead) file(t.id, 0, { text: lead, cuts: [{ o: 0, si: 0, unit: attach(-1, 0, t.id, lead) }] });
      turns.forEach((turn, i) => {
        for (const part of [turn, ...(turn.sub ?? [])]) {
          if (!part.e) continue;
          for (const cut of cutBySection(part.e, part.es)) {
            si = (cut.c === undefined ? undefined : col.get(cut.c)) ?? si;
            const text = part.e.slice(cut.from, cut.to);
            if (text) file(t.id, si, { text, cuts: [{ o: 0, si, unit: attach(i, si, t.id, text) }] });
          }
        }
      });
    } else if (t.slot === 'overlay') {
      // A turn-aligned translation: the index files a whole turn under the
      // section its Greek starts in (turnTranslationTexts), wherever its words
      // fall. `es` says where they do.
      let current = 0;
      turns.forEach((turn, i) => {
        current = (turn.g ? col.get(turn.g.c) : undefined) ?? current;
        const alt = turn.alt?.[t.id];
        if (!alt?.e) return;
        const f: Filed = { text: alt.e, cuts: [] };
        let si = current;
        for (const cut of cutBySection(alt.e, alt.es)) {
          si = (cut.c === undefined ? undefined : col.get(cut.c)) ?? si;
          f.cuts.push({ o: cut.from, si, unit: attach(i, si, t.id, alt.e.slice(cut.from, cut.to)) });
        }
        file(t.id, current, f);
      });
    }
  }
  return index;
}

// The primary's text for the places [from, to) of its printed order: the old
// B-view rule (bekkerEnglish), counted in places.
function printedEnglish(seg: Segment, order: number[], from: number, to: number): string {
  return seg.english!.text.slice(...printedSpan(seg, order, from, to)).trim();
}
function printedSpan(seg: Segment, order: number[], from: number, to: number): [number, number] {
  const place = placeIn(order);
  const { text, bekker: ticks = [] } = seg.english!;
  const start = [...ticks].reverse().find(t => place(tickLine(t)) <= from)?.offset ?? 0;
  return [start, ticks.find(t => place(tickLine(t)) >= to)?.offset ?? text.length];
}

/** The column whose English prints a line of `seg` in the reference translation, and the line's number there.
 * `again` says which, where the number stands twice. */
export function printedAt(segs: Segment[], seg: Segment, t: Pick<Ref, 'slot'>, line: number, again?: number): { seg: Segment; line: number } {
  const away = t.slot === 'english' ? awayLine(seg, { n: line, again }) : undefined;
  const host = away && segs.find(s => s.column === away.column);
  return host ? { seg: host, line: FOREIGN + away.n } : { seg, line };
}

/** The stretches of the reference translation that are a whole section's English: its own text, then the lines its
 * translator prints in another column. Those come last and apart (SPAN_GAP): the numbers beside the English do not
 * say to the word where they begin, or where in this text they would go. */
export function sectionSpans(segs: Segment[], seg: Segment): { seg: Segment; from: number; to: number }[] {
  const runs = (seg.english?.away ?? []).flatMap(({ from, to }) => {
    const at = printedAt(segs, seg, { slot: 'english' }, from);
    const order = at.seg === seg ? null : printedOrder(at.seg);
    if (!order) return [];
    const place = placeIn(order);
    const { text } = at.seg.english!;
    // By whole words, whatever a number stands in: the marks in it are counted by words.
    const whole = (o: number) => { while (o > 0 && /[\p{L}\p{M}\p{N}'’-]/u.test(text[o - 1]) && /[\p{L}\p{M}\p{N}'’-]/u.test(text[o] ?? '')) o--; return o; };
    const [start, stop] = printedSpan(at.seg, order, place(at.line), place(FOREIGN + to) + 1).map(whole);
    return [{ seg: at.seg, from: start, to: stop }];
  });
  return [{ seg, from: 0, to: seg.english?.text.length ?? 0 }, ...runs].filter(s => s.to > s.from);
}
export const SPAN_GAP = ' … ';

// The tick units of a column whose primary prints lines out of order. A unit
// is a run of lines that stand together in the Greek and in the English both,
// so it ends at a tick and wherever a moved line parts the two. Lines printed in
// another column are units here, with their English from there. The lines are
// told apart by their place in the Greek, not by number: one can stand twice.
function movedUnits(seg: Segment, order: number[], translations: Ref[], segs: Segment[]): PairUnit[] {
  const ticks = new Set(seg.english?.bekker?.map(tickLine));
  const place = placeIn(order);
  const unit = (lines: Segment['greek'], english: string): PairUnit => ({
    section: seg.column, turn: -1,
    first: seg.greek.slice(0, seg.greek.indexOf(lines[0])).reduce((sum, l) => sum + l.tokens.length, 0),
    greek: lines.map(wholeLine),
    english: Object.fromEntries(translations.map(t => [t.id, t.slot === 'english'
      ? english : bekkerEnglish(seg, t, lines[0].n, lines.at(-1)!.n + 1)])),
  });
  const runs: Segment['greek'][] = [];
  const awayRuns = new Map<object, Segment['greek']>();
  seg.greek.forEach((line, i) => {
    const run = awayLine(seg, line)?.run;
    if (run) { (awayRuns.get(run) ?? awayRuns.set(run, []).get(run)!).push(line); return; }
    const before = i && !awayLine(seg, seg.greek[i - 1]) ? seg.greek[i - 1] : undefined;
    const follows = before && (line.n === before.n || (place(line.n) === place(before.n) + 1 && !ticks.has(line.n)));
    if (follows) runs.at(-1)!.push(line);
    else runs.push([line]);
  });
  // In the order the English prints them.
  const here = runs.sort((x, y) => place(x[0].n) - place(y[0].n))
    .map(run => unit(run, printedEnglish(seg, order, place(run[0].n), place(run.at(-1)!.n) + 1)));
  const away = (seg.english?.away ?? []).flatMap(run => {
    const host = segs.find(s => s.column === run.column);
    const printed = host && printedOrder(host);
    const lines = awayRuns.get(run);
    if (!printed || !lines) return [];
    const at = placeIn(printed);
    return [unit(lines, printedEnglish(host, printed, at(FOREIGN + run.from), at(FOREIGN + run.to) + 1))];
  });
  return [...here, ...away];
}

// The old B-view rule: text from the last tick at or before the line,
// up to the next tick. Other translations use their own tick offsets.
export function bekkerEnglish(seg: Segment, t: Ref, from: number, to: number): string {
  const order = t.slot === 'english' ? printedOrder(seg) : null;
  if (order) return printedEnglish(seg, order, placeIn(order)(from), placeIn(order)(to - 1) + 1);
  const pieces = t.slot === 'english' ? (seg.english ? [seg.english] : []) : overlayPieces(seg,t);
  const start = (piece: typeof pieces[number]) => {
    const chapter = 'chapter' in piece ? piece.chapter : undefined;
    const cont = 'cont' in piece && piece.cont;
    return cont ? seg.greek[0]?.n ?? 1 : seg.chapterStarts?.find(c => c.chapter === chapter)?.beforeLine ?? piece.bekker?.[0]?.n ?? seg.greek[0]?.n ?? 1;
  };
  return pieces.map((piece, k) => {
    if (to <= start(piece) || from >= (pieces[k+1] ? start(pieces[k+1]) : Infinity)) return '';
    const ticks = piece.bekker ?? [];
    let at = -1;
    for (let i=0;i<ticks.length;i++) { if (ticks[i].n <= from) at=i; else break; }
    const end = ticks.find(t => t.n >= to)?.offset ?? piece.text.length;
    return piece.text.slice(at >= 0 ? ticks[at].offset : 0, end).trim();
  }).filter(Boolean).join(' ');
}

/** Widen both languages by the same number of Greek lines, keeping the
 * original unit as the key used to merge hits. Turn units stay unchanged. */
export function pairContext(index: PairIndex, seg: Segment, unit: PairUnit, context: '1' | '3' | 's'): PairUnit {
  if (index.book.turnFlow || context === '1') return unit;
  const reach = context === 's' ? Infinity : 1;
  const from = unit.greek[0]?.n ?? 1;
  const to = unit.greek.at(-1)?.n ?? from;
  const order = printedOrder(seg);
  if (order) {
    const places = unit.greek.map(l => placeIn(order)(l.n));
    const at = (line?: PairUnit['greek'][number]) => seg.greek.findIndex(l => line && sameLine(l, line));
    const greek = seg.greek.slice(Math.max(0, at(unit.greek[0]) - reach), at(unit.greek.at(-1)) + reach + 1);
    return { ...unit, greek: greek.map(lineSpan),
      english: Object.fromEntries(index.translations.map(t => [t.id, t.slot !== 'english'
        ? bekkerEnglish(seg, t, from - reach, to + reach + 1)
        // English printed in another column is not widened: its neighbours there are other lines'.
        : awayLine(seg, unit.greek[0]) ? unit.english[t.id]
        : printedEnglish(seg, order, Math.min(...places) - reach, Math.max(...places) + reach + 1)])) };
  }
  const greek = seg.greek.filter(l => l.n >= from-reach && l.n <= to+reach);
  return { ...unit, greek: greek.map(lineSpan),
    english: Object.fromEntries(index.translations.map(t => [t.id, bekkerEnglish(seg,t,from-reach,to+reach+1)])) };
}

// A whole section as one unit: every Greek line, every translation's text.
function wholeSection(index: PairIndex, seg: Segment): PairUnit {
  let unit = index.whole.get(seg.id);
  if (!unit) {
    unit = {
      section: seg.column, turn: -1, first: 0, english: {},
      greek: seg.greek.map(wholeLine),
    };
    for (const t of index.translations) {
      let texts = translationTexts(seg, t);
      if (!texts.length) texts = (index.filed.get(t.id)?.get(seg.id) ?? []).map(f => f.text);
      const text = texts.map(s => s.trim()).filter(Boolean).join(' ');
      if (text) unit.english[t.id] = text;
    }
    index.whole.set(seg.id, unit);
  }
  return unit;
}

/** The unit holding the Greek token at `pos` (a token index within the
 * segment, as the index counts them). A unit with no Greek is never chosen. */
export function unitAtGreek(index: PairIndex, seg: Segment, pos: number): PairUnit {
  const own = index.owners.get(seg.id);
  return own?.[Math.min(Math.max(pos, 0), own.length - 1)] ?? wholeSection(index, seg);
}

/** Whether the reference translation's turn slices, joined in order, are the
 * section's text word for word. Where they are not, a word position cannot be
 * counted through the slices, and unitAtEnglish answers with the section. */
export function referenceJoinHolds(index: PairIndex, seg: Segment, t: Ref): boolean {
  let holds = index.joins.get(seg.id);
  if (holds === undefined) {
    const want = englishWords(seg.english?.text ?? '');
    const got = (index.filed.get(t.id)?.get(seg.id) ?? []).flatMap(f => englishWords(f.text));
    holds = want.length === got.length && want.every((w, i) => w.word === got[i].word);
    index.joins.set(seg.id, holds);
  }
  return holds;
}

/** A translation's texts for `seg` (translationTexts), cut finer: each piece
 * lies in one unit, and the pieces hold the same words in the same order, so
 * the index's word positions count through them unchanged and a passage drawn
 * from one piece never shows another unit's words. Undefined where the words
 * cannot be placed in turns: no turn data, a translation cut by section, or
 * a reference section whose slices do not join to its text. */
export function unitPieces(index: PairIndex, seg: Segment, t: Ref): UnitPiece[] | undefined {
  const key = `${t.id} ${seg.id}`;
  let pieces = index.pieces.get(key);
  if (pieces === undefined) {
    // A translation cut by section on the segment itself (translationTexts
    // reads those first) was indexed from those pieces, not from the turns.
    const placed = t.slot === 'english' ? referenceJoinHolds(index, seg, t) : !translationTexts(seg, t).length;
    const filed = placed ? index.filed.get(t.id)?.get(seg.id) : undefined;
    pieces = filed ? [] : null;
    for (const f of filed ?? []) {
      const unit = (c: Filed['cuts'][number]) => c.unit ?? wholeSection(index, index.book.segments[c.si]);
      const whole = englishWords(f.text).length;
      const parts = f.cuts.map((c, i) => {
        const text = f.text.slice(c.o, f.cuts[i + 1]?.o ?? f.text.length);
        return { text, unit: unit(c), words: englishWords(text).length };
      });
      // A cut inside a word would change the count: leave that text whole.
      if (parts.reduce((n, part) => n + part.words, 0) === whole) pieces!.push(...parts.filter(part => part.text));
      else pieces!.push({ text: f.text, unit: unit(f.cuts[0]), words: whole });
    }
    index.pieces.set(key, pieces);
  }
  return pieces ?? undefined;
}

/** The unit of a section whose Greek holds line `line`, in a book with no
 * turn flow; the whole section where none does. FOREIGN + n is line n of the
 * column whose lines this one's English prints. */
export function unitAtLine(index: PairIndex, seg: Segment, line: number | undefined): PairUnit {
  const foreign = line !== undefined && line > FOREIGN;
  const units = index.bySection.get((foreign ? foreignColumn(seg) : undefined) ?? seg.column) ?? [];
  const n = foreign ? line - FOREIGN : line;
  const own = units.filter(u => u.greek.some(l => l.n === n));
  if (own.length < 2) return own[0] ?? wholeSection(index, seg);
  // A number that stands twice, in two units: the English that prints it in another column means the half that went
  // there. In its own column a number the English prints means the half the text runs on from (the next line follows:
  // 205a25-28, 227a10-33), and a line only reckoned from the numbers before it the half that follows on from them
  // (226b23 after 22, 226b27 after 26).
  const home = index.book.segments.find(s => s.column === own[0].section)!;
  const away = (u: PairUnit) => !!awayLine(home, u.greek[0]);
  const step = home.english?.bekker?.some(t => t.n === n && !t.column) ? 1 : -1;
  const joins = (u: PairUnit) => {
    const l = u.greek.find(g => g.n === n)!;
    return home.greek[home.greek.findIndex(g => sameLine(g, l)) + step]?.n === n! + step;
  };
  return (foreign ? own.find(away) : own.find(u => !away(u) && joins(u)) ?? own.find(u => !away(u))) ?? own[0];
}

/** The whole section as one unit (unitAtGreek's answer where no unit holds
 * the token). */
export function sectionUnit(index: PairIndex, seg: Segment): PairUnit {
  return wholeSection(index, seg);
}

/** The unit holding an English word: `wordPos` is the index's word position,
 * counted through the translation's texts for `seg` (translationTexts). The
 * whole section when the word cannot be placed in a turn. */
export function unitAtEnglish(index: PairIndex, seg: Segment, t: Ref, wordPos: number): PairUnit {
  if (!index.book.turnFlow) {
    const words = translationTexts(seg,t).flatMap(text => englishWords(text));
    const place = englishPlace(seg,t,[wordPos],[words[wordPos]?.word ?? '*'],false);
    return unitAtLine(index, seg, place ? tickLine({ n: place.line, column: place.column }) : undefined);
  }
  let n = wordPos;
  for (const piece of unitPieces(index, seg, t) ?? []) {
    if (n < piece.words) return piece.unit;
    n -= piece.words;
  }
  return wholeSection(index, seg);
}

/** The unit's English in one translation, '' when it has none. With `near`,
 * a unit without any (a few Greek words past where its English was cut) takes
 * the nearest unit's in the same section. */
export function unitEnglish(index: PairIndex, unit: PairUnit, id: string, near = false): string {
  if (unit.english[id] || !near) return unit.english[id] ?? '';
  const peers = index.bySection.get(unit.section) ?? [];
  const at = peers.indexOf(unit);
  let best = '';
  let gap = Infinity;
  peers.forEach((u, i) => {
    if (u.english[id] && Math.abs(i - at) < gap) { best = u.english[id]; gap = Math.abs(i - at); }
  });
  return best;
}

/** A whole section in one translation, '' when it has none there. The
 * reference translation is the segment's own text, and so is a translation
 * cut by section; a turn-aligned one is its words that fall in the section,
 * unit by unit in order. Not the texts the index filed under the segment: it
 * files a turn where its Greek starts, wherever its words fall. */
export function sectionEnglish(index: PairIndex, seg: Segment, t: Ref): string {
  if (t.slot === 'english') {
    if (!seg.english?.away) return seg.english?.text ?? '';
    return sectionSpans(index.book.segments, seg).map(s => s.seg.english!.text.slice(s.from, s.to).trim()).filter(Boolean).join(SPAN_GAP);
  }
  const own = translationTexts(seg, t);
  if (own.length) return own.map(s => s.trim()).filter(Boolean).join(' ');
  return (index.bySection.get(seg.column) ?? []).map(u => u.english[t.id]).filter(Boolean).join(' ');
}

/** English to print under a Greek hit: plain text, cut to PAIR_ENGLISH_WORDS. */
export function pairEnglishText(text: string): string {
  const words = plainEnglish(text).split(/\s+/).filter(Boolean);
  return words.length > PAIR_ENGLISH_WORDS
    ? `${words.slice(0, PAIR_ENGLISH_WORDS).join(' ')} …`
    : words.join(' ');
}

/** Greek to print under an English hit: the unit's first PAIR_GREEK_LINES lines. */
export function pairGreekText(unit: PairUnit): string {
  const lines = unit.greek.map(s => s.text).filter(Boolean);
  return lines.slice(0, PAIR_GREEK_LINES).join(' ') + (lines.length > PAIR_GREEK_LINES ? ' …' : '');
}

/** The context control counts Greek lines, centred on the hit's line (a
 * lettered line, 6b, by its number and letter; the second line of a number by
 * `again`, or, where the caller has only the number, the one in the unit). A
 * hit of several words (a proximity window) names its last word's place in the
 * segment as `lastTok`, and the lines run on to that word's: none is cut. */
export function pairGreekWindow(seg: Segment, unit: PairUnit, line: number, context: '1' | '3' | 's', lastTok?: number, sub?: string, again?: number): PairUnit {
  if (context === 's') return unit;
  const count = Number(context);
  const standing = again ?? unit.greek?.find(l => l.n === line && (l.sub ?? '') === (sub ?? ''))?.again ?? 1;
  const exact = seg.greek.findIndex(l => sameLine(l, { n: line, sub, again: standing }));
  const own = exact >= 0 ? exact : seg.greek.findIndex(l => l.n === line && (l.sub ?? '') >= (sub ?? ''));
  const at = Math.max(0, own >= 0 ? own : seg.greek.findIndex(l => l.n > line));
  const from = Math.max(0, Math.min(at - Math.floor(count / 2), seg.greek.length - count));
  let to = from + count;
  if (lastTok !== undefined) {
    let n = 0;
    for (let i = 0; i < seg.greek.length; i++) {
      n += seg.greek[i].tokens.length;
      if (lastTok < n) { to = Math.max(to, i + 1); break; }
    }
  }
  return { ...unit, greek: seg.greek.slice(from, to).map(lineSpan) };
}

/** The Greek about a line that two ways of placing it put on `a` and on `b`: the lines about both where they are
 * one or two apart, so a line either side of each, and about `a` alone where they are further off or the reader
 * asked for one line. `a` is the line itself, its standing with it; `b` is a number, and where that stands twice
 * the nearer to `a` is meant. */
export function pairGreekBoth(seg: Segment, unit: PairUnit, a: LineName, b: LineName, context: '1' | '3' | 's'): PairUnit {
  const window = (l: LineName) => pairGreekWindow(seg, unit, l.n, context, undefined, l.sub, l.again ?? 1);
  const one = window(a);
  if (context !== '3') return one;
  const at = (l: LineName) => seg.greek.findIndex(x => sameLine(x, l));
  const near = seg.greek.filter(l => l.n === b.n && (l.sub ?? '') === (b.sub ?? ''))
    .reduce<LineName>((best, l) => (Math.abs(at(l) - at(a)) < Math.abs(at(best) - at(a)) ? l : best), b);
  const [first, second] = [one, window(near)].map(u => u.greek.map(at));
  if (Math.abs(first[0] - second[0]) > 2) return one;
  const greek = seg.greek.slice(Math.min(first[0], second[0]), Math.max(first.at(-1)!, second.at(-1)!) + 1);
  return { ...unit, greek: greek.map(lineSpan) };
}

/** English window within the aligned span. A hit supplies its character
 * offset; otherwise ticks place the Greek line in this translator's text
 * (`seg` and `line` as printedAt gives them). */
export function pairEnglishWindow(seg: Segment, t: Ref, unit: PairUnit, line: number, greekWords: number, hitOffset?: number): string {
  const text = plainEnglish(unit.english[t.id] ?? '');
  let center = hitOffset;
  if (center === undefined) {
    const pieces = t.slot === 'english' ? (seg.english ? [seg.english] : []) : overlayPieces(seg, t);
    const order = t.slot === 'english' ? printedOrder(seg) : null;
    const place = placeIn(order);
    const lastPlace = order ? order.length - 1 : seg.greek.at(-1)?.n;
    line = place(line);
    for (const piece of pieces) {
      const ticks = (piece.bekker ?? []).map(tick => ({ ...tick, n: place(tickLine(tick)) }));
      const before = [...ticks].reverse().find(tick => tick.n <= line);
      const after = ticks.find(tick => tick.n > line);
      if (!before) continue;
      const end = after ?? { n: (lastPlace ?? line) + 1, offset: piece.text.length };
      const offset = before.offset + (end.offset - before.offset) * (line - before.n) / Math.max(1, end.n - before.n);
      // The span is a trimmed slice of this piece (possibly with its peers).
      const plainPiece = plainEnglish(piece.text);
      const start = plainPiece.indexOf(text);
      if (start >= 0) { center = plainEnglish(piece.text.slice(0, Math.round(offset))).length - start; break; }
      const anchor = plainEnglish(piece.text.slice(before.offset, after?.offset)).trim();
      const inSpan = text.indexOf(anchor);
      if (anchor && inSpan >= 0) { center = inSpan + plainEnglish(piece.text.slice(before.offset, Math.round(offset))).length; break; }
    }
  }
  return cutEnglish(text, center ?? 0, greekWords);
}

/** A passage of `text` around the character `centre`, sized to the Greek beside it: 30 to 80 words. */
export function cutEnglish(text: string, centre: number, greekWords: number): string {
  return cutWords(text, (words, wordAt) => {
    const count = englishCount(greekWords);
    const from = Math.max(0, Math.min(wordAt(centre) - Math.floor(count / 2), words - count));
    return [from, from + count];
  });
}
export const MOST_ENGLISH = 80;
export const englishCount = (greekWords: number) => Math.min(MOST_ENGLISH, Math.max(30, Math.round(greekWords * 1.4)));

/** Where the words of a text stand, for a text cut more than once. */
export const wordSpans = (text: string): [number, number][] =>
  Array.from(text.matchAll(/\S+/g), w => [w.index, w.index + w[0].length]);

/** The words of `text` that `pick` chooses, [from, to), with dots where words are left out. `pick` is given how
 * many there are, and the word at a character. */
export function cutWords(text: string, pick: (words: number, wordAt: (offset: number) => number) => [number, number], words = wordSpans(text)): string {
  if (!words.length) return '';
  const [first, end] = pick(words.length, offset => {
    const found = words.findIndex(w => w[1] > offset);
    return found < 0 ? words.length - 1 : found;
  });
  const from = Math.max(0, first);
  const to = Math.min(words.length, end);
  return (from ? '… ' : '') + text.slice(words[from][0], words[to - 1][1]) + (to < words.length ? ' …' : '');
}
