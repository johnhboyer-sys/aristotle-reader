# The outside check: the Bekker numbers read by models of other makers

Every reader in the audits so far belongs to one maker's models. This packet puts 340 numbers before Grok and Codex. John pastes `prompts/bekker-numbers.txt` into each and brings the answer files back.

- `read/`: the packet, 17 batches of 20. It holds no answer of ours. **Do not edit it by hand**: `draw.py` writes it.
- `prompts/bekker-numbers.txt`: the whole prompt. It links to the packet at a fixed commit.
- `draw.py`, `sources.json`, `dist.sha256`: the draw. Seed `outside-20261224`; each audit at a named commit; the live book files by their hashes.
- `score.py`: scores the answers against our place, by work and rule, against John, and against each other. `python3 -I score.py KEY.json grok=FILE codex=FILE [--list]`; it tests itself with `--selftest`.

**What is in it.** 300 settled numbers from 39 translations, half from those the first two readers agreed on, half once disputed; more from Peters's Ethics (24), De caelo, the Posterior Analytics and the Poetics (20 each). And 40 of the lines
John ruled on by tap, in the Organon, Peters, Ross and Smith's De anima. They are shuffled in and not marked.

**Left out.** Ostwald (in copyright), Rackham (gated here), and the six short works not settled yet (Virtues and Vices, Marvellous Things, Plants, Things Heard, Winds, MXG). Every number that waits on John: R3, R4 and R5 where a reader thinks another word better, and R6
places after a short opener. Lines in which a chapter opens, or whose English stands in another chapter.

**The key is not in the repo** until both have answered. To make it again: fetch the branches in `sources.json` and `claude/level-space`, put the live book files (`https://aristotle-data.johnhboyer.com/<Work>/book-NN.json`) in a folder as
`<Work>/book-NN.json`, check them with `sha256sum -c dist.sha256`, and run `python3 draw.py REPO DIST KEYDIR`. It is right if `read/` comes out unchanged and the key's sha256 is
`b651a708ae65c401afe321148d19e810cd414dc338678b8a24d7aa2525c25b67`. New numbers on the live site do not disturb it, since the draw reads only the text and the chapter openings.

**How to read the result.** An outside reader who differs is not thereby right. The figures to look at are the last column, where both differ from us and agree with each other, and how near each comes to John.
Nothing moves because of a finding until John or the rules have settled it.
