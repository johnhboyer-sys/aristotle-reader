// Greek–English word links: which English words render which Greek words, shown by lighting them. The file
// for a book (pipeline word_links.py) holds positions and single words. An English word's number counts the
// words of its chapter from the first, so it does not depend on where Bekker numbers or columns stand.
// Every word is checked against the text on the page, and a link that does not fit is left out.
import { curlyEnglish } from './typography';

export type GreekRef = [line: string, index: number, form: string];
export type EnglishRef = [index: number, word: string];
export type LinkUnit = [greek: GreekRef[], literal: EnglishRef[], loose: EnglishRef[], supplied: EnglishRef[]];
export interface WordLinkData {
  v: 1; work: string; book: number; translation: string;
  groups: { chapters: string[]; words: number[]; units: LinkUnit[] }[];
}
export const KINDS = ['lit', 'loose', 'sup'] as const;
export type Kind = typeof KINDS[number];

// The pipeline's word: letters, apostrophes and hyphens. Keep the two the same.
const WORD_CHAR = /[A-Za-z’'-]/;
const PIECE = /<button\b[\s\S]*?<\/button>|<[^>]*>|&[^;\s]+;|[^<&]+|&/g;

/** Wrap each word of a rendered run in <span class="wl-w">, and its punctuation in <span class="wl-g">. The spaces
 *  stay bare: a space in a span of its own stops the browser hyphenating the word after it, and the lines move.
 *  A word that a tag divides ("vir<mark>tue</mark>") gets a span on each side, the later ones marked data-j.
 *  data-a and data-z mark a word that touches the run's start or end, where a Bekker number may divide it. */
export function wrapWords(html: string): string {
  const out: string[] = [];
  let open = false;          // the last character was a word's
  let any = false;           // some text has been seen
  let last = -1;             // out[] index of the last word span
  const word = (s: string) => {
    out.push(`<span class="wl-w"${open ? ' data-j' : ''}${any ? '' : ' data-a'}>${s}</span>`);
    last = out.length - 1;
    open = any = true;
  };
  const gap = (s: string) => { out.push(s.replace(/\S+/g, (marks) => `<span class="wl-g">${marks}</span>`)); open = false; any = true; };
  for (const [piece] of html.matchAll(PIECE)) {
    if (piece[0] === '<') {
      // The transcription's *italics* part words, as their stars do in the text the pipeline counts.
      if (/^<\/?em\b/.test(piece)) open = false;
      out.push(piece);
    } else if (piece[0] === '&' && piece.length > 1) {
      if (/^&(#39|#x27|apos|rsquo);$/.test(piece)) word(piece); else gap(piece);
    } else {
      for (const [run] of piece.matchAll(/[A-Za-z’'-]+|[^A-Za-z’'-]+/g)) (WORD_CHAR.test(run[0]) ? word : gap)(run);
    }
  }
  if (open) out[last] = out[last].replace('<span class="wl-w"', '<span class="wl-w" data-z');
  return out.join('');
}

interface Unit { greek: HTMLElement[]; english: Record<Kind, HTMLElement[]>; }
interface Lit { unit: Unit; source: HTMLElement; }

/** The box of a word's first line: a word can be divided at a line's end. */
export const firstLine = (el: Element): DOMRect => el.getClientRects?.()[0] ?? el.getBoundingClientRect();

const quiet = (s: string) => s.replace(/['’‘]/g, '');
const says = (els: HTMLElement[]) => quiet(els.map((e) => e.textContent).join(''));
const elision = (s: string) => s.replace(/['\u2018\u2019\u201b\u2032\uff07]/g, '’');
const GREEK_STOP = /[.\u00b7\u0387;\u037e]/;

/** The links of the book on the page. Made once the words are wrapped; made again whenever the text is redrawn. */
export class WordLinks {
  private unitOf = new Map<HTMLElement, Unit>();
  private sentence = new Map<HTMLElement, string>();
  private inSentence = new Map<string, HTMLElement[]>();
  private marked: HTMLElement[] = [];
  lit: Lit | null = null;
  /** Links that fit the page, links that did not, and chapters left out whole. */
  readonly report = { links: 0, skipped: 0, chaptersOut: [] as string[] };

  constructor(private body: HTMLElement, data: WordLinkData) {
    const greek = this.readGreek();
    for (const group of data.groups) {
      const words: HTMLElement[][] = [];
      let fits = true, extra = false;
      group.chapters.forEach((chapter, i) => {
        const here = this.readEnglish(chapter, data.translation);
        // A word more or less would move every number after it. Text after the chapter's own does not: the page
        // prints the next chapter's opening there when the translation breaks at a column (NE VI.12, VIII.5).
        if (here.length < group.words[i]) fits = false;
        else if (here.length > group.words[i]) extra = true;
        words.push(...here.slice(0, group.words[i]));
      });
      const agrees = ([i, word]: EnglishRef) => !!words[i] && says(words[i]) === quiet(curlyEnglish(word));
      if (extra && !group.units.every(([, ...kinds]) => kinds.flat().every(agrees))) fits = false;
      if (!fits) { this.report.chaptersOut.push(...group.chapters); continue; }
      for (const [refs, ...kinds] of group.units) {
        const toks = refs.map(([line, i, form]) => {
          const tok = greek.get(line)?.[i];
          return tok && elision(tok.textContent ?? '') === elision(form) ? tok : null;
        });
        const n = kinds.reduce((sum, k) => sum + k.length, 0);
        if (toks.some((t) => !t)) { this.report.skipped += n; continue; }
        const unit: Unit = { greek: toks as HTMLElement[], english: { lit: [], loose: [], sup: [] } };
        KINDS.forEach((kind, k) => {
          for (const [i, word] of kinds[k]) {
            if (!agrees([i, word])) { this.report.skipped++; continue; }
            unit.english[kind].push(...words[i]);
            this.report.links++;
          }
        });
        for (const t of unit.greek) this.unitOf.set(t, unit);
        this.units.push(unit);
      }
    }
    // An English word may belong to several Greek words: pointing at it lights the one it renders most closely.
    for (const kind of KINDS) for (const unit of this.units) for (const el of unit.english[kind]) if (!this.unitOf.has(el)) this.unitOf.set(el, unit);
  }
  private units: Unit[] = [];

  private put(el: HTMLElement, key: string) {
    this.sentence.set(el, key);
    const list = this.inSentence.get(key);
    if (list) list.push(el); else this.inSentence.set(key, [el]);
  }

  private readGreek(): Map<string, HTMLElement[]> {
    const lines = new Map<string, HTMLElement[]>();
    let s = 0;
    for (const line of this.body.querySelectorAll<HTMLElement>('.greek-line[id], .greek-table tr[id]')) {
      // "L1094a-22", and "L1094a-22-c" for the rest of a line a chapter divides.
      const m = /^L(.+?)-(\d+\w*?)(?:-c)?$/.exec(line.id);
      if (!m) continue;
      const key = m[1] + m[2];
      const toks = lines.get(key) ?? [];
      lines.set(key, toks);
      for (const text of line.querySelectorAll('.line-text')) for (const node of text.childNodes) {
        if (node instanceof HTMLElement && node.classList.contains('tok')) { toks.push(node); this.put(node, `g${s}`); }
        else if (node.nodeType === 3 && GREEK_STOP.test((node as Text).data)) s++;
      }
    }
    return lines;
  }

  private readEnglish(chapter: string, trans: string): HTMLElement[][] {
    const words: HTMLElement[][] = [];
    let s = 0;
    let before: HTMLElement | null = null;     // the word just read, if nothing has followed it
    let goesOn = false;
    for (const row of this.body.querySelectorAll<HTMLElement>('.seg-row[data-chapter]')) {
      if (row.dataset.chapter !== chapter) continue;
      for (const el of row.querySelectorAll<HTMLElement>(`[data-trans="${trans}"] :is(.wl-w, .wl-g)`)) {
        if (el.classList.contains('wl-g')) {
          // A number just before an apostrophe ("man" | "'s") makes it an opening quote on the page. The word goes on.
          if (el.textContent === '‘' && before && 'z' in before.dataset && !el.previousSibling
            && before.closest('.bk-seg')?.nextElementSibling === el.closest('.bk-seg')
            && el.nextSibling instanceof HTMLElement && el.nextSibling.classList.contains('wl-w')) { goesOn = true; continue; }
          this.put(el, `e${chapter}.${s}`);
          if (/[.?!]/.test(el.textContent ?? '')) s++;
          before = null;
          continue;
        }
        const joined = goesOn || 'j' in el.dataset || (before && 'a' in el.dataset && 'z' in before.dataset
          && before.closest('.bk-seg')?.nextElementSibling === el.closest('.bk-seg'));
        goesOn = false;
        if (joined && words.length) words[words.length - 1].push(el); else words.push([el]);
        this.put(el, `e${chapter}.${s}`);
        before = el;
      }
    }
    return words;
  }

  /** The Greek or English word at an element, if it is linked to anything. */
  wordAt(target: EventTarget | null): HTMLElement | null {
    const el = (target as HTMLElement | null)?.closest?.<HTMLElement>('.tok, .wl-w') ?? null;
    return el && this.unitOf.has(el) ? el : null;
  }

  show(source: HTMLElement): boolean {
    const unit = this.unitOf.get(source);
    if (!unit) return false;
    this.clear();
    this.lit = { unit, source };
    const english = KINDS.flatMap((k) => unit.english[k]);
    const mark = (el: HTMLElement, name: string, value = '') => { el.setAttribute(name, value); this.marked.push(el); };
    for (const t of unit.greek) mark(t, 'data-wl', 'lit');
    for (const kind of KINDS) for (const w of unit.english[kind]) if (!w.hasAttribute('data-wl')) mark(w, 'data-wl', kind);
    // One line under "or applied science", not three: b.css carries the mark over the space.
    for (const w of english) {
      const after = w.nextElementSibling;
      const next = after?.classList.contains('fn-anchor') ? after.firstElementChild : after;     // a word glued to its note
      if (/^\s+$/.test(w.nextSibling?.nodeType === 3 ? (w.nextSibling as Text).data : '') && next?.classList.contains('wl-w')
        && next.getAttribute('data-wl') === w.getAttribute('data-wl')) mark(w, 'data-wl-run');
    }
    mark(source, 'data-wl-src');
    // Its sentence stays dark in both columns and the rest fades. A word without English borrows a neighbour's place
    // (John, 26 Dec 2026); with none to borrow nothing fades, or the whole English column would.
    const there = english.length ? english : this.beside(unit.greek[0]);
    if (there.length) {
      const keys = new Set([...unit.greek, ...there].map((el) => this.sentence.get(el)));
      for (const key of keys) for (const el of this.inSentence.get(key ?? '') ?? []) mark(el, 'data-wl-ctx');
      this.body.setAttribute('data-wl-on', '');
    }
    return true;
  }

  /** For a Greek word without English: a word of the English sentence it belongs to, by the nearest word of its own
   *  sentence that has English, Literal or Loose, else Supplied. */
  private beside(tok: HTMLElement): HTMLElement[] {
    const mates = this.inSentence.get(this.sentence.get(tok) ?? '') ?? [];
    const at = mates.indexOf(tok);
    const near = mates.map((el, i) => ({ english: this.unitOf.get(el)?.english, far: Math.abs(i - at) })).sort((a, b) => a.far - b.far);
    for (const kinds of [['lit', 'loose'], ['sup']] as Kind[][]) for (const { english } of near) {
      const first = kinds.map((k) => english?.[k][0]).find(Boolean);
      if (first) return [first];
    }
    return [];
  }

  clear() {
    for (const el of this.marked) for (const a of ['data-wl', 'data-wl-run', 'data-wl-src', 'data-wl-ctx']) el.removeAttribute(a);
    this.marked = [];
    this.body.removeAttribute('data-wl-on');
    this.lit = null;
  }

  /** What a source word's light falls on: its English, or for an English word its Greek. */
  partners(): HTMLElement[] {
    if (!this.lit) return [];
    const { unit, source } = this.lit;
    return source.classList.contains('tok') ? KINDS.flatMap((k) => unit.english[k]) : unit.greek;
  }

  /** The partner a tap brings level: the nearest Literal one, or the nearest of any kind when none is Literal. */
  nearest(): HTMLElement | null {
    if (!this.lit) return null;
    const { unit, source } = this.lit;
    const all = this.partners();
    const literal = source.classList.contains('tok') ? unit.english.lit : all;
    const y = firstLine(source).top;
    const far = (el: HTMLElement) => Math.abs(firstLine(el).top - y);
    return (literal.length ? literal : all).reduce<HTMLElement | null>((best, el) => best && far(best) <= far(el) ? best : el, null);
  }

  /** The way to the partners when none is between top and bottom; null when one is in sight. */
  away(top: number, bottom: number): { up: boolean; el: HTMLElement; text: string } | null {
    const at = this.partners().map((el) => ({ el, r: el.getBoundingClientRect() })).sort((a, b) => a.r.top - b.r.top);
    if (!at.length || at.some(({ r }) => r.bottom > top + 4 && r.top < bottom - 4)) return null;
    const below = at.find(({ r }) => r.top >= bottom - 4);
    const el = (below ?? at[at.length - 1]).el;
    return { up: !below, el, text: this.partners().slice(0, 3).map((e) => e.textContent).join(' ') };
  }

  /** The lit words in a sentence, for a reader who cannot see the marks. */
  spoken(): string {
    if (!this.lit) return '';
    const { unit, source } = this.lit;
    const say = (els: HTMLElement[]) => els.map((e) => e.textContent).join(' ');
    if (!source.classList.contains('tok')) return say(unit.greek);
    const parts = KINDS.map((k) => [k, say(unit.english[k])] as const).filter(([, s]) => s)
      .map(([k, s]) => `${{ lit: 'Literal', loose: 'Loose', sup: 'Supplied' }[k]}: ${s}`);
    return parts.join('. ') || 'No English for this word';
  }
}
