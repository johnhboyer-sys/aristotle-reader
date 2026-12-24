# Outside review: paste this to the outside reviewer

Review the word-links feature of the Aristotle Reader for bugs. Repository `johnhboyer-sys/aristotle-reader`, branch
`claude/word-hover-site`, compared with `main`: `git fetch origin && git diff origin/main...origin/claude/word-hover-site`.
Read only. Do not push, open a pull request, or deploy. Read `CLAUDE.md` and `HANDOFF-WORDHOVER-SITE.md` first.

What it does: in the Nicomachean Ethics in Ostwald, a switch in the Aa panel (off by default) lights the English words that
render a Greek word, and the reverse. `pipeline/aristotle_pipeline/word_links.py` turns frozen alignments
(`pipeline/data/word-links/EN/ostwald.json`) into one file per book. `shared/lib/word-links.ts` finds those words on the page.
`shared/components/Reader.svelte` handles pointing, tapping, the dictionary, the arrow and the note at Aa.

Look hardest at these:

1. **A wrong word lit.** Can the converter or the reader ever light a word the alignment did not name: after the English is
   corrected, when a word is repeated, when Bekker numbers or column starts move, in a word that a Bekker number, a footnote,
   an italic or a search mark divides, or in chapters joined into one group (VI.1-2)? Both sides count words with
   `[A-Za-z’'-]+`. Find text where the pipeline's count and `wrapWords` disagree.
2. **The gates.** `verify()` should fail for a shifted file, a Greek word not in the book, a wrong word count, and an empty
   file. Can it pass a bad file? Does it depend on the code it checks?
3. **The switch off, or another translation or work.** The page must behave exactly as on `main`. Find any path where it does
   not: extra fetches, changed markup, changed click, copy, focus or scroll behaviour.
4. **Taps and clicks.** With links on, the first tap on a Greek word lights it and the second opens the dictionary; Escape,
   empty space and closing the dictionary release it. Check races: the file arriving late, switching translation or view
   while a word is held, Previous and Next word, footnotes, text selection, keyboard use, a file that fails to load.
5. **Level columns, continuous-prose Greek, Compare, print, and copying with a citation**, each with links on.
6. **Accessibility:** tap targets of 40px or more, no type made smaller, screen-reader output, reduced motion, dark mode.
7. **`app/src/pages/word-links.astro`:** does any sentence claim more than the handoff supports?

Known and left alone: the page prints the next chapter's opening twice at NE VI.12 and VIII.5 (the fault is on `main`; the
reader allows for it).

Report each finding with file and line, a concrete input that shows it, what happens, and how serious it is. Say what you
checked and found sound. Say plainly if you could not run something.
