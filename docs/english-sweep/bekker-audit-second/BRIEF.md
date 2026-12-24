# Placing Bekker line numbers in an English translation: the reader's brief

You are one of several readers working apart. You read the Greek and the English and say, for each starred Greek line, on which
English word its line number goes. Work only from your packet and this brief. Do not look for the present placement
anywhere (not in a repository, not on a site, not in other files beside your packet): this is a blind reading, and seeing it spoils it.

## The packet

The Greek first, every line with its number, then the English. `=== chapter 1.5 ===` shows where a chapter opens in each. The first and last lines, and the
words before `>>>` and after `<<<`, are only there for context. A star marks a line to place. After a starred line,
`[s 12/31]` says that its first word is number 12, counting from 0, of the 31 words of its Greek sentence. A Greek sentence ends at a
full stop, a raised dot (·) or a question mark (;). `[s 0/31]` means the line opens a sentence.
In the English, `‹120›` stands before word 120. Words are runs of letters, apostrophes and hyphens; count on from the last mark.
The text may use a plain hyphen as a dash ("general-as changes"): that run is one word in the count. If the line begins at its second
part, give the number of the whole run and start `w` with the second part ("as changes predicable").

## The standard: six rules, ruled by the editor who reads the Greek

Every rule names the English word that gets the number.

**R1. Line start.** The number goes where the Greek line starts in the English: the earliest English word that renders the
line's first Greek words (its first three that have English; skip postpositives such as δέ, γάρ, μέν, οὖν, τε, δή, ἄρα, ἄν), stepping
back over up to three short function words ("with", "the", "for") that open the phrase. Do not step back over a conjunction or any
word that clearly renders the line before.

**R2. No spillover skip.** When a line opens by finishing the previous sentence or clause, the number stays on those opening
words. It does not skip ahead to the new sentence. (R5 is the one exception.)

(There is no R3: it was withdrawn. A column's first line, 405a1 or 405b1, is placed like any other line.)

**R4. Opening words moved later.** When the English of the line's first words comes after most of the line's other English, use
the *sentence fraction*: the number goes as far into the English sentence as the line break falls in the Greek sentence. With `[s k/n]`, and the Greek
sentence's English running from word A to word B, the word is A + round(k/n × (B − A + 1)). One early word that comes late is not enough: most of the line must stand before its opening.

**R5. A short sentence ending pulled back.** When a line opens with at most four words (postpositives not counted) that close the
previous sentence, and at least 8 words of the previous line's English still stand between the R1 place and the English of the
line's next sentence: with one or two such words, the number goes to the English of the next clause (the first Greek word after
the sentence end); with three or four, to the sentence fraction.

