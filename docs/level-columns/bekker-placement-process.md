# How the English Bekker numbers are placed

Each Greek line on the site carries its Bekker number (Cat 1a1, NE 1094a1, and so on), and the English beside it
carries the same numbers as small ticks. A reader who cites "1094a5" from the English needs that tick on the word
where line 5 of the Greek begins in the translation. This note says how we place those ticks, how John rules them,
and why the job is hard.

Scope so far: the ten translations with Opus word links: Cat and Int Edghill, APr Jenkinson, APo Mure, Top and SE
Owen, Poetics Butcher, and NE Peters, Ross, and Ostwald (Book I). The rules are in `bekker-tick-rules.md`. The record
of every ruling is in `HANDOFF-BEKKER-PLACEMENT.md` at the worktree root.

## A person rules every placement

No rule places a tick on the site until a person has ruled on it. The machine work proposes: Opus links the words,
and scripts turn the links into candidate spots, score them, and write the files. John, who reads the Greek, decides.
He rules by tapping on private review pages that show the Greek line, its neighbours, and the English, with the
candidate spots marked. His taps are saved as they are made and kept as the record.

That holds at every step:

- **Rules come from his taps.** Each rule was drawn from where he put ticks, and each was adopted only when he tapped
  Adopt on a page that showed its score against his taps and a card where it acts.
- **Rules are tested on lines he has not seen.** After each change, a spot-check page shows a sample of the ticks it
  moves, on lines he never ruled, and he marks each Right or Wrong.
- **His tap is final on the lines he ruled.** Where the rules put a tick somewhere else, the site follows his tap
  (`apply/taps.py`). Where the scripts disagree with one of his rulings, the disagreement goes back to him on a card,
  beside the reason, and he keeps his ruling or changes it; no script changes it.
- **His own rulings are checked too.** Where his rulings contradicted each other, a page put them side by side, and he
  settled them.
- **He can say why.** Cards he found hard came back with more context and a note box, and his notes shaped the tests
  that followed.

So far that is 276 card rulings (86 in round 3, 64 in the pilot, 80 on the first spot-check, 10 on the critique, 32 on
R7, and 4 with notes), plus the adoption of each rule. A score in this note means agreement with his taps; no machine
verdict counts as a ruling.

## Why it is hard

**Bekker lines are lines of print, not units of sense.** A line is wherever the 1831 Berlin edition's typesetter
broke it. It may open on the last word of the previous sentence, end inside a phrase, or hold a single word. Top
107b5 is λεγόμενον and nothing else. A tick has to mark where the line starts, even when the start falls inside an
English clause.

**Translators reorder the Greek.** English word order is not Greek word order, so a line's first words often turn up
after its other words, or ahead of English from the line before. In Cat 13b15 the Greek says Socrates' being well is
the contrary of his being ill, and Edghill swaps the pair: "'Socrates is ill' is the contrary of 'Socrates is well'".
Both halves of the pair are line 14, and the words for line 15 (ἐναντίον ἐστίν, "is the contrary of") fall between
them. No single word in the English splits the two lines cleanly,
and both choices cost about the same. John ruled "Both fine".

**Some words have no partner on the other side.** Greek particles (δέ, γάρ, μέν) and postpositives often have no
English word. English adds words the Greek leaves understood. In NE 1152b30 Ross writes "but not bad for a particular
person": "but not" is line 30 (δ' οὒ), "for a particular person" is the last word of line 29 (τινὶ), and "bad" is
carried over from φαῦλαι in line 29. Translators also add their own glosses in brackets, as in Owen's "(definition)".

**Some translators paraphrase.** The freer the translation, the less word-for-word structure there is to pin a tick
to. The Ethics translations (Peters, Ross, and Ostwald) hold most of the remaining misses. Of one Ostwald line John
wrote: "The English is so different".

**The word links are machine-made.** Opus linked each English word to the Greek words it translates. The links are
good but not perfect, and some lines have none; those lines keep their earlier tick. The rules only ever see the
links, so a wrong link moves a tick to the wrong place.

**A tick is stored as a phrase.** The site finds each tick by searching the translation for the words it starts on.
The phrase must occur exactly once, and the ticks in a column must rise in line order. When a new spot starts a
phrase the translation repeats, or would land out of order, that line falls back to the site's estimate between its
neighbours. Of the 700 ticks R7 moves, 8 fall back this way.

