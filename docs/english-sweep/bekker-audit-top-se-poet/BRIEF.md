# Placing Bekker line numbers in an English translation: the reader's brief

You are one of several readers working apart. You read the Greek and the English and say, for each starred Greek line, on which
English word its line number goes. Work only from your packet and this brief. Do not look for the present placement anywhere (not
in the repository, not on the site, not in any other file of the folder your packet is in): this is a blind reading, and seeing it spoils it.

## The packet

For each chapter: every Greek line with its number, then the English. A star marks a line to place. After a starred line,
`[s 12/31]` says that its first word is number 12, counting from 0, of the 31 words of its Greek sentence. A Greek sentence ends at a
full stop, a raised dot `·` or a question mark `;`. `[s 0/31]` means the line opens a sentence.
In the English, `‹120›` stands before word 120. Words are runs of letters, apostrophes and hyphens; a dash parts two words, and
figures are not words. Count on from the last mark.

## The standard: seven rules

Every rule names the English word that gets the number.

**R1. Line start.** The number goes where the Greek line starts in the English: the earliest English word that renders the line's first
Greek words (its first three that have English; skip postpositives such as δέ, γάρ, μέν, οὖν, τε, δή, ἄρα, ἄν), stepping back
over up to three short function words ("with", "the", "for") that open the phrase. The step back may take in an article or
preposition; it does not cross a conjunction, or any word that clearly renders the line before. A line that opens a chapter whose English
opens with that line's words goes on the chapter's first word.

**R2. No spillover skip.** When a line opens by finishing the previous sentence or clause, the number stays on those opening words. It
does not skip ahead to the new sentence. (R5 is the one exception.)

**R3. A column's first line** (101a1, 101b1 and so on: always line 1). The number goes as far into the English sentence as the line break falls in
the Greek sentence. With `[s k/n]`, and the Greek sentence's English running from word A to word B, the word is
A + round(k/n × (B − A + 1)). Give that word as `i`, even where R1 would name another. (See "Both words" below.)

**R4. Opening words moved later.** When the English of the line's first words comes after most of the line's other English, use the
sentence fraction, as in R3. Test it properly: one late word is not enough if the line's opening phrase as a whole stands in its place.

**R5. A short sentence ending pulled back.** When a line opens with at most four words (postpositives not counted) that close the previous
sentence, and at least 8 words of the previous line's English still stand between the R1 place and the English of the line's next
sentence: with one or two such words, the number goes to the English of the next clause (the first Greek word after the sentence end);
with three or four, to the sentence fraction.

**R6. Clause start.** When the English clause that holds the place opens with words that render the same Greek line, and most of the words
before the place in that clause are that line's, the number moves back to the clause start (at most 15 words). A clause starts after any
punctuation mark.

**R7. After the earlier line's English.** When the words after an R1, R2 or R6 place are mostly English of earlier lines, up to the sentence
end or a later line's English, the number goes just after the last of them, so long as at least three of the line's own words follow in that
sentence. This rule is easy to pass over. **Test it every time you land on an R1, R2 or R6 place.** Two phrases in it are read as follows:

1. *Mostly* is measured from the place up to **the last earlier word**, and no further. The line's own words that come after that last
   earlier word do not count against the move. They are what the number moves to.
2. *That sentence* is the sentence the number would then **stand in**. If the last earlier word closes a sentence or a clause, the sentence that
   begins right after it counts.

Look for earlier words only until the first sentence end (`.` `;` `:` `?` `!` or a dash) or the first word that renders a later line.

**How to count *mostly*.** Go word by word from the R1, R2 or R6 place to the last word that renders an earlier line. *Earlier*: a word that renders
the Greek of an earlier line. *Own*: a word that renders this line's Greek (also when it renders both). An article, "of", "to", "in" or a helping verb
belongs with the word it goes with: "the limit | of knowledge" is 2 own, 2 earlier. A word the translator supplies, with no Greek behind it, counts for neither. **More
earlier than own: the number goes just after that last earlier word. A tie, or fewer earlier than own: it stays.** Where the count is close, give it in `why`, as
"own 2 (the limit), earlier 2 (of knowledge): stays".

