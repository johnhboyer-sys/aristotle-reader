# Lines a translator prints out of order (2026-12-24)

How a move is declared: `moved_lines` under `english.primary` in the manifest, one entry per run,
`{ column, from, to, before }`. `pipeline/aristotle_pipeline/refs.py` (`printed_order`) and
`shared/lib/moved-lines.ts` read it. A run must stay inside one column.
Where only the Greek is out of order, the entry is `{ column, by_number: true }`. The screenshots here are of the two
Metaphysics places, before and after.

## Other places (a list only; nothing here is fixed)

Found from the word links of every public translation: each Greek line's place in the English, compared with its
neighbours'. Metaphysics 1070a20 came out of the same search unprompted. 1029b did not: its links were cut at the
wrong chapter. The places below were then read in the text. The links are machine-made, so a short move can be missed.

### The translator moves lines, and a printed number is affected

| Place | What happens | Site now |
|---|---|---|
| Politics 1300b24-26, Jowett | The kinds of homicide come after 1300b30 | Shows 30, then 25: right for his order, undeclared. The Politics audit proposes a later word for b25, which keeps the order |
| Poetics 1456a7-10, Fyfe | Plot and denouement come before "There are four varieties", 1455b32 | 1456a10 has no number, and 1456a1 stands on the words of a9 |
| Physics 227a7-10, the Oxford translation | "Every change implies a pair of opposites" comes before the last lines of 226b | 227a7 stands on "A thing is 'in succession'", which is 226b34 on. The Greek moves these lines as well, to a third place, after 226b23; Bekker has them after 227a6 |

The last two cross a column, which `moved_lines` cannot say yet.

### The Greek is moved, and the English keeps the old order

The Oxford text we print moves these lines; the translations do not. The English numbers rise, so nothing fails; but in
a column whose Greek opens on a higher number, the lower ones get no number until it is declared `by_number`.

- De anima 430b14-15 (printed at 430b20), Smith.
- Physics 205a25-29 (printed at the end of 205a). 205a30 and 205a35 have no number on the site.
- Not settled here: Physics 227a1, 227a5 and 243a15-243a40 have no number either. 227a opens on line 7 in the Greek.
  243a runs 30-40, then 11-20, so its two parts need a look before it is declared.
- Prior Analytics 68a8-11 and 70a10, both translations.

### Moved, but no printed number runs back

Whole clauses set earlier or later by 40 words or more, between two numbers: Rhetoric 1388a24 (Freese), History of
Animals 528b2-3 and 524a8, Parts of Animals 687b20-21 and 655b36-37, Ethics 1112a28-29 and 1108a32 (Rackham),
Generation and Corruption 335b3. Shorter shifts of a clause inside its sentence are common and are not listed.

## The 19 columns in KNOWN_BACK (preflight.py)

Only Politics 1300b is a real move. In the other 18 the links show the English in order, so the numbers are misplaced:
Prior Analytics 56a, 70a; De caelo 270a; Generation of Animals 722b; De interpretatione 19b, 21b, 22b;
Metaphysics 1012a; Parts of Animals 652a; Physics 225a; Politics 1276a, 1277a, 1287a, 1298b; Topics 132b, 133a, 136a, 137a.
