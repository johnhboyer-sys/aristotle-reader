# Placing Bekker line numbers in the Nicomachean Ethics: the reader's brief

You are one of several readers working apart. You read the Greek and an English translation, and say, for each starred Greek line,
on which English word its line number goes. Work only from this brief, the examples file and your packet. This is a blind reading:
do not look at any other file, the repository, or the site for where the numbers stand now. Do not write a program to place them.

## The packet

For each chapter: every Greek line with its number, then the English. A star marks a line to place. After a starred line,
`[s 12/31]` says that its first word is number 12, counting from 0, of the 31 words of its Greek sentence. A Greek
sentence ends at `.` `·` `;` or `:`. `[s 0/31]` means the line opens a sentence.
In the English, `‹120›` stands before word 120 of the chapter. Words are runs of letters, apostrophes and hyphens; a dash parts two
words; figures are not words. Count on from the last mark.
Where a chapter begins in the middle of a line, that line shows only the words that belong to the chapter.

## The seven rules

Every rule names the English word that gets the number.

**R1. Line start.** The number goes where the Greek line starts in the English: the earliest English word that renders
the line's first Greek words (its first three that have English; skip postpositives such as δέ, γάρ, μέν, οὖν, τε, δή,
ἄρα, ἄν), stepping back over up to three short function words ("with", "the", "for") that open the phrase. Do not step back over a
conjunction or any word that clearly renders the line before.

**R2. No spillover skip.** When a line opens by finishing the previous sentence or clause, the number stays on those
opening words. It does not skip ahead to the new sentence. (R5 and R7 are the exceptions.)

**R3. A column's first line** (1094b1, 1095a1 and so on). The number goes as far into the English sentence as the line
break falls in the Greek sentence. With `[s k/n]`, and the English of that whole Greek sentence running from word A to word B, the
word is A + round(k/n × (B − A + 1)). Give that word even where R1 names another. **Then look at it: if it falls inside a phrase, or in
another line's English, and you see a better word, put that word in `objection`.** Those objections are used, so make them whenever
you would really choose another word for someone reading across from the Greek, and not for a word or two.

**R4. Opening words moved later.** When the English of the line's first words comes after most of the line's other
English, use the sentence fraction, as in R3. Be sure of it: a single small word that comes late does not make the line reordered.

**R5. A short sentence ending pulled back.** When a line opens with at most four words (postpositives not counted) that
close the previous sentence (at any of those stops), and at least 8 words of the previous line's English still stand between
the R1 place and the English of the line's next sentence: with one or two such words, the number goes to the English of the next clause
(the first Greek word after the sentence end); with three or four, to the sentence fraction.

**R6. Clause start.** When the English clause that holds the place opens with words that render the same Greek line, and
most of the words before the place in that clause are that line's, the number moves back to the clause start (at most
15 words). A clause starts after any punctuation mark.

**R7. After the earlier line's English.** When the words after an R1, R2 or R6 place are mostly English of earlier lines, up
to the sentence end or a later line's English, the number goes just after the last of them, so long as at least three
of the line's own words follow in that sentence. **Test it every time you land on an R1, R2 or R6 place.** Two points on how it is read:

1. *Mostly* is measured from the place up to **the last earlier word**, and no further. The line's own words after that last
   earlier word do not count against the move. They are what the number moves to.
2. *That sentence* is the sentence the number would then **stand in**. If the last earlier word closes a sentence or a clause, the
   sentence that begins right after it counts.

Look for earlier words only until the first sentence end (`.` `;` `:` `?` `!` or a dash) or the first word that renders a later line.
**Count it, every time.** From the place up to and including that last earlier word: *earlier* words render the Greek of an earlier line; *own* words render
this line's Greek (or both lines'). An article, "of", "to", "in" or a helping verb belongs with the word it goes with. A word the translator supplies, with no Greek
behind it, counts for neither. More earlier than own: the number moves (if three own words follow). A tie, or fewer: it stays. A line that opens by closing the last
sentence is where this is most often missed. Where the count is within one, give it in `why`, as "own 2, earlier 3: moves".
The examples file shows R7 decided on real lines. Read it before you start.

Order: R5 if it applies; else R3 (a column's first line) or R4, with the fraction; else R1/R2, then R6, then R7.

## How to work

Go line by line and read. First find the English of the line before, the line, and the line after. Then apply the
rules. Do not space numbers evenly and do not guess from the count.

If the rules, followed as written, give a plainly bad place, still give the rules' word, and put your better word and the reason in
`objection`. If the translation is too free for the line's start to be fixed to within about three words, or the line has no English at all,
set `free` to true, give your best word, and say why. Do not force it.

## What to write

A JSON list, one object a starred line, in the order of the packet:

    {"n": "1094a5", "i": 64, "w": "three to five words", "rule": "R1", "why": "one short clause", "free": false, "objection": null}

`i` is the word's number and `w` the English from that word on. `objection` is null or {"i": …, "w": "…", "why": "…"}. Then run the
check named in your task until it prints OK. It tests only that every line is there and that `i` and `w` agree, and lists places that
run backwards for you to look at again; a backwards place can be right.
