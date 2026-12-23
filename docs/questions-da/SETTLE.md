# Brief: settle the two readers' lists into one

Two readers, A and B, each made a list of Aristotle's questions in the whole De anima, without seeing each other. `sheet-N.json` holds your share: `pairs` (the same question in both lists) and `single` (in one list only). You make the final entries, going back to the Greek in `text/` for every one. You are not averaging. Where they differ, the Greek decides; where they agree, they may both be wrong (both are the same model), so test the agreement too.

BRIEF.md's rules for reading, quotation and plain English hold. Smith's English is a help and no authority. No web, no commentary, no scholarship from memory, no other folder.

For each item:
- Open the lines where it is raised and every line given as an answer, with some lines around them. Ask: does this decide the question as worded? Drop answers that only touch the topic. Look yourself for a deciding passage both missed.
- A `single` is kept if he really raises it (or works through it as a problem). If it is the same as another entry in the sheets, or only one side or one step of it, fold it in: put it in `folded.json` as `{"from":["a",26],"into":"id or question","why":"..."}`. Every number of your sheet must end in an entry or in `folded.json`.
- Two entries that a reader would find to be the same question asked twice become one with two places in `raised`.
- Status is not rounded up. When you hesitate between two, take the lower one and say why.

`final-N.json`, a list in the order first raised:

```
{
 "id": "soul-parts",                     short, lower case, hyphens, unique
 "q": "Does the soul have parts?",       at most 22 words; a student who has never read the work understands it on its own
 "main": true,                           true for the questions a reader of this work would come for; about one in four
 "theme": "...",                         one of the themes below
 "short": "...",                         the upshot in one or two plain sentences, at most 40 words. If he gives no answer, say so first
 "raised": [{"from":"","to":"","line":"","gr":"","en":"","how":""}],
 "views": [{"who":"","said":"","from":"","to":"","line":"","gr":"","en":"","reply":"","reply_line":"","reply_gr":""}],
 "answers": [{"from":"","to":"","line":"","gr":"","en":"","says":"","part":"whole|part|leans"}],
 "status": "answered | answered in part | left open | put off",
 "undecided": "",                        what remains unsettled, in one sentence; "" if nothing
 "open_words": "",                       where fair readers can take the words in more than one way: which words, which ways, plainly
 "sure": "high|medium|low",
 "a": 7, "b": 7,                         entry numbers from the sheet, null if that reader lacks it; a list if several were joined
 "differed": ""                          if the readers differed on status, on an answer place, or on listing it: what, and which words settled it. "" if they agreed
}
```

`en`: Smith's words for the same phrase, 3 to 25 words, copied exactly from the English column (it may run over lines, and should begin on `line` or the line before or after). If Smith says something the Greek does not, or leaves it out, write your own close rendering and add `"en_ours": true`. In quoting a Greek question, take enough words that the quotation can be read alone; up to 16 words are allowed here.

`from`/`to`: the lines a person should read, at most about 15 lines, starting where the sense starts.
`says`: at most 30 words. `views`: at most five, the ones he does most with.
Say "Aristotle" or "he" only for what he says. What you infer from it is marked ("this suggests").

Themes: `How to study the soul` · `What the soul is` · `Soul and body` · `Parts and powers` · `Does the soul move?` · `Is the soul made of elements?` · `Food and growth` · `Perceiving` · `The five senses` · `Imagination` · `Mind` · `What moves animals`.

Check: `python3 -I check.py final-N.json`. Then read your entries through once as a student would, and once as a hostile scholar would, and mend.

Report in under 250 words: how many entries and of which status; how many differences you settled for A, for B, or for neither; any case where both agreed and you overruled them; the five entries you trust least.
