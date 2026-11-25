"""NE Book I, per chapter, from the frozen book file: Greek tokens, Ostwald's
English (footnote markers removed, as test-i3/prep.py does), and the corpus's
live Ostwald ticks moved to match. Shared by gold.py, cut.py, and score.py.

Token keys: "<page+col><line>.<i>" (e.g. "1096a11.3") are unique across the book;
cut ids "<col><line>.<i>" (e.g. "a11.3") follow prep.py and are unique within a chunk.
"""
import json, re
from pathlib import Path

BOOK = Path("/Users/johnboyer/Developer/word-hover-cuts/book-01-2026-11-18.json")
FN = re.compile(r"\[\^[^\]]+\]")
WORD = re.compile(r"[A-Za-z’'-]+")
STOPS = ".·;·;"   # Greek full stop, raised dot (two code points), question mark (two)


def strip_fn(raw):
    """Text without footnote markers, and newpos[i] = new offset of raw offset i."""
    keep = [True] * len(raw)
    for m in FN.finditer(raw):
        for i in range(m.start(), m.end()): keep[i] = False
    newpos, n = [], 0
    for i in range(len(raw) + 1):
        newpos.append(n)
        if i < len(raw) and keep[i]: n += 1
    return "".join(ch for ch, k in zip(raw, keep) if k), newpos


def load():
    j = json.loads(BOOK.read_text())
    segs = j["segments"]
    lines = [(s["column"], l) for s in segs for l in s["greek"]]
    where = {(col, l["n"]): i for i, (col, l) in enumerate(lines)}
    starts = []   # (chapter, line index, token index)
    for s in segs:
        for cs in s.get("chapterStarts") or []:
            starts.append((cs["chapter"], where[(s["column"], cs["beforeLine"])], cs["wordIndex"]))
    chapters = []
    for k, (chap, li, ti) in enumerate(starts):
        end = starts[k + 1][1:] if k + 1 < len(starts) else (len(lines), 0)
        toks, ltext = [], {}
        for i in range(li, end[0] + 1):
            if i >= len(lines): break
            col, l = lines[i]
            cit = f"{col}{l['n']}"
            text = l["text"]
            for t_i, t in enumerate(l["tokens"]):
                if (i, t_i) < (li, ti) or (i, t_i) >= end: continue
                nxt = l["tokens"][t_i + 1]["o"] if t_i + 1 < len(l["tokens"]) else len(text)
                stop = any(c in STOPS for c in text[t["o"] + len(t["t"]):nxt])
                toks.append({"key": f"{cit}.{t_i}", "id": f"{col[-1]}{l['n']}.{t_i}",
                             "t": t["t"], "cit": cit, "stop": stop})
                ltext[cit] = text
        # English: Ostwald's pieces of this chapter, joined as prep.py joins them
        english, ticks = "", []
        for s in segs:
            for c in s["third"]:
                if c["chapter"] != chap: continue
                text, newpos = strip_fn(c["text"])
                lead = len(text) - len(text.lstrip())
                base = len(english) + (1 if english else 0)
                for t in c["bekker"]:
                    ticks.append({"cit": f"{s['column']}{t['n']}",
                                  "off": base + max(0, newpos[t["offset"]] - lead), "real": t["real"]})
                english = (english + " " if english else "") + text.strip()
        if "\n" not in english:
            assert len(re.sub(r"\s+", " ", english)) == len(english), f"ch {chap}: collapse would move offsets"
        assert "[^" not in english and "[[" not in english, f"ch {chap}: markup left in English"
        chapters.append({"chapter": chap, "tokens": toks, "lines": ltext,
                         "english": english, "ticks": ticks})
    return chapters


def word_starts(english):
    return [m.start() for m in WORD.finditer(english)]
