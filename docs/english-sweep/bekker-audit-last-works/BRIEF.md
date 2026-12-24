# Placing Bekker line numbers in the English: the reader's brief

You are one of several readers working apart. You read the Greek and the English and say, for each starred Greek line, on which English word its line
number goes. Work only from your packet and this brief. Open no other file and look nothing up: not the repository, not the site, not another
reader's answers. This is a blind reading, and seeing the present place spoils it.

## The packet

For each chapter: the Greek lines with their numbers, then the English. A star marks a line to place. After a starred line, `[s 12/31]` says that its first
word is number 12, counting from 0, of the 31 words of its Greek sentence. A Greek sentence ends at a full stop, a raised dot `·` or a question mark
`;`, also where a closing bracket or quotation mark stands before it. `[s 0/31]` means the line opens a sentence. In the English, `‹120›` stands before word 120. Words are runs of letters, apostrophes and
hyphens; a dash parts two words; figures are not words. Count on from the last mark.

A chapter may open or close in the middle of a Greek line; then only the words inside the chapter are shown. A long chapter may be cut into two packets.

## The rules

Every rule names the English word that gets the number.

**R1. Line start.** The number goes where the Greek line starts in the English: the earliest English word that renders the line's first Greek words (its
first three that have English; skip postpositives such as δέ, γάρ, μέν, οὖν, τε, δή, ἄρα, ἄν), stepping back over up to three short function words
("with", "the", "for") that open the phrase. The step back may take in an article or preposition that opens the phrase. It does not cross a word that
clearly renders the line before; an article or preposition whose Greek stands at the end of the line before is that line's.

**R2. No spillover skip.** When a line opens by finishing the previous sentence or clause, the number stays on those opening words. It does not skip
ahead to the new sentence. (R5 and R7 are the exceptions.)

**R3. A column's first line** (859a1, 859b1 and so on; the packet says COLUMN START). The number goes as far into the English sentence as the line break
falls in the Greek sentence. With `[s k/n]`, and the Greek sentence's English running from word A to word B, the word is A + round(k/n × (B − A + 1)).
Give this word even where R1 would name another. **But look hard at it.** R3 is a starting point and has often given a poor word: one inside a phrase, or
in another line's English. If someone reading across from the Greek line would be better served by a different word, give that word in `objection`.
Do so whenever you truly prefer it by more than two words; do not when the two are about as good.

**R4. Opening words moved later.** When the English of the line's first words comes after most of the line's other English, use the sentence fraction, as
in R3. (Not when only one stray word comes late and the line really opens in its place.)

**R5. A short sentence ending pulled back.** When a line opens with at most four words (postpositives not counted) that close the previous sentence, and
at least 8 words of the English of the line just before (not of lines before that) still stand between the R1 place and the English of the line's next sentence: with one or two such
words, the number goes to the English of the next clause (the first Greek word after the sentence end); with three or four, to the sentence fraction.

**R6. Clause start.** When the English clause that holds the place opens with words that render the same Greek line, and most of the words before the place
in that clause are that line's, the number moves back to the clause start (at most 15 words). A clause starts after any punctuation mark.
*Counting it.* Take the words from the clause's first word up to the place. The first of them that renders any Greek must render this line's; here particles do count ("for"
is this line's word if its γάρ is, "now" or "thus" if its μὲν οὖν is). Then count: words that render this line against words that render other lines, earlier or later; a word
with no Greek behind it counts for neither. As many or more of this line's: the number moves back to the clause's first word. Fewer: it stays.

**R7. After the earlier line's English.** When the words after an R1, R2 or R6 place are mostly English of earlier lines, up to the sentence end or a later
line's English, the number goes just after the last of them, so long as at least three of the line's own words follow in that sentence.
Test this every time you land on an R1, R2 or R6 place. It has two fine points:

1. *Mostly* is measured from the place up to **the last earlier word**, and no further. The line's own words after that do not count against the move.
   They are what the number moves to.
2. *That sentence* is the sentence the number would then **stand in**. If the last earlier word closes a sentence or clause, the sentence that begins right
   after it counts.

Look for earlier words only until the first sentence end (`.` `;` `:` `?` `!` or a dash) or the first word that renders a later line.

**Counting *mostly*.** From the place, go word by word to that first sentence end or later line's word, and find the last word in the stretch that renders an earlier
line. Count the words from the place up to and including it. *Earlier*: a word that renders an earlier line's Greek. *Own*: a word that renders this
line's (also when it renders both, or repeats an earlier word because this line's Greek asks for it). An article, "of", "to", "in" or a helping verb goes with the
word it belongs to. A word the translator supplies, with no Greek behind it, counts for neither. **More earlier than own: the number goes just after that last
earlier word**, if three of the line's own words follow. **A tie, or fewer: it stays.** Wherever you use R7, or turn it down where earlier words follow the
place, put the count in `why`: "own 2 (the limit), earlier 3 (of our knowledge): moves".

