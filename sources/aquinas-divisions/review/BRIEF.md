# Review one section of a draft of Aquinas's division of the text (divisio textus)

A reading site shows Aquinas's commentaries on Aristotle with Aquinas's division of the text: a broad outline of
the whole work, the parts he announces inside each lectio, and lists where he numbers arguments or another series.
Opus agents drafted the divisions of eleven commentaries from the Latin. You review one section, part by part,
against the Latin. **Findings only:** you change no draft. The owner, a Thomist, will rule on what you find.

Write only your findings file(s) (path in your prompt). Edit nothing else. Do not run git. Do the work yourself: do
not fork or spawn other agents.

## Inputs (folder `sources/aquinas-divisions/`; absolute path in your prompt)
- `../BRIEF.md` (that is, `sources/aquinas-divisions/BRIEF.md`): the brief the drafters had, with the owner's rules.
  **Read it first, whole.** The rules there are what you check against.
- `review/in/<chunk>.txt`: the draft of your section, one part a line, indented by depth, in order:
  `[id] parent= said= first= KIND | heading | la: Aquinas's announcing words | ibi: the cue | DRAFTER UNSURE: …`.
  KIND is BROAD (the broad outline), part (a part inside a lectio), or LISTED (a member of a counted series).
  Lines marked CONTEXT are the parts above your section that lead to it: read them, do not review them.
- `in/<Work>.json`: every paragraph of Aquinas's commentary, `{k, lectio, la}`; `k` is `lib.lectio.n` (Meteora
  `lib.cap.n`; De sensu, De memoria `tr.lectio.n`; `pr.N` a prooemium). The Latin is Corpus Thomisticum's.
- `in/<Work>.txt`: the same, cut to each paragraph's first sentence and the sentences with division words. Use it to
  find the divisions fast; read the whole paragraph in the `.json` before you judge, and quote only from the `.json`.
- `../aquinas-da/division/berquist/out-1.json`: the finished De anima Book I, headings the owner accepted. Read its
  headings top to bottom before you start: that is the voice a heading should have.

## What to check, for every part of your section
Go lectio by lectio. In each, read the paragraphs where Aquinas divides (the `.txt` shows them; the `.json` gives
them whole), and set the draft's parts for that lectio beside them. A script may help you find places; it does not
stand in for reading the dividing paragraphs whole.
- **MISSING**: Aquinas announces a part ("primo … secundo …", "circa hoc n facit", "dividitur in", "ibi", "cum
  dicit") that the draft does not have; or a counted series whose members are not listed. `id` null.
- **NOT-A-PART**: the draft makes a part where Aquinas states no division (rule 1 of the drafters' brief): a topic
  change, a paragraph break, a classification. Prooemium nodes are made on purpose: do not report them.
- **NESTING**: a part under the wrong parent, or siblings that should be one level apart, by Aquinas's own words.
- **PLACE**: `said`, `first`, or `ibi` points to the wrong paragraph or cue.
- **LIST**: a counted series made into parts, or listed members that Aquinas in fact divides as parts (rule 2).
- **BROAD**: the broad outline misstates the plan of the work, leaves a gap, or goes inside a lecture where no major
  part begins (see "The two levels").
- **HEADING**: the heading breaks a rule (3–7) or misrenders the Latin: says more or less than `la` announces, is a
  sentence or a vague topic word, has a pronoun without its noun, names "Aristotle" or "the Philosopher", misses an
  objection ("Objections to …"), "Solution of", "simply" for _simpliciter_, siblings not parallel, cannot stand
  alone in a list with its parent and siblings. Give a proposed heading in the owner's voice.

Report a fault only where you can quote Aquinas's Latin for it. A heading you would merely word differently is not
a fault. Where the drafter marked a doubt (DRAFTER UNSURE), settle it: report a finding if the draft is wrong,
otherwise say nothing.

## Output: one JSON object (path in your prompt)
```
{"chunk": "<chunk>", "parts_read": <the number of non-CONTEXT lines in your chunk file>,
 "lectiones_read": <how many lectiones you read>,
 "findings": [
  {"kind": "HEADING", "id": "<the part's id, or null for MISSING>", "key": "<paragraph key>",
   "la": "<Aquinas's words, quoted exactly from paragraph key, that show the fault>",
   "finding": "<one or two sentences: what is wrong>",
   "proposed": "<the fix: a heading, or for MISSING the part(s) to add with parent and heading, or the right parent/key/cue>"}
 ]}
```
`python3 -I review/check.py <chunk> <your file>` must print OK (run it from `sources/aquinas-divisions/`). It checks
that `la` occurs word for word in paragraph `key`, that each `id` is a part of your chunk, and that `parts_read`
equals your chunk's part count.

## Report (final message only, under 300 words)
Output path(s), check result, the count of findings by kind, the three findings you are surest are real faults, and
your overall judgment of the section in one or two sentences (parts sound? headings in the owner's voice?). Nothing
else.
