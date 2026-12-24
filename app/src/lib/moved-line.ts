import { parseBekker, type ColumnRef } from '@shared/lib/data';

/** The book that holds a cited place, when this one does not: a saved link can name
 *  a line that has since moved to the next book (Rhetoric 1377b16-1378a15 stood in
 *  book I until its books were begun where they begin). Null to stay on this page:
 *  the line is here, or nowhere. `cite` is a `loc=` value or a hash. */
export function movedTo(book: number, cite: string, columns: Record<string, ColumnRef[]>): number | null {
  const ref = parseBekker(cite.replace(':', ''));
  const spans = columns[ref?.column ?? cite] ?? [];
  const owners = ref ? spans.filter(s => ref.line >= s.lo && ref.line <= s.hi) : spans;
  return owners.length && !owners.some(s => s.book === book) ? owners[0].book : null;
}
