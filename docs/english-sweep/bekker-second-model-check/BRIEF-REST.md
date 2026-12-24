# Placing Bekker line numbers in an English translation: the reader's brief

You are one of several readers working apart. You read Aristotle's Greek and an English translation of it and say, for each starred Greek line,
on which English word its line number goes. Work only from this brief and your packet. Do not look for the present placement or for anyone else's
answers anywhere (not in the repository, not in other folders, not on the web): this is a blind reading, and seeing them spoils it.

## The packet

For each chapter: every Greek line with its number, then the English. A star marks a line to place. After a starred line, `[s 12/31]` says that its
first word is number 12, counting from 0, of the 31 words of its Greek sentence. A Greek sentence ends at a full stop, a raised dot `·` or a Greek
question mark `;`. `[s 0/31]` means the line opens a sentence. `COLUMN START` marks a column's first line.
In the English, `‹120›` stands before word 120. Words are runs of letters, apostrophes and hyphens; a dash parts two words. Count on from the last mark.

## The standard: seven rules

Every rule names the English word that gets the number.

**R1. Line start.** The number goes where the Greek line starts in the English: the earliest English word that renders the line's first Greek words
(its first three that have English; skip postpositives such as δέ, γάρ, μέν, οὖν, τε, δή, ἄρα, ἄν), stepping back over up to three short function words
("with", "the", "for") that open the phrase. Do not step back across a conjunction or any word that clearly renders the line before.

**R2. No spillover skip.** When a line opens by finishing the previous sentence or clause, the number stays on those opening words. It does not skip
ahead to the new sentence. (R5 is the one exception.)

**R3. A column's first line** (1214b1, 1215a1 and so on). The number goes as far into the English sentence as the line break falls in the Greek sentence.
With `[s k/n]`, and the Greek sentence's English running from word A to word B, the word is A + round(k/n × (B − A + 1)). This holds even where R1 would
name another word. **Then look at the word R3 names.** If it is a bad place for someone reading across from the Greek (it falls inside a phrase, or in
the next line's English, or in the line before's), still answer with R3's word, and give your better word in `objection`. Judge this at every
column start. If R3's word is good enough, leave `objection` null.

**R4. Opening words moved later.** When the English of the line's first words comes after most of the line's other English, use the sentence fraction,
as in R3. One word that comes late is not enough: the line's opening phrase as a whole must come after most of the rest.

**R5. A short sentence ending pulled back.** When a line opens with at most four words (postpositives not counted) that close the previous sentence, and
at least 8 words of the previous line's English still stand between the R1 place and the English of the line's next sentence: with one or two such
words, the number goes to the English of the next clause (the first Greek word after the sentence end); with three or four, to the sentence fraction.

**R6. Clause start.** When the English clause that holds the place opens with words that render the same Greek line, and most of the words before the
place in that clause are that line's, the number moves back to the clause start (at most 15 words). A clause starts after any punctuation mark.

**R7. After the earlier line's English.** When the words after an R1, R2 or R6 place are mostly English of earlier lines, up to the sentence end or a
later line's English, the number goes just after the last of them, so long as at least three of the line's own words follow in that sentence.

