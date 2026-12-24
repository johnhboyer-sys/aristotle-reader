# The outside check: the Bekker numbers read by models of other makers

> **On hold, 2026-12-24: do not paste the prompt.** Rule 3 (column starts) has been dropped, so the prompt, the 30 or so column starts in the packet and their places in the key are out of date. The packet will be drawn again once the
> column starts have been placed anew and rules 4 and 5 are answered. Ostwald and Rackham's Ethics (1926) may go into that draw: `manifests/EN.yaml` gives Ostwald as public domain by non-renewal, and Rackham as the site's main English.

Every reader in the audits so far belongs to one maker's models. This packet puts 340 numbers before Grok and Codex. John pastes `prompts/bekker-numbers.txt` into each and brings the answer files back.

- `read/`: the packet, 17 batches of 20. It holds no answer of ours. **Do not edit it by hand**: `draw.py` writes it.
- `prompts/bekker-numbers.txt`: the whole prompt. It links to the packet at a fixed commit.
- `draw.py`, `sources.json`, `dist.sha256`: the draw. Seed `outside-20261224`; each audit at a named commit; the live book files by their hashes.
- `score.py`: scores the answers against our place, by work and rule, against John, and against each other. `python3 -I score.py KEY.json grok=FILE codex=FILE [--list]`; it tests itself with `--selftest`.

**What is in it.** 300 settled numbers from 39 translations, half from those the first two readers agreed on, half once disputed; more from Peters's Ethics (24), De caelo, the Posterior Analytics and the Poetics (20 each). And 40 of the lines
John ruled on by tap, in the Organon, Peters, Ross and Smith's De anima. They are shuffled in and not marked.

**Left out.** Ostwald (in copyright), Rackham (gated here), and the six short works not settled yet (Virtues and Vices, Marvellous Things, Plants, Things Heard, Winds, MXG). Every number that waits on John: R3, R4 and R5 where a reader thinks another word better, and R6
places after a short opener. Lines in which a chapter opens, or where the English divides the chapter elsewhere.

**The key is not in the repo** until both have answered. To make it again: fetch the branches in `sources.json` and `claude/level-space`, put the live book files (`https://aristotle-data.johnhboyer.com/<Work>/book-NN.json`) in a folder as
`<Work>/book-NN.json`, check them with `sha256sum -c dist.sha256`, and run `python3 draw.py REPO DIST KEYDIR`. It is right if `read/` comes out unchanged and the key's sha256 is
`f0346070e0b9a1145eaa95a25b68b0fc1bed458437e086917e718e0e8afae380`. New numbers on the live site do not disturb it, since the draw reads only the text and the chapter openings.

**Tried first** on one small reader, who answered all 340 of an earlier draw in 21 minutes. That was a test of the instructions and is no result. The passages that gave a place away or were cut short were mended, and the prompt's gaps filled, before this packet was made.

**How to read the result.** An outside reader who differs is not thereby right. The figures to look at are the last column, where both differ from us and agree with each other, and how near each comes to John.
Nothing moves because of a finding until John or the rules have settled it.
