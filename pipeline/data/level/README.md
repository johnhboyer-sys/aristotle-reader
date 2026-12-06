# Level-column anchors

One file per book, `<Work>/book-NN.json`, copied into the built corpus by `stage7_emit.copy_level` and read by the
reader (`shared/lib/level-layout.ts`) to keep the Greek and English columns level as the page scrolls.

Each translation's anchors pair a Greek token (line anchor and token index) with an English word (chapter, word
index, and the word itself). The format is in the docstring of the generator, `emit_level.py`, on branch
`claude/word-hover-i3-score` at `docs/mockups/2026-11-18-word-hover/production/corpus/emit_level.py`.

Sources (2026-12-05), best first for each translation: Opus with Codex merged (Ethics Ostwald, the Organon), Opus
alone (Ethics Ross and Peters, Topics, SE, Poetics), and Claude Haiku 5.5 by the Message Batches API for every other
public translation. These are links for levelling only; none is shown to readers as a word link.
