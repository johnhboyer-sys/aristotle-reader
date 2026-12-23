# Placing Bekker line numbers in Smith's De anima: the reader's brief

You are one of several readers working apart. You read the Greek and Smith's English and say, for each starred Greek
line, on which English word its line number goes. Work only from your packet and this brief. Do not look for the
present placement anywhere (not in the repository, not on the site): this is a blind reading, and seeing it spoils it.

## The packet

For each chapter: every Greek line with its number, then Smith's English. A star marks a line to place. After a
starred line, `[s 12/31]` says that its first word is number 12, counting from 0, of the 31 words of its Greek
sentence (a sentence ends at `.` `·` `;` or `:`). `[s 0/31]` means the line opens a sentence.
In the English, `‹120›` stands before word 120. Words are runs of letters, apostrophes and hyphens; a dash parts two
words. Count on from the last mark.

## The standard: John's seven rules, as he ruled them

Every rule names the English word that gets the number.

**R1. Line start.** The number goes where the Greek line starts in the English: the earliest English word that renders
the line's first Greek words (its first three that have English; skip postpositives such as δέ, γάρ, μέν, οὖν, τε, δή,
ἄρα, ἄν), stepping back over up to three short function words ("with", "the", "for") that open the phrase.

**R2. No spillover skip.** When a line opens by finishing the previous sentence or clause, the number stays on those
opening words. It does not skip ahead to the new sentence. (R5 is the one exception.)

**R3. A column's first line** (405a1, 405b1 and so on). The number goes as far into the English sentence as the line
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

**R7. After the earlier line's English.** When the words after an R1 or R6 place are mostly English of earlier lines, up
to the sentence end or a later line's English, the number goes just after the last of them, so long as at least three
of the line's own words follow in that sentence.

Order: R5 if it applies; else R3 (a column's first line) or R4, with the fraction; else R1/R2, then R6, then R7.

## How to work

Go line by line and read. First find the English of the line before, the line, and the line after. Then apply the
rules. Do not space numbers evenly and do not guess from the count. Do not write a program to place them.

If you think the rules, followed as written, give a plainly bad place, still give the rules' word, and put your
better word and the reason in `objection`. If Smith is too free for the line's start to be fixed to within about three
words, set `free` to true and give your best word.

## What to write

A JSON list, one object a starred line, in order:

    {"n": "405a25", "i": 1334, "w": "it has the power", "rule": "R6", "why": "κινητικὸν εἶναι = the power to originate movement; clause opens with this line's words", "free": false, "objection": null}

`i` is the word's number and `w` the English from that word on (three to five words). `why` is one short clause.
`objection` is null or {"i": …, "w": "…", "why": "…"}. Then run the check named in your task until it prints OK. It
tests only that every line is there and that `i` and `w` agree, and lists places that run backwards for you to look at
again; a backwards place can be right.
