import type { Segment } from './data';
import { lineIndex } from './moved-lines';
import type { TranslationRef } from './works';

export interface ColumnRow {
  segmentIndex: number;
  blockIndex: number;
  column: string;
  chapter: string;
  chapterStart: boolean;
  paragraph: boolean;  // a shown text starts a paragraph at this row
}
export type RowGroup = ColumnRow[];
type Translation = Pick<TranslationRef, 'id' | 'slot'>;

/** Group chapter rows across adjacent columns when every shown text continues.
 * Translation slots resolve work-specific ids to the emitted fields.
 * With `wholeChapters`, a paragraph start does not end a group (the row records it
 * in `paragraph`): one row carries a chapter's Greek, which the level columns move as one. */
export function rowGroups(segments: Segment[], shownIds: string[], translations: Translation[] = [
  { id: 'english', slot: 'english' }, { id: 'ross', slot: 'secondary' }, { id: 'third', slot: 'third' },
], wholeChapters = false): RowGroup[] {
  const groups: RowGroup[] = [];
  let chapter = '';
  for (const [segmentIndex, seg] of segments.entries()) {
    const starts = [...(seg.chapterStarts ?? [])].sort((a, b) =>
      a.beforeLine - b.beforeLine || a.wordIndex - b.wordIndex);
    const first = starts[0];
    const continuation = !first || first.engOffset > 0 || first.wordIndex > 0 ||
      lineIndex(seg.greek, first.beforeLine) > 0;
    const rows = [...(continuation ? [null] : []), ...starts];
    for (const [blockIndex, start] of rows.entries()) {
      if (start) chapter = start.chapter;
      const breaks = shownIds.some(id => {
        const slot = translations.find(t => t.id === id)?.slot;
        if (slot === 'english') return seg.english?.paraStart === true;
        const pieces = slot === 'secondary' ? (seg.secondary ?? seg.ross) :
          slot === 'third' ? seg.third : seg.overlays?.[id];
        return pieces?.find(p => p.chapter === chapter)?.para === true;
      });
      const row: ColumnRow = { segmentIndex, blockIndex, column: seg.column, chapter, chapterStart: !!start, paragraph: breaks };
      const prevGroup = groups.at(-1);
      const prev = prevGroup?.at(-1);
      if (prev && !start && (wholeChapters || !breaks) && prev.segmentIndex === segmentIndex - 1 &&
          prev.chapter === chapter && nextColumn(prev.column) === seg.column) {
        prevGroup!.push(row);
      } else groups.push([row]);
    }
  }
  return groups;
}

function nextColumn(column: string): string {
  const m = /^(\d+)([ab])$/.exec(column);
  return m ? (m[2] === 'a' ? `${m[1]}b` : `${Number(m[1]) + 1}a`) : '';
}