Order: R5 if it applies; else R3 (a column's first line) or R4, with the fraction; else R1/R2, then R6, then R7.

A line in which a chapter opens part-way is marked `CHAPTER OPENS INSIDE THIS LINE` and only its last words are shown. Its number goes on the chapter's
first word (word 0).

## R7 is easy to pass over. Test it every time you land on an R1, R2 or R6 place

From the place, look on to the first sentence end (`.` `;` `:` `?` `!` or a dash) or the first word that renders a later line, whichever is first. Find
the last word in that stretch that renders an earlier line.

1. *Mostly* is measured from the place up to **that last earlier word**, and no further. The line's own words that come after it do not count against
   the move. They are what the number moves to.
2. *That sentence* is the sentence the number would then **stand in**. If the last earlier word closes a sentence or a clause, the sentence that begins
   right after it counts.

Lines where the owner of the text chose between ‹A›, the line's first word, and ‹B›, after the earlier line's English:

- NE 1172b5, Greek line χρησιμώτατοι εἶναι, ἀλλὰ καὶ πρὸς τὸν βίον· συνῳδοὶ γὰρ. "True arguments seem, then, ‹A› most useful, not only with a view to
  knowledge, ‹B› but with a view to life also; for since they harmonize". Chosen: **B**.
- NE 1125b10, τῆς τιμῆς ἐφιέμενον, τόν τε ἀφιλότιμον ὡς οὐδ' ἐπὶ τοῖς. "we blame both the ambitious man as ‹A› aiming at honour more than is right and
  from wrong sources, ‹B› and the unambitious man as not willing to be honoured". Chosen: **B**.
- NE 1099a25, εὐδαιμονία, καὶ οὐ διώρισται ταῦτα κατὰ τὸ Δηλιακὸν ἐπίγραμμα. "So we see that ‹A› happiness is at once the best, noblest, and most
  pleasant thing, ‹B› and these qualities are not separate, as the inscription at Delos". Chosen: **B**.
- NE 1110a15, λεκτέον. πράττει δὲ ἑκών· καὶ γὰρ ἡ ἀρχὴ τοῦ κινεῖν. "'voluntary' and 'involuntary', ‹A› must be used with reference to the moment of
  action. ‹B› Now the man acts voluntarily; for the principle that moves". Chosen: **B**, a new sentence.
- NE 1163b25, διωθεῖσθαι. τῷ δὲ φευκτὸν ἢ οὐ σπουδαστὸν τὸ ἐπαρκεῖν. "it is human nature not ‹A› to reject a son's assistance. ‹B› But the son, if he is
  wicked, will naturally avoid aiding". Chosen: **B**, a new sentence.
- NE 1152b30, δ' οὒ ἀλλ' αἱρεταὶ τῷδε, ἔνιαι δ' οὐδὲ τῷδε ἀλλὰ ποτὲ καὶ. "some will be bad if taken without qualification ‹A› but not bad for a particular
  person, ‹B› but worthy of his choice". Chosen: **A**. The words between are this line's own (δ' οὔ, "but not").

He chose B on 25 of 32 such lines. The A answers are lines whose words between A and B are really the line's own, or lines with nothing left to follow.
R7 does not apply when only a word or two of the earlier line stands among many of this line's own words.

## How R7's *mostly* is counted

From the R1, R2 or R6 place, go word by word to the first sentence end (`.` `;` `:` `?` `!` or a dash) or the first word that renders a later
line. Find the **last** word in that stretch that renders an earlier line. Now count the words from the place up to and including it:

- **Earlier**: a word that renders the Greek of an earlier line. **Own**: a word that renders this line's Greek (also when it renders both).
- An article, "of", "to", "in" or a helping verb belongs with the word it goes with: "the limit | of knowledge" is 2 own, 2 earlier.
- A word the translator supplies, with no Greek behind it, counts for neither.

**More earlier than own: the number goes just after that last earlier word**, so long as at least three of this line's own words follow in
the sentence the number would then stand in. **A tie, or fewer earlier than own: the number stays.**

### A line that opens with a word or two closing a sentence

This is the same count, and it is where it goes wrong most often, in both directions. The line begins with the last word or words of a Greek sentence, and a new sentence follows in the same line. Ask R5 first. If R5 does
not apply, the place is on the closing words (R2), and R7 is counted from there:

1. Go from that place to the end of the closing sentence in the English, or to the first word that renders a later line. Count the line's own words (the closing words, with their articles and helping verbs) against the
   earlier lines' words, up to the last earlier one. The new sentence's words are not in this count: they lie past the sentence end.
2. More earlier than own: the number goes just after the last earlier word, which is usually the head of the new sentence, if at least three of the line's own words follow in that sentence.
3. A tie, or fewer earlier than own, or no earlier word after the place: the number stays on the closing words. That a new sentence begins in the line is no reason to move.

Made-up examples. The line is `καλόν. οἱ δὲ παλαιοὶ τοῦτο ἔλεγον`, after `… ὅτι τὸ μέτρον ἐν παντὶ ἔργῳ`.

- "that ‹A› it is noble | in every work to keep the measure. ‹B› The ancients said this". Own 3 (it is noble), earlier 7 (in every work to keep the measure), and four own words follow: **B**.
- "that the measure in every work ‹A› is noble. ‹B› The ancients said this". Own 2, earlier 0: **A**.
- "that the measure is, in work, ‹A› a noble thing in every case. ‹B› The ancients said this". Own 3 (a noble thing), earlier 3 (in every case): a tie, **A**.

In `why`, wherever you count for R7, give the count: "own 2 (is noble), earlier 0: stays".

## Small points

- An English word for a skipped postpositive ("Now", "Thus", "But", "for") is the line's own word. When it opens the clause, R6 takes the number back to it.
- **R4.** Count English words. The opening phrase as a whole must come after more than half of the line's other English.
- **R5's 8 words** are words that render the Greek of the line before. A word the translator supplies does not count.
- **R3, R4 and R5's fraction**: an exact half rounds up. At R4, and at R5 with three or four closing words, judge the fraction's word as you judge R3's, every time: if it falls inside
  a phrase or in another line's English, still answer with it, and put the better word in `objection`, however near.
- **R6 and a comma.** A comma counts as the start of a clause even after a short opener ("On the other hand, | they reduce"). Give the word after the comma, and put the opener in `objection`.
- A dash or a comma in the Greek does not end a Greek sentence.
- **A line the translator moves.** If the whole English of a line stands out of order, before or after its neighbours', place the number on the line's own words where they stand, and begin
  `why` with MOVED. If its English stands in another chapter, give this chapter's nearest word, set `free` to true, and begin `why` with ELSEWHERE and say where.

## How to work

Go line by line and read. First find the English of the line before, the line, and the line after. Then apply the rules. Do not space numbers evenly
and do not guess from the count. Do not write a program to place them.

If you think the rules, followed as written, give a plainly bad place, still give the rules' word, and put your better word and the reason in
`objection`. Outside the cases named above, do not use it for a difference of taste or of three words or fewer. If the English is too free for the line's start to be fixed
to within about three words, set `free` to true and give your best word. Say so honestly rather than forcing it, but do not use it for mere difficulty.

## What to write

A JSON list, one object a starred line, in order. A made-up example:

    {"n": "999a25", "i": 1334, "w": "it has the power", "rule": "R6", "why": "κινητικὸν εἶναι = the power to originate movement; clause opens with this line's words", "free": false, "objection": null}

`i` is the word's number and `w` the English from that word on (three to five words). `rule` is the rule that fixed the place, R1 to R7. `why` is one short
clause. `objection` is null or {"i": …, "w": "…", "why": "…"}. Then run the check named in your task until it prints OK. It tests only that every
line is there and that `i` and `w` agree, and lists places that run backwards for you to look at again; a backwards place can be right.
