# Compare view (r4/B/index.html): URL parameters

All parameters go in the hash, as `key=value` pairs joined with `&`. Every one is optional. Ids are the `id` values in data/commentary.json.

## Opening from D

A Compare link only needs the note the reader is on:

`../B/index.html#by=philoponus&note=phil-1`

- `note=<noteId>`: the note the reader came from. It sets the passage, marks the note "You came from this note", opens its commentator, and names it in the back link. Example: `note=phil-1`. `from=<noteId>` is accepted as the same thing.
- `by=<commentatorId>`: the commentator of that note. Without `note`, the page opens on his first note. Example: `by=simplicius`.

## Kept by the page itself (D can pass them too)

- `p=<1–4>`: the passage, numbered in order (Aristotle's sentences). Example: `p=2`.
- `l=<Bekker line>`: the line picked for "Who comments on". Example: `l=402a5`.
- `c=<ids>`: the chosen commentators, comma-separated. Example: `c=themistius,philoponus,simplicius`.
- `order=<ids>`: their order. Example: `order=philoponus,simplicius,themistius,aquinas`.
- `open=<ids>`: the commentators open as columns on desktop. Example: `open=philoponus,simplicius`.
- `ar=gr|both|en`: Aristotle's text. Example: `ar=both`.
- `cm=orig|both|en`: the commentaries (orig is Greek or Latin). Example: `cm=both`.
- `len=full|short`: long notes in full or as first lines. Example: `len=full`.
- `cur=<noteId>`: the note marked as current. Example: `cur=simp-2`.
- `side=<commentatorId>` (wide screens): a commentator brought in as a column by his bar, in place of the last column other than the one you came from. Example: `side=aquinas`.

## Back to D

The back link and every "Open in the book view" link go to:

`../D/index.html#by=<commentatorId>&note=<noteId>`, for example `../D/index.html#by=philoponus&note=phil-1`.
