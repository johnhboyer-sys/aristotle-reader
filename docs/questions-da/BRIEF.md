# Brief for a reader of the De anima

You read Aristotle's De anima passage by passage and keep a record of what each passage does. You are one of two readers. The other works alone too, and the two records will be compared, so do your own reading.

Look only in the folder you were given. Do not open the repository, other branches, a commentary, or the web. Do not lean on what you remember of commentators: if a thought comes from a commentator and not from the words in front of you, leave it out.

## The text

`text/B-CC.txt`, one file a chapter. Each line: line id, tab, Greek (Ross), tab, J. A. Smith's English for that line. Work from the Greek. Smith is a help, and sometimes adds or decides things the Greek leaves open; where he does, follow the Greek. A line id with a letter (416b25a) is a line the edition prints a second time under one number.

## The danger

A reading that sounds right and isn't. Say what the words say. If the words are open, write that they are open. If you find yourself filling a gap in an argument, put it in `follows`, not in `claim`. Read a hard passage twice before writing.

What goes wrong most:
1. Giving Aristotle a view he only reports, supposes ("if..."), or argues against. Fill in `voice` with care.
2. Calling a question answered because the topic comes back. An answer has to decide the question asked.
3. Filling in a well-known doctrine at a place where the text does not state it.
4. Taking a decision from Smith's English that the Greek does not make (430a5 "must be examined" becomes "we must later consider"; 429b9 "through itself" becomes "think itself").
5. Widening "all" or narrowing it. If he says "all the affections" and every example is an emotion, say both.

## The size of a passage

One passage = one move: the stretch of text that does one thing on one question. Start a new passage when the question changes, or when what is being done changes (from reporting a view to objecting to it; from raising a puzzle to answering it), or when a new thinker's view or a new separate argument for the point begins. Do not cut inside a sentence unless its halves do different things. Examples and reasons stay with the claim they serve. Most passages run 3 to 12 lines. Under 2 lines or over 15, think again, and keep it only if the sense demands it.

Every line of the chapter must be covered, in order. If a passage ends and the next begins on the same line, both name that line.

## The record: `out/B-CC.json`, a list of passages

```
{
 "from": "402a1", "to": "402a4",
 "starts": "Τῶν καλῶν καὶ",             first Greek words, as printed on line `from`
 "does": "argues",                       one of the kinds below; what the passage mainly does
 "also": [],                             other kinds, only if really there
 "question": "...",                      the question the passage bears on, as a plain question
 "claim": "...",                         what the passage says, one or two plain sentences
 "voice": "own",                         see below
 "rests_on": [{"line":"402a1","gr":"..."}],      the words the claim rests on, at least one
 "reasons": [{"why":"...","line":"402a2","gr":"..."}],   the reasons the text gives; [] if none
 "follows": "",                          what you infer but he does not say; mostly empty
 "points": [{"to":"ahead","where":"","line":"402a4","gr":"..."}],   only where he himself points to another place
 "concepts": [{"c":"knowledge","term":"εἴδησις","group":1,"line":"402a1","gr":"..."}],
 "views": [{"who":"Democritus","said":"...","line":"...","gr":"...","taken":"rejected"}],
 "sure": "high",                         high | medium | low: how sure you are of claim, voice and does together
 "doubt": "",                            needed if not high: what makes it uncertain
 "other": ""                             another fair reading of the words, if there is one
}
```

`does`: `raises a question` · `reports a view` · `objects` · `argues` · `defines` · `draws a distinction` · `answers` · `sums up` · `digresses` · `states` (describes or asserts with no reason given) · `sets the plan` (says what will be treated, or how).