Order: R5 if it applies; else R3 (a column's first line) or R4, with the fraction; else R1/R2, then R6, then R7.

## R7 by example

From the Ethics; ‹A› is the line's first word, ‹B› the word after the earlier line's English.

- 1172b5, line χρησιμώτατοι εἶναι, ἀλλὰ καὶ πρὸς τὸν βίον· συνῳδοὶ γὰρ. "True arguments seem, then, ‹A› most useful, not only with a view to
  knowledge, ‹B› but with a view to life also; for since they harmonize". Right: **B**.
- 1125b10, τῆς τιμῆς ἐφιέμενον, τόν τε ἀφιλότιμον ὡς οὐδ' ἐπὶ τοῖς. "we blame both the ambitious man as ‹A› aiming at honour more than is right
  and from wrong sources, ‹B› and the unambitious man as not willing to be honoured". Right: **B**.
- 1099a25, εὐδαιμονία, καὶ οὐ διώρισται ταῦτα κατὰ τὸ Δηλιακὸν ἐπίγραμμα. "So we see that ‹A› happiness is at once the best, noblest, and most
  pleasant thing, ‹B› and these qualities are not separate, as the inscription at Delos". Right: **B**.
- 1110a15, λεκτέον. πράττει δὲ ἑκών· καὶ γὰρ ἡ ἀρχὴ τοῦ κινεῖν. "'voluntary' and 'involuntary', ‹A› must be used with reference to the moment
  of action. ‹B› Now the man acts voluntarily; for the principle that moves". Right: **B**, a new sentence.
- 1163b25, διωθεῖσθαι. τῷ δὲ φευκτὸν ἢ οὐ σπουδαστὸν τὸ ἐπαρκεῖν. "it is human nature not ‹A› to reject a son's assistance. ‹B› But the son, if he
  is wicked, will naturally avoid aiding". Right: **B**, a new sentence.
- 1152b30, δ' οὒ ἀλλ' αἱρεταὶ τῷδε, ἔνιαι δ' οὐδὲ τῷδε ἀλλὰ ποτὲ καὶ. "some will be bad if taken without qualification ‹A› but not bad for a
  particular person, ‹B› but worthy of his choice". Right: **A**. The words between are this line's own (δ' οὔ, "but not").

Of 32 such lines, B was right on 25. The A answers are lines whose words between A and B are really the line's own, or lines with nothing left to follow.

## Both words

On three points the rules are still being judged, so give two words: `i`, the rule's, and `other`, the word you would give without it.

- **R3, R4, and R5 with the sentence fraction.** `other` is where the line's own words begin in the English, by R1, R2, R6 and R7 as if there were no fraction. Always
  give it, also when it is the same word.
- **R6 and a short opener.** A comma starts a clause even after a short opener of the same line: "On the other hand, | they reduce". `i` is the word after the comma, `other` the opener's first
  word.
- **R5 with one or two closing words**: `other` is the R1 place, on the closing words.

`prefer` says which of the two is the better place for someone reading across from the Greek: "rule", "other", or "same" when they are within two words. A share of a
sentence is only an estimate: it can fall well, or it can fall inside a phrase or in the English of the line before or after. Look, and judge each on its own; every answer is common.

## Lines the translator moves

If the translator sets a whole line's words before the English of an earlier line, or after that of a later one, put the number where the line's own words stand, whatever
its neighbours do, and set `moved` to true.

## How to work

Go line by line and read. First find the English of the line before, the line, and the line after. Then apply the rules. Do not space numbers
evenly and do not guess from the count. Do not write a program to place them; read. Working out a fraction with a calculator is fine.

If the English is too free for the line's start to be fixed to within about three
words, set `free` to true and give your best word. If a line's English is not in this chapter's English at all, or is missing, say so in `why`, set `free`, and give the nearest word.

## What to write

A JSON list, one object a starred line, in order:

    {"n": "1172b5", "i": 1334, "w": "but with a view", "rule": "R7", "why": "χρησιμώτατοι εἶναι = most useful; own 2, earlier 7 (to 'knowledge')", "span": null, "other": null, "prefer": null, "moved": false, "free": false, "objection": null}

`i` is the word's number and `w` the English from that word on (three to five words). `why` is one short clause. `span` is `[A, B]`, the first
and last word of the Greek sentence's English, wherever you used the fraction, and null elsewhere. `other` is null or {"i": …, "w": "…"}, with
`prefer`. `objection` is for any other case where the rules give a plainly bad place: null or {"i": …, "w": "…", "why": "…"}; not for taste, nor for three words or fewer. Then run the check named in your task until it prints OK. It tests only that every line is there, that `i` and
`w` agree, and that the fraction is worked out right, and lists places that run backwards for you to look at again; a backwards place can be right.