**Readers disagree, and so does one reader.** Where a line's first words come before the earlier line's English, John
first chose the line's first word on 15 lines and the spot after the earlier English on 13. A dedicated page settled
it (R7 below). Some lines stay a judgment call, and "Both fine" is a real answer.

## The process

Each round is a review page John rules by tap. Its taps are saved and scored, and a rule is kept only if it agrees
with more of his taps than it breaks, and he adopts it.

### 1. Round 3: where the methods disagree

86 cards, chosen where earlier placement methods put the tick in different places. Each card shows the Greek line
with its neighbours and the English with the candidate spots marked. John taps A or B, or taps Neither and then the
word where the line starts.

![Round 3 card: SE Owen 30, two candidate spots](process-img/1-round3.jpg)

### 2. Rules drawn from the taps, adopted by tap

From those taps we wrote rules R1 to R4, each with its score against his taps and an example card. He adopted each
one on this page.

![Rules page: R1 with the live tick, the rule's tick, and John's tap](process-img/2-rules-page.jpg)

### 3. Pilot in fresh chapters

64 ticks in ten whole chapters, one per translation, none from round 3, so the rules are tested on lines they were
not fitted to. Each card shows one tick: Right, or Wrong and tap the word.

![Pilot card: APo Mure 75a38](process-img/3-pilot.jpg)

### 4. Two more rules

The pilot's misses gave R5 and R6, adopted on 12-15. On all 132 taps, R1 to R6 land within two words on 106; the
site's current ticks manage 37.

![Rules 5 and 6 page: R6 on SE Owen 181b5](process-img/4-rules-5-6.jpg)

### 5. Apply, then spot-check

`apply/gen.py` turns the rules' words into the phrases the site stores, one file per translation, and
`apply/verify.py` checks each built tick sits on its phrase in line order. That was committed on 12-18. A spot-check
page then showed 80 ticks the rules had moved, on lines John had never tapped: 59 were right.

### 6. Critique of the rulings

At John's request, a page set his own rulings beside a suggested spot where his rulings seemed to contradict each
other or the Greek. He accepted 9 of the 10 suggestions.

![Critique card: Cat Edghill 3b5, his ruling and the suggestion](process-img/5-critique.jpg)

### 7. R7: first word, or after the earlier line's English

The critique suggested this rule. Tested on all his taps, it split them: 15 lines first word, 13 after. So 32
lines went on a page of their own. A is the line's first word; B
is just after the earlier line's English. The word after each mark is shaded so the choice is easy to see.

![R7 card: NE Ross 1172b5, A on "most", B on "but"](process-img/6-r7.jpg)

He chose B on 25, A on 6, and Both fine on 1. The A cards went on a second page with more context and a note box,
so he could say why.

![Why-A card with a note: NE Ross 1152b30](process-img/7-why-a.jpg)

His notes gave three rule ideas; each was tested and none beat plain R7. R7 was adopted on 12-21. With it, the rules
land within two words on 113 of the 132 earlier taps (from 100) and on 67 of the 80 spot-check taps (from 58).

### 8. Spot-check of R7

40 ticks R7 moves, four per translation, on lines John has not ruled. Waiting for his taps.

![R7 spot-check card: APr Jenkinson 57b35](process-img/8-r7-spotcheck.jpg)

## The rules

The current rules are R1 to R7 in `bekker-tick-rules.md`. The finished list goes here, and on the site, once the new
placements are built and in place.

## How the ticks are stored

| Translation | Where the ticks live |
|---|---|
| Cat, Int Edghill; APr Jenkinson; APo Mure | `sources/<dir>/anchors.yaml`, one phrase per Bekker line |
| Top, SE Owen; Poet Butcher; NE Peters | `sources/<dir>/anchors.yaml`, new; these used to be estimated between neighbours |
| NE Ross | `sources/ross/anchors.yaml`, laid over the gloss alignment |
| NE Ostwald | `sources/ostwald/bekker_corrections.json` (Book I) |

## Still to do

- John's taps on the R7 spot-check.
- Rebuild the eight works, one at a time, and run `verify.py` on each.
- Commit, PR, a full rebuild in CI compared with live, and one Codex review. Each step waits for John's yes, and the
  deploy for a separate yes.
- A page on the site that explains how the Bekker numbers are placed, with the finished rules.
- The other works (natural philosophy, Metaphysics, Politics, and Rhetoric) need their own word links and a pilot first.
