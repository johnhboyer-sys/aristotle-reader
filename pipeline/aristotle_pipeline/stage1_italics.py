"""The print's italics for a primary archive translation, kept beside the text.

sources/<dir>/italics.yaml lists them as {book, chapter, offset, at}: `at` is our
own words with the italic ones between stars, `offset` is where they begin in the
chapter's prose. The stars are never in the text, so search, copying and the
word-level data read the same words as before; the built chunk gets
`italics: [[start, end], …]` and the reader draws them.
"""

from __future__ import annotations

import yaml

from .config import SOURCES_DIR


def load(cfg: dict, prose: dict[tuple[int, int], str]) -> dict[tuple[int, int], list[tuple[int, int]]]:
    """{(book, chapter): [(start, end), …]} in the chapter's prose. An entry whose
    words are not at its offset stops the build: a source edit has moved them."""
    path = SOURCES_DIR / cfg["dir"] / "italics.yaml" if cfg.get("dir") else None
    if not path or not path.exists():
        return {}
    entries = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    if not entries:
        raise ValueError(f"{cfg['dir']}/italics.yaml: no entries")
    out: dict[tuple[int, int], list[tuple[int, int]]] = {}
    bad = []
    for e in entries:
        key, off = (e["book"], e["chapter"]), e["offset"]
        parts = str(e["at"]).split("*")
        words = "".join(parts)
        if len(parts) != 3 or not parts[1].strip() or off < 0 or prose.get(key, "")[off:off + len(words)] != words:
            bad.append(f"{key}@{off}")
            continue
        start = off + len(parts[0])
        out.setdefault(key, []).append((start, start + len(parts[1])))
    for key, spans in out.items():
        spans.sort()
        bad += [f"{key}@{b[0]} overlaps" for a, b in zip(spans, spans[1:]) if b[0] < a[1]]
    if bad:
        raise ValueError(f"{cfg['dir']}/italics.yaml: words not at offset: {bad[:8]}")
    return out


def attach(english: dict, cfg: dict, prose: dict[tuple[int, int], str]) -> None:
    """Give each chunk its own italics. A chunk's text is slices of the chapters'
    prose in order, a new chapter opening at each `section` marker."""
    spans = load(cfg, prose)
    if not spans:
        return
    left = {(key, s) for key, ss in spans.items() for s in ss}
    current: tuple[int, int] | None = None
    read_to: dict[tuple[int, int], int] = {}
    for c in english["chunks"]:
        cuts = [(m["offset"], (c["book"], int(m["n"]))) for m in c["markers"] if m["kind"] == "section"]
        slices = ([(0, current)] if current and (not cuts or cuts[0][0] > 0) else []) + cuts
        found = []
        for (a, key), b in zip(slices, [s[0] for s in slices[1:]] + [len(c["text"])]):
            current = key
            body = c["text"][a:b].strip()
            if not body:
                continue
            base = c["text"].index(body, a)
            at = prose[key].index(body, read_to.get(key, 0))
            read_to[key] = at + len(body)
            for s in spans.get(key, []):
                if at <= s[0] and s[1] <= at + len(body):
                    found.append([base + s[0] - at, base + s[1] - at])
                    left.discard((key, s))
        if found:
            c["italics"] = found
    if left:
        raise ValueError(f"{cfg['dir']}/italics.yaml: {len(left)} in no chunk, or across a column break: {sorted(left)[:4]}")
    print(f"  {cfg['dir']}/italics.yaml: {sum(map(len, spans.values()))} italics")