**R6. Clause start.** When the English clause that holds the place opens with words that render the same Greek line, and most of
the words before the place in that clause are that line's, the number moves back to the clause start (at most 15 words). A clause
starts after any punctuation mark. (So a line that opens a chapter usually stands on the chapter's first word.)

**R7. After the earlier line's English.** When the words after an R1, R2 or R6 place are mostly English of earlier lines, up to
the sentence end or a later line's English, the number goes just after the last of them, so long as at least three of the line's
own words follow in that sentence.

Order: R5 if it applies; else R4, with the fraction; else R1/R2, then R6, then R7.

### R7 in practice: count it on every R1, R2 or R6 place

From the R1, R2 or R6 place, go word by word to the first sentence end (`.` `;` `:` `?` `!` or a dash) or the first word that renders a later
line. Find the **last** word in that stretch that renders an earlier line. Count the words from the place up to and including it:

- **Earlier**: a word that renders the Greek of an earlier line. **Own**: a word that renders this line's Greek (also when it renders both).
- An article, "of", "to", "in" or a helping verb belongs with the word it goes with: "the limit | of knowledge" is 2 own, 2 earlier.
- A word the translator supplies, with no Greek behind it, counts for neither.

**More earlier than own: the number goes just after that last earlier word**, so long as at least three of this line's own words follow in the
sentence the number would then stand in. If the last earlier word closes a sentence or a clause, the sentence that begins right after it counts.
**A tie, or fewer earlier than own: the number stays.** This line's words that come after the last earlier word do not count against the move.

His answers (‹A› the line's first word, ‹B› after the earlier line's English), all from the Ethics:

- 1172b5, Greek line χρησιμώτατοι εἶναι, ἀλλὰ καὶ πρὸς τὸν βίον· συνῳδοὶ γὰρ. "True arguments seem, then, ‹A› most useful, not only with a
  view to knowledge, ‹B› but with a view to life also; for since they harmonize". **B**.
- 1125b10, τῆς τιμῆς ἐφιέμενον, τόν τε ἀφιλότιμον ὡς οὐδ' ἐπὶ τοῖς. "we blame both the ambitious man as ‹A› aiming at honour more than is
  right and from wrong sources, ‹B› and the unambitious man as not willing to be honoured". **B**.
- 1099a25, εὐδαιμονία, καὶ οὐ διώρισται ταῦτα κατὰ τὸ Δηλιακὸν ἐπίγραμμα. "So we see that ‹A› happiness is at once the best, noblest, and
  most pleasant thing, ‹B› and these qualities are not separate, as the inscription at Delos". **B**.
- 1110a15, λεκτέον. πράττει δὲ ἑκών· καὶ γὰρ ἡ ἀρχὴ τοῦ κινεῖν. "'voluntary' and 'involuntary', ‹A› must be used with reference to the moment of
  action. ‹B› Now the man acts voluntarily; for the principle that moves". **B**, a new sentence.
- 1163b25, διωθεῖσθαι. τῷ δὲ φευκτὸν ἢ οὐ σπουδαστὸν τὸ ἐπαρκεῖν. "it is human nature not ‹A› to reject a son's assistance. ‹B› But the son, if
  he is wicked, will naturally avoid aiding". **B**, a new sentence.
- 1152b30, δ' οὒ ἀλλ' αἱρεταὶ τῷδε, ἔνιαι δ' οὐδὲ τῷδε ἀλλὰ ποτὲ καὶ. "some will be bad if taken without qualification ‹A› but not bad for a
  particular person, ‹B› but worthy of his choice". **A**. The words between are this line's own (δ' οὔ, "but not").

He chose B on 25 of 32 such lines and A on 6. The A answers are lines whose words between A and B are really the line's own, or
lines with nothing left to follow.

## Letters, and lines set out of order

- Aristotle's terms are letters (A, B, C), and they come back many times on a page. Never match on letters alone: follow the argument, and check that
  the words around them render the starred line.
- If the translator sets the line's own words before those of an earlier line, or after a later one's, by a whole clause or more, place the number on the
  line's true words all the same and add `"moved": true`. A shift of a word or two inside a clause is not a move.

## Another Greek text

These translators worked from older editions, and in places they render other Greek than the text printed here: a word more or less, another order, a phrase set
elsewhere. Do not force a match. Place the number on the English that stands where the line opens, and say in `text` what differs, naming the English words ("Owen reads
... , not in our Greek"). If the line has no English at all, say so there, set `free` to true, and give the word at which its English would have stood. A free or loose rendering of
the same Greek is not a difference of text: leave `text` null.

A translator's own words in brackets, (thus) or [thus], are his supplement. They count as words he supplies, unless they render the Greek.

## How to work

Go line by line and read. First find the English of the line before, the line, and the line after. Then apply the rules. Do not
space numbers evenly and do not guess from the count. Do not write a program to place them.

If the rules, followed as written, give a plainly bad place, still give the rules' word, and put your better word and the reason in
`objection`. This matters most where the sentence fraction is used (R4, R5): it can fall inside a phrase or in another line's English. It matters too where
R1 or R6 passes over the opening words of a chapter or sentence. Both words are kept. Do not object over taste or over two words or fewer.

If the English is too free for the line's start to be fixed to within about three words, set `free` to true and give your best word.
Say so rather than forcing it.

## What to write

A JSON list, one object a starred line, in the packet's order:

    {"n": "1172b5", "i": 412, "w": "but with a view", "rule": "R7", "why": "the line opens on 'most useful', but the words after it are own 2 (most useful), earlier 7 (not only with a view to knowledge): moves", "free": false, "text": null, "objection": null}

`i` is the word's number and `w` the English from that word on (three to five words). `why` is one short clause. `objection` is null or
{"i": …, "w": "…", "why": "…"}. For R7, give the count in `why`. `text` is null or the note described above. Then run the check named in your task until it prints OK. It tests only that every line is
there and that `i` and `w` agree, and lists places that run backwards for you to look at again; a backwards place can be right.