Order: R5 if it applies; else R3 (a column's first line) or R4, with the fraction; else R1/R2, then R6, then R7.

## R7 by example

All from the Nicomachean Ethics. ‹A› is the line's first word, ‹B› is after the earlier line's English. The last remark is the ruling.

- 1172b5, Greek line χρησιμώτατοι εἶναι, ἀλλὰ καὶ πρὸς τὸν βίον· συνῳδοὶ γὰρ. "True arguments seem, then, ‹A› most useful, not only with a view to
  knowledge, ‹B› but with a view to life also; for since they harmonize". **B**.
- 1125b10, τῆς τιμῆς ἐφιέμενον, τόν τε ἀφιλότιμον ὡς οὐδ' ἐπὶ τοῖς. "we blame both the ambitious man as ‹A› aiming at honour more than is right and from
  wrong sources, ‹B› and the unambitious man as not willing to be honoured". **B**.
- 1099a25, εὐδαιμονία, καὶ οὐ διώρισται ταῦτα κατὰ τὸ Δηλιακὸν ἐπίγραμμα. "So we see that ‹A› happiness is at once the best, noblest, and most
  pleasant thing, ‹B› and these qualities are not separate, as the inscription at Delos". **B**.
- 1110a15, λεκτέον. πράττει δὲ ἑκών· καὶ γὰρ ἡ ἀρχὴ τοῦ κινεῖν. "'voluntary' and 'involuntary', ‹A› must be used with reference to the moment of
  action. ‹B› Now the man acts voluntarily; for the principle that moves". **B**, a new sentence.
- 1163b25, διωθεῖσθαι. τῷ δὲ φευκτὸν ἢ οὐ σπουδαστὸν τὸ ἐπαρκεῖν. "it is human nature not ‹A› to reject a son's assistance. ‹B› But the son, if he is
  wicked, will naturally avoid aiding". **B**, a new sentence.
- 1152b30, δ' οὒ ἀλλ' αἱρεταὶ τῷδε, ἔνιαι δ' οὐδὲ τῷδε ἀλλὰ ποτὲ καὶ. "some will be bad if taken without qualification ‹A› but not bad for a
  particular person, ‹B› but worthy of his choice". **A**. The words between are this line's own (δ' οὔ, "but not").

On 32 such lines B was right on 25 and A on 6. The A answers are lines whose words between A and B are really the line's own, or lines with
nothing left to follow.

## How to work

Go line by line and read. First find the English of the line before, the line, and the line after. Then apply the rules. Do not space numbers evenly and
do not guess from the count. Do not write a program to place them.

If the rules, followed as written, give a plainly bad place, still give the rules' word, and put your better word and the reason in `objection`.
Do not object over taste, or over two words or fewer.

If the translator is too free for the line's start to be fixed to within about three words, set `free` to true and give your best word. Say so rather than forcing it.
Do not use `free` for mere difficulty.

If a whole line has no English (the translator leaves the passage out), give the word that follows the gap, set `free` to true and begin `why` with
"not translated". Two numbers may then share a word.

A line at a chapter's edge may have its English in the neighbouring chapter, because the translator parts the text elsewhere. Then give the nearest word inside the chapter,
set `free` to true and begin `why` with "in the next chapter" or "in the chapter before".

## What to write

A JSON list, one object a starred line, in the packet's order:

    {"n": "999a25", "i": 1334, "w": "it has the power", "rule": "R6", "why": "κινητικὸν εἶναι = the power to originate; clause opens with this line", "free": false, "objection": null}

`i` is the word's number and `w` the English from that word on (three to five words). `rule` is the rule that fixed the place. `why` is one short clause.
`objection` is null or {"i": …, "w": "…", "why": "…"}. Then run the check named in your task until it prints OK. It tests only that every line
is there and that `i` and `w` agree, and lists places that run backwards for you to look at again.
