import { fetchColumns, parseBekker, type ColumnRef } from '@shared/lib/data';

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

/** On a book page that lacks the cited place: go to the book that has it, if one does. */
export async function followMovedLine(cite: string): Promise<void> {
  const [, prefix, work, book] = /^(.*)\/([^/]+)\/book\/(\d+)\/?$/.exec(location.pathname) ?? [];
  if (!work) return;
  const to = movedTo(Number(book), cite, await fetchColumns(work));
  if (to) location.replace(`${prefix}/${work}/book/${to}${location.search}${location.hash}`);
}
