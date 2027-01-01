// The phone's word card: one row for each word a form could be, with every meaning and every parse (John, 30 December
// 2026: "Multiple meanings if there are multiple possible parses").

export interface ParseRow { text: string; dialect: string }
export interface WordCard { id: string; head: string; hom: string; gloss: string; rows: ParseRow[] }
export interface WordRow<C extends WordCard> { head: string; hom: string; gloss: string; rows: ParseRow[]; cards: C[] }

/** LSJ's homographs (νέω A, B and C) share a row, so that the other words the form could be are in sight beside them. */
export function wordRows<C extends WordCard>(cards: C[]): WordRow<C>[] {
  const out: WordRow<C>[] = [];
  for (const card of cards) {
    let row = out.find((r) => r.head === card.head);
    if (!row) { row = { head: card.head, hom: card.hom, gloss: '', rows: [], cards: [] }; out.push(row); }
    row.cards.push(card);
    for (const r of card.rows) if (!row.rows.some((x) => x.text === r.text && x.dialect === r.dialect)) row.rows.push(r);
  }
  for (const row of out) {
    if (row.cards.length > 1) row.hom = '';
    row.gloss = [...new Set(row.cards.map((c) => c.gloss).filter(Boolean))].join(' / ');
    // Aristotle writes Attic: a reading limited to another dialect comes after the rest.
    row.rows = [...row.rows.filter((r) => !r.dialect), ...row.rows.filter((r) => r.dialect)];
  }
  return out;
}

/** How tall the entry may be over a sheet whose top is at `top`: as far as the tapped word's foot where that leaves a
 * readable panel, so the word stays in sight; otherwise over the word, up to the page's head. The page never scrolls to
 * make room (John: "opening the full entry should not make the text shift"). */
export function entryHeight(top: number, head: number, wordFoot: number): number {
  const clear = top - wordFoot - 6;
  const inSight = wordFoot > head && clear >= 220;
  return Math.round(Math.max(80, inSight ? Math.min(clear, 360) : Math.min(top - head - 5, 300)));
}
