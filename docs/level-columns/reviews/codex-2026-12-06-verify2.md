## Verification of `7887da6b9d`

1. **Yes.** Setup measures the wrappers before observing them, so the first size report can detect a figure that grew after setup.
2. **Yes.** The reader body reports the height increase when a late sidenote makes its row taller, even if both text wrappers stay the same size.
3. **Yes.** A lead switch runs `setupColumns`, which cancels the pending content timer before measuring again.
4. **Partly.** Clearing stale rows compensates for their immediate expansion, but a view change can still hide or replace the mark before the new layout settles.
5. **Yes.** Wheel and touch record the takeover time before asking for a rebuild, so applicable levelling waits for a pause.
6. **Partly.** `:focus-visible` blocks ordinary mouse focus, but a browser set to always show focus can still reveal the control before the click.
7. **Partly.** The old handler comes off, but its queued `transitioncancel` event can still reach the new handler and cut the replacement glide short.

## Defects introduced by the fixes

1. **Space cancels the pin it just started.** Focus a Greek word and press Space to open the word panel. The word handler prevents page scrolling and starts the pin, then the same key event reaches `window` and cancels it. The passage can shift as the panel opens. Fix: ignore prevented keydowns and Space used to activate controls. [Reader.svelte:454](/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns/shared/components/Reader.svelte:454)
2. **Clearing stale rows can cut a fling short.** With the Level columns checkbox focused, fling-scroll the text and toggle the checkbox while the page is still moving. If earlier rows expand, the stale clear calls an instant `scrollBy` before the idle check and can stop the fling. Fix: clear stale styles at once, but skip the scroll correction while the reader is scrolling or a panel pin or citation jump owns the scroll. [Reader.svelte:573](/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns/shared/components/Reader.svelte:573)
3. **Content growth and a viewport resize can queue two rebuilds.** Let a late figure queue a content rebuild, then resize only the viewport height before the timer fires. The first setup measures both changes, but the separate resize timer still runs a second full setup. Fix: coalesce both requests in one timer and cancel it when setup takes fresh measurements. [Reader.svelte:486](/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns/shared/components/Reader.svelte:486), [Reader.svelte:563](/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-columns/shared/components/Reader.svelte:563)

Codex session ID: 01a24a41-fbf1-7ab2-be97-b0debfbe01f4
Resume in Codex: codex resume 01a24a41-fbf1-7ab2-be97-b0debfbe01f4
