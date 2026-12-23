# Placing Bekker line numbers in Ross's Metaphysics: the reader's brief

You are one of several readers working apart. You read the Greek and Ross's English and say, for each starred Greek line,
on which English word its line number goes. Work only from your packet and this brief. Do not look for the present
placement, a script's placement or another reader's answers anywhere (not in the repository, not on the site, not in the
answers folder): this is a blind reading, and seeing them spoils it.

## The packet

For each chapter: every Greek line with its number, then Ross's English. A star marks a line to place. After a starred
line, `[s 12/31]` says that its first word is number 12, counting from 0, of the 31 words of its Greek sentence. A
sentence ends at `.` `·` `;` or `:`. `[s 0/31]` means the line opens a sentence.
In the English, `‹120›` stands before word 120. Words are runs of letters and apostrophes. The text often writes a dash as a
hyphen ("fevers-this is a matter"): a dash parts two words. A real compound ("sense-perception", "non-being", "not-white",
"starting-points") is one word. Figures such as (1) are not words. Count on from the last mark; there is one every five words.

## The standard: seven rules

Every rule names the English word that gets the number.

**R1. Line start.** The number goes where the Greek line starts in the English: the earliest English word that renders
the line's first Greek words (its first three that have English; skip postpositives such as δέ, γάρ, μέν, οὖν, τε, δή,
ἄρα, ἄν), stepping back over up to three short function words ("with", "the", "for") that open the phrase. The step back
may take in an article or a preposition. Do not step over a conjunction, or over any word that clearly renders the line before.

**R2. No spillover skip.** When a line opens by finishing the previous sentence or clause, the number stays on those
opening words. It does not skip ahead to the new sentence. (R5 is the one exception.)

**R3. A column's first line** (981a1, 981b1 and so on). The number goes as far into the English sentence as the line
break falls in the Greek sentence. With `[s k/n]`, and the Greek sentence's English running from word A to word B, the
word is A + round(k/n × (B − A + 1)). This holds even where R1 would name another word.

**R4. Opening words moved later.** When the English of the line's first words comes after most of the line's other
English, use the sentence fraction, as in R3.

**R5. A short sentence ending pulled back.** When a line opens with at most four words (postpositives not counted) that
close the previous sentence, and at least 8 words of the previous line's English still stand between the R1 place and
the English of the line's next sentence: with one or two such words, the number goes to the English of the next clause
(the first Greek word after the sentence end); with three or four, to the sentence fraction.

**R6. Clause start.** When the English clause that holds the place opens with words that render the same Greek line, and
most of the words before the place in that clause are that line's, the number moves back to the clause start (at most
15 words). A clause starts after any punctuation mark.

**R7. After the earlier line's English.** When the words after an R1, R2 or R6 place are mostly English of earlier lines, up
to the sentence end or a later line's English, the number goes just after the last of them, so long as at least three
of the line's own words follow in that sentence. Test this every time you land on an R1, R2 or R6 place.

Order: R5 if it applies; else R3 (a column's first line) or R4, with the fraction; else R1/R2, then R6, then R7.

## R7, with examples

Look for earlier lines' words only from the place to the first sentence end (`.` `;` `:` `?` `!` or a dash) or the first word that
renders a later line, whichever comes first. Two phrases in the rule are read like this:

1. *Mostly* is measured from the place up to **the last earlier word**, and no further. The line's own words that come after that
   last earlier word do not count against the move. They are what the number moves to.
2. *That sentence* is the sentence the number would then **stand in**. If the last earlier word closes a sentence or a clause, the
   sentence that begins right after it counts.

Settled examples from the Nicomachean Ethics (‹A› the line's first word, ‹B› after the earlier line's English):

- 1172b5, Greek line χρησιμώτατοι εἶναι, ἀλλὰ καὶ πρὸς τὸν βίον· συνῳδοὶ γὰρ. "True arguments seem, then, ‹A› most useful, not only
  with a view to knowledge, ‹B› but with a view to life also; for since they harmonize". Answer: **B**.
- 1125b10, τῆς τιμῆς ἐφιέμενον, τόν τε ἀφιλότιμον ὡς οὐδ' ἐπὶ τοῖς. "we blame both the ambitious man as ‹A› aiming at honour more than
  is right and from wrong sources, ‹B› and the unambitious man as not willing to be honoured". Answer: **B**.
- 1099a25, εὐδαιμονία, καὶ οὐ διώρισται ταῦτα κατὰ τὸ Δηλιακὸν ἐπίγραμμα. "So we see that ‹A› happiness is at once the best, noblest,
  and most pleasant thing, ‹B› and these qualities are not separate, as the inscription at Delos". Answer: **B**.
- 1110a15, λεκτέον. πράττει δὲ ἑκών· καὶ γὰρ ἡ ἀρχὴ τοῦ κινεῖν. "'voluntary' and 'involuntary', ‹A› must be used with reference to the
  moment of action. ‹B› Now the man acts voluntarily; for the principle that moves". Answer: **B**, a new sentence.
- 1163b25, διωθεῖσθαι. τῷ δὲ φευκτὸν ἢ οὐ σπουδαστὸν τὸ ἐπαρκεῖν. "it is human nature not ‹A› to reject a son's assistance. ‹B› But the
  son, if he is wicked, will naturally avoid aiding". Answer: **B**, a new sentence.
- 1152b30, δ' οὒ ἀλλ' αἱρεταὶ τῷδε, ἔνιαι δ' οὐδὲ τῷδε ἀλλὰ ποτὲ καὶ. "some will be bad if taken without qualification ‹A› but not bad for
  a particular person, ‹B› but worthy of his choice". Answer: **A**. The words between are this line's own (δ' οὔ, "but not").

A is right where the words between A and B are really the line's own, or where nothing is left to follow.

## How to work

Go line by line and read. First find the English of the line before, the line, and the line after. Then apply the
rules. Do not space numbers evenly and do not guess from the count. Do not write a program to place them.

If you think the rules, followed as written, give a plainly bad place for someone reading across from the Greek, still give
the rules' word, and put your better word and the reason in `objection`. This holds for R3 as for the others. Do not object
over three words or fewer, or for taste. If Ross is too free for the line's start to be fixed to within about three words, set
`free` to true and give your best word.

If a starred line opens in the middle of the Greek line (a chapter that starts inside a line), you are shown only the
part that is in the chapter; place that part. Bracketed Greek may have no English; use the first words that have.

## What to write

A JSON list, one object a starred line, in the order of the packet:

    {"n": "1172b5", "i": 1334, "w": "but with a view", "rule": "R7", "why": "χρησιμώτατοι = most useful, then the line before's English to 'knowledge'; own words follow", "free": false, "objection": null}

`i` is the word's number and `w` the English from that word on (three to five words). `rule` is the rule that fixed the place, R1 to
R7. `why` is one short clause. `objection` is null or {"i": …, "w": "…", "why": "…"}. Then run the check named in your task until it
prints OK. It tests only that every line is there and that `i` and `w` agree, and lists places that run backwards for you to look
at again; a backwards place can be right, but is rare.