`voice`: `own` (he asserts it) · `asks` (he leaves it as a question or puzzle) · `reported` (someone else's view) · `supposed` (under an "if", or for argument) · `tentative` (he marks it himself with ἴσως, δοκεῖ, ἔοικε, and the like, and does not settle it).

One passage has one voice: that of its main claim. If part of it has another voice, say so inside the claim ("he supposes...", "they say..."). A conclusion drawn from a premise he goes on to build on is `own`, even if the premise opens with "if". A conditional whose condition he leaves unsettled is `supposed`. δοκεῖ or ἔοικε followed by a reason he gives as his own is `own`, with `doubt` if it matters.

Where he takes up someone's view and corrects it, `does` is `reports a view`, and `taken` says how far he goes along. A type of inquirer he sets up (the dialectician, the natural scientist) goes in `views` too.

Where one passage runs through several questions, `question` names the main one, or the one that holds them together; each gets its own entry in the questions file.

`points`: only where he himself refers to another place or work, or promises something ("as was said before", "this must be discussed later"). `to`: `back` · `ahead` · `other work`. `where`: the lines, if you can find them in the text you have; else empty.

`concepts`, one to five. Use the names in `CONCEPTS.txt` where one fits, and add your own where none does. `c` is a short plain English name; use the same name for the same thing every time. `term` is the Greek word (dictionary form). `group`:
1. the passage is directly about it;
2. it is discussed, but in service of something else;
3. the passage is about a nearby problem;
4. it is used as a principle without discussion.
Not every word that occurs: only what a person studying that concept would want to be sent here for.

`views`: only where someone's view is reported, named or not ("some people", "the many"). `taken`: `accepted` · `accepted in part` · `rejected` · `not judged here`.

## Questions: `out/questions-NAME.json` (NAME as told), a list for all the chapters you were given

One entry for each question, puzzle or task Aristotle raises in the chapters you were given. He raises one when he asks outright (πότερον, τί, διὰ τί, εἰ, πῶς), when he says there is a puzzle (ἀπορία, ἀπορεῖν) or that something must be examined or settled (σκεπτέον, ζητεῖν, λεκτέον, διορίσαι) or when he works through an opposing case as a problem. A question he throws at an opponent as an objection is listed with `how: "against an opponent"`. An alternative or an "if" that he leaves unsettled, and on which something he is asking about hangs, is listed with `how: "left standing"` ("if thinking is a kind of imagination, or not without imagination..."). Do not list an "if" that is only a step in an argument. A question only you would ask, that he does not raise, is not listed. Two questions joined in one sentence are two entries if they could be answered separately.

```
{
 "q": "Does the soul have parts, or not?",
 "raised": [{"from":"402b1","to":"402b1","line":"402b1","gr":"...","how":"asks"}],
 "views": [{"who":"...","said":"...","from":"...","to":"...","line":"...","gr":"...","reply":"what Aristotle says of it, or empty","reply_line":"","reply_gr":""}],
 "answers": [{"from":"...","to":"...","line":"...","gr":"...","says":"...","part":"whole"}],
 "status": "answered",
 "why": "one sentence: what is settled, and what is not",
 "sure": "high",
 "other": ""
}
```

`how`: `asks` · `puzzle` · `sets as a task` · `against an opponent` · `left standing`. `part`: `whole` · `part` · `leans` (he inclines to it without settling).
`status`, as far as your chapters go: `answered` · `answered in part` · `open here` · `put off` (only where the Greek itself says it belongs later or elsewhere; "this must be examined" alone is `open here`, whatever Smith adds).
An answer must decide the question that was asked. Name what it leaves undecided in `why`. An answer he puts as a question of his own ("or rather the one who...?") is an answer; mark it `leans` unless he goes on to build on it. If an answer comes piece by piece, give each piece as a `part`, and call the question answered only if the pieces together decide it. A chapter that sets out to treat something ("next we must speak of sound") raises a question only if it says what about it is to be found out; then list that. A question raised in your chapters may be answered outside them, or yours may answer one raised before: do not guess about chapters you were not given, but add `"also_answers"` as a last entry in the file if you see your chapters settling something that sounds like an earlier question: `{"also_answers":[{"q":"...","from":"...","to":"...","line":"...","gr":"...","says":"..."}]}`.

## Quotations

Every `gr` is copied exactly from the Greek of the text, 2 to 12 words together, beginning on the `line` named. It may run on to the next line. No dots, no joining of separate phrases, no changed endings. Quote the words that carry the claim, not the words beside them. If you cannot find words that carry it, the claim is wrong or belongs in `follows`.

## Check

`python3 -I check.py <file>...` until it reports no errors. Then read your record through once against the Greek, looking for the three faults above, and mend it. The script finds bad quotations. It does not find bad readings; only you can.

Write plain English. No jargon where a plain word does. No em dashes.
