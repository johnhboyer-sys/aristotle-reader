# Brief: one list of questions for the whole De anima

Your side's readers recorded the work in six stretches: `out/B-CC.json` (passages) and `out/questions-1a.json` to `out/questions-3b.json` (questions as each stretch saw them, with `also_answers` where a stretch seemed to settle an earlier question). None of them could see past their own chapters. You make the one list for the whole work: `out/questions-all.json`.

BRIEF.md holds the rules for quotations, plain English, and honest reading; they all apply. Work only in this folder. Do not open sibling folders, the repository, or the web, and do not lean on what you remember of commentators.

Read the whole Greek text in `text/`, start to end, with your side's questions beside you. Then:

1. **Join.** The same question raised in two places is one entry with two `raised`. Join only if it is the same question. "Does the soul have parts?" and "which parts are different by nature?" are two.
2. **Find the answers across the books.** For every question, and above all those of Book I chapter 1, look through all three books for the lines that decide it. Go to the text; do not trust memory for where an answer is. An answer must decide the question asked. A passage that only treats the same topic is not an answer: leave it out, or name it in `why` as not deciding. If what he says later bears on the question but he never says he is now answering it, give it as an answer with `part: "part"` or `"leans"` and say so in `why`.
3. **Judge the status for the whole work**: `answered` · `answered in part` · `left open` (raised, never decided) · `put off` (sent by his own words to another work or place, and not decided here; give the words). Do not round up. Some questions get no answer in this work, and saying so is worth more than a weak answer.
4. **Views**: whose views he weighs on this question, anywhere in the work, with his reply. The five or six that matter most, if there are many.
5. **Miss nothing.** Add questions the stretches missed. An entry that was only a step in an argument, no real question, is dropped; list it in `dropped.json` as `{"q":"...","line":"...","why":"..."}`. A question thrown at an opponent as an objection stays, with `how: "against an opponent"`, if it stands as a difficulty of its own; several fired at one opponent on one point may be joined in one entry.
6. A point he sets out to prove in the negative ("that there is no sense besides the five, one may be convinced from this") counts as a question he takes up: `how: "sets as a task"`, and say in `other` that he does not ask it outright.

Entry, in the order in which the questions are first raised:

```
{
 "q": "...",                 one plain question a student can understand, without technical words where possible
 "raised": [...], "views": [...], "answers": [...],         as in BRIEF.md
 "status": "...", "why": "...", "sure": "...", "other": "",
 "open_words": "",           if the answer turns on words that fair readers can take in more than one way: which words, and which ways
 "from": [["1a",3],["2b",5]]          the stretch files and entry numbers (from 1) this came from; [] if you added it
}
```

`answers` in the order of the text. Quote the words that decide. Check with `python3 -I check.py out/questions-all.json`. Every entry of the six files must be in some `from` or in `dropped.json`; make sure by a small script.

Then go through your list once more, taking each `answers` entry on its own: open the lines, read five lines before and after, and ask whether they decide the question as worded. Mend what fails.

Finish with a report of under 300 words: how many entries, how many of each status, the five answers you trust least and why, and which questions of Book I chapter 1 he never answers.
