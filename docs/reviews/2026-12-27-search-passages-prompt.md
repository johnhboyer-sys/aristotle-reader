# Outside review: the passage beside a search hit

Copy everything below the line into Codex, in a checkout of `johnhboyer-sys/aristotle-reader`.

---

Review the branch `claude/search-english-by-word-matches` against `origin/main`. Read only: change nothing, push nothing.

    git fetch origin && git diff origin/main...origin/claude/search-english-by-word-matches

**What it does.** A search result shows English beside a Greek hit, and Greek beside an English one. The place used to be read by lines
between two Bekker numbers. It is now read by words (`shared/lib/level-window.ts`; `cutWords`, `cutEnglish`, `pairGreekBoth` in
`shared/lib/paired-hit.ts`; `buildGroups` in `shared/components/Search.svelte`). Figures, method and what got worse:
`docs/search-counting/english-beside/README.md`.

**What must hold.**
1. Counts, the order of results, references, links, the hit's own text and its marks are the same as on main. Only the passage in the other language changes.
2. No word of that passage is marked as the match, and nothing tells a reader which word renders which.
3. Nothing more is downloaded, but the level-column file of the *Isagoge* (`PAIRED_WORKS`). A missing or broken file must not stop the search.
4. Where the new way has no answer (null) the old one runs as it did: lines a translator moves, columns whose lines are out of order, books cut by speakers' turns.
5. An empty passage must never replace one that had text.

**Look hardest at**
- `levelPlaces`: chapters that open in the middle of a line, share a line, or begin in one column and go on in the next; lettered lines (6a, 6b); a column's first and last lines; the first and last chapters of a book.
- Where characters of a piece are turned into characters of a chapter (`base`, trimmed spaces, footnote and section marks removed by `plainEnglish`).
- `englishWords` against the word places the index gives (`levelLine`'s `wordPos`), for translations in several pieces.
- Hits joined into one row, phrases and proximity windows: `toks` from first to last, a window that runs on into the next section, two chapters in one row.
- `cutWords`: the 80-word limit, very short texts, and `from` past `to`.
- `pairGreekBoth` with lettered lines and in columns printed out of order.
- The merge with the December release (`printedAt`, moved lines) in `buildGroups`.
- Whether the tests would fail if the code were wrong. Try breaking a few lines and running them.

**Known, so not findings:** three Physics columns that print a line number twice (205a, 226b, 227a) are being mended on `claude/release-loose-ends`.
The losses in `worse-english.tsv` and `worse-greek.tsv` are measured and accepted, unless you see a safe way to avoid a kind of them.

**Run**
    cd shared && npm ci && npm test && npm run check
    cd ../app && npm ci && npm test

**Answer with** each finding most serious first: the file and line, a search or an input that shows it, what happens, what should happen. Say what you ran, and what you could not check. If you find nothing in a part, say so.
Quote no translation at length: the repository is public.
