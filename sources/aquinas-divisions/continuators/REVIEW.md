# Check every part and heading of a continuator's division against the Latin

You are the second reader. The parts were drafted by another reader from `BRIEF.md` (read it whole, and `../BRIEF.md`, to which it sends you: the owner's rules for parts and headings are there). You did not draft them. Do not trust them.

For each part of your share, in order:
1. Read the Latin yourself, in `in/<Work>.json`: the announcement at `said`, and the part from `first` (from its `ibi`) to where the next part begins, whole.
2. Ask of the part: does the author announce it? Is it Aristotle's step, not the commentator's own doubt or explanation? Does it begin where it is said to? Is it under the right parent? Listed (`arg`) if and only if he counts or numbers it?
3. Ask of the heading: does it say what *this* stretch says? Is the view given to its holder? Is it true to the Latin (nothing added, no negation lost, no "all" for "some")? Would it make sense read in the list under its parent and beside its siblings? Does it repeat its parent or a sibling? Does it report what was done ("... stated", "The matter shown") instead of naming the matter? Is it over sixteen words? American spelling.
4. Then look for what is missing: go through the notes and through the Latin for announced members that have no part.

Verdicts:
- `ok`
- `change`: the heading is wrong, vague, or against a rule, and you are sure of a better one. Give `new`, and `key_la`, an exact quotation of up to 25 words from the part's Latin that carries it. Do not change what is already right only because you would have said it otherwise.
- `doubtful`: you see a fault or a real choice that you cannot settle: in the heading, or in the part itself (it should not be there, begins elsewhere, hangs elsewhere). Say what in `why`; give `new` if you have a proposal.
- `missing` (no `id`): an announced member with no part. Give `k`, `la`, `en`, and `parent`.

Write one JSON list, in the order of the outline, **one entry for every part of your share**: `{"id", "verdict"}` for `ok`; and `{"id", "verdict", "new", "key_la", "k", "why"}` (`k` the paragraph of `key_la`) for the others. Judge as you read; do not mark parts `ok` by script. Then run `python3 -I review_check.py <Work> <outline> <your file>`, which must print OK.

Write only your own file and scripts beside it. No git, no network, no subagents.
