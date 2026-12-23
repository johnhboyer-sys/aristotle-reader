# New headings for the ones John rejects

John, 2026-12-23, on "The argument stated: what comes to be goes to its end as to a principle": "The argument stated. That's so AI. I hate that." A heading must name the matter of its part (`../../BRIEF.md`, rules 3 to 7). It must not report that the matter was stated, raised, shown, given, set out, made plain, and so on.

`candidates.json` lists, for each work, the ids of parts whose headings a rough search caught. Not all are bad, and it misses some. For your share:

1. Read `samples.json` first: ten worked cases, with `first_draft` where a second reader found a fault in it.
2. Read every heading of your share of `../../<Work>.json` (nodes with `id`, `parent`, `en`, `la`, `said`, `first`, `ibi`) and add any others with the same fault.
3. For each one read the Latin in `../../in/<Work>.json` (a list of `{k, la}`): the paragraph at `said`, the part itself from `first` (from its `ibi` words) up to where the next part begins, and the headings of its parent, siblings, and children. Read it yourself. Do not write headings by a script or from the old heading alone.
4. Decide `change` or `leave`. Leave a heading where the act is the matter ("Proof that ...", "Refutation of ...", "Solution to ...", "Objections to ..."), where Aristotle's own distinguishing or dividing is what the part is about and no better name of the matter exists, or where the caught word is ordinary English ("the soul as moved", "substance considered in itself").
5. For `change`, draft the heading.

What goes wrong most:
- The new heading repeats the parent's or a sibling's matter. Say what sets this part apart.
- It names a premise or an aside and misses the point of the part.
- "Each", "this", "the opposite" with no noun: the heading must stand alone.
- An objector's or opponent's view without its holder, so that it reads as Aristotle's. Write "Objection from ...", "A doubt: whether ...", "Democritus's opinion: ...".
- It says more than Aquinas, or is long. Aim at twelve words or fewer; sixteen is the limit.
- Only the verb is swapped ("The doubt proposed", "Statement of the doubt", "Presentation of ..."). That is the same fault.
Keep it parallel with siblings. If a sibling not in the list must change to stay parallel, add it, with that reason. Counted members (`arg`: "First argument") stay as they are. The word for *enunciatio* waits on John: keep "enunciation". No new parts and no change of structure: if you see a structural fault, put it in `note`.

Write only `out-<share>.json`, a list in outline order of
`{"work","id","said","first","old","verdict":"change"|"leave","new" (for change),"key_la" (an exact quotation, up to 25 words, from the part's Latin that carries the new heading),"note" (only if needed)}`.
`old` and `key_la` must match the files exactly (whitespace aside); check that with a script before you finish. Every candidate of your share must have an entry.
