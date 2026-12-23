# Second reading of the new headings

Read `../../BRIEF.md` (rules 3 to 7) and `BRIEF.md` here. You are given a list of parts with the old heading and either a new one (`change`) or the decision to `leave` the old. You are not given the drafter's reasons. Judge each against the Latin yourself.

For each entry read, in `../../in/<Work>.json`, the paragraph at `said` and the part itself, from `first` (from its `ibi` words in `../../<Work>.json`) to where the next part begins, and look at the headings of its parent, siblings, and children (with the new headings of any that are in the list).

Ask: Does the heading name what this part is about, and its main point, not a premise or an aside? Does it say anything Aquinas does not? Does it repeat its parent or a sibling? Is an opponent's view, an objection, or a doubt plainly marked as such, with its holder where the Latin names one? Can it stand alone? Is it a plain, short noun phrase, not a sentence, parallel with its siblings? Has only the verb been swapped? For `leave`: does the old heading really name the matter? Be strict, and do not invent faults or change a heading only for taste.

Write only `check-<share>.json`, a list with every entry in order: `{"work","id","verdict":"fine"|"fault"}` and, for a fault, `"why"` (one sentence), `"la"` (the deciding Latin, quoted exactly, up to 30 words), and `"better"` (a heading of twelve words or fewer if possible, sixteen at most, that would itself pass). Check with a script that every `la` is in the Latin and every entry is there. Use scripts only for that and to print context.
