# Counting "mostly" in R7

Read BRIEF.md first. This page only fixes how R7's *mostly* is counted, because close cases came out differently from one reader to
the next. It adds nothing to the rule: it is how the rule was run when it was adopted.

From the R1, R2 or R6 place, go word by word to the first sentence end (`.` `;` `:` `?` `!` or a dash) or the first word that renders a later
line. Find the **last** word in that stretch that renders an earlier line. Now count the words from the place up to and including it:

- **Earlier**: a word that renders the Greek of an earlier line. **Own**: a word that renders this line's Greek (also when it renders both).
- An article, "of", "to", "in" or a helping verb belongs with the word it goes with: "the limit | of knowledge" is 2 own, 2 earlier.
- A word the translator supplies, with no Greek behind it, counts for neither.

**More earlier than own: the number goes just after that last earlier word**, so long as at least three of this line's own words follow in
the sentence the number would then stand in. **A tie, or fewer earlier than own: the number stays.**

Then answer. The numbers here were chosen because the count is close. The options have no source given, and one being there says nothing
for it. You may choose another word. The word links were made by a machine and can be wrong: use your own reading of the Greek. The other
rules hold as in BRIEF.md (R6 before R7; R4 and R5 where they apply).

For each number, one JSON object, in the order of the packet. In `why` give the count, as "own 2 (the limit), earlier 2 (of knowledge): stays":

    {"n": "1172b5", "i": 1334, "w": "but with a view", "rule": "R7", "why": "...", "settled": true, "better": null}

`settled` is false only if two places more than two words apart are equally right under the rules; put the other word in `better`.
