"""Cut a passage (one or more chapters) of a work into numbered Greek tokens and numbered
English words, for word-hover alignment. Generalizes test-i*/prep.py (2026-11-23).

  python3 -I production/cut.py <book.json> <out.json> --chapters 6 [7 ...] --slot third|english [--title "..."]

--slot third    per-chapter pieces (EN: Ostwald), footnote markers [^..] removed
--slot ross     the same, from the field the corpus names "ross" (Top, SE: Owen; EN: Ross)
--slot peters   the same, from overlays.peters (EN: Peters)
--slot english  one text per Bekker page with chapterStarts[].engOffset (Cat: Edghill)
Token ids are "<page><line>.<i>" with the full Bekker page (e.g. 1096a11.0, 1a16.3), so a
passage over several pages has unique ids. Also writes the parts used for prompting:
Greek split at sentence ends into runs of at most --part tokens (default 320).
"""
import json, re, sys, argparse

ap = argparse.ArgumentParser()
ap.add_argument("book"); ap.add_argument("out")
ap.add_argument("--chapters", nargs="+", required=True)
ap.add_argument("--slot", choices=["third", "ross", "peters", "english"], required=True)
ap.add_argument("--translator", required=True)
ap.add_argument("--part", type=int, default=320)
a = ap.parse_args()
j = json.load(open(a.book)); segs = j["segments"]
chs = [str(c) for c in a.chapters]
page = lambda s: s["id"].split(":")[1]          # "1:1096a" -> "1096a"

starts = []                                       # (segment index, line, word, engOffset, chapter)
for si, s in enumerate(segs):
    for c in s.get("chapterStarts") or []:
        starts.append((si, c["beforeLine"], c["wordIndex"], c.get("engOffset"), c["chapter"]))
first = next(x for x in starts if x[4] == chs[0])
after = next((x for x in starts if (x[0], x[1], x[2]) > (first[0], first[1], first[2]) and x[4] not in chs), None)
assert all(any(x[4] == c for x in starts) for c in chs), "unknown chapter"

def inside(si, n, i):
    return (si, n, i) >= first[:3] and (after is None or (si, n, i) < after[:3])

greek, lines, line_text = [], {}, {}
for si, s in enumerate(segs):
    for l in s["greek"]:
        keep = [(i, t["t"]) for i, t in enumerate(l["tokens"]) if inside(si, l["n"], i)]
        if not keep: continue
        lid = f"{page(s)}{l['n']}{l.get('sub', '')}"   # sub-lines (Top 114b19a) get their letter
        lines[lid] = l["text"]
        for i, t in keep: greek.append([f"{lid}.{i}", t])

FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")   # footnote markers; section markers [[s1]] (the Isagoge, 2026-12-05)
def strip(raw):
    keep = [True] * len(raw)
    for m in FN.finditer(raw):
        for i in range(m.start(), m.end()): keep[i] = False
    newpos, n = [], 0
    for i in range(len(raw) + 1):
        newpos.append(n)
        if i < len(raw) and keep[i]: n += 1
    return "".join(ch for ch, k in zip(raw, keep) if k), newpos

english, ticks = "", []
def add(raw, bek, lo, hi, pg):
    """Append raw[lo:hi] (offsets in raw), with its Bekker ticks, to the passage English."""
    global english
    text, newpos = strip(raw)
    lo2, hi2 = newpos[lo], newpos[hi]
    piece = text[lo2:hi2]
    lead = len(piece) - len(piece.lstrip())
    base = len(english) + (1 if english else 0)
    for t in bek:
        if lo <= t["offset"] < hi:
            label = pg if t["n"] == 1 else str(t["n"])
            ticks.append([label, base + max(0, newpos[t["offset"]] - lo2 - lead), t["real"]])
    english = (english + " " if english else "") + piece.strip()

if a.slot in ("third", "ross", "peters"):
    for s in segs:
        for c in ((s.get("overlays") or {}).get("peters") if a.slot == "peters" else s.get(a.slot)) or []:
            if c["chapter"] in chs: add(c["text"], c.get("bekker", []), 0, len(c["text"]), page(s))
else:
    for si, s in enumerate(segs):
        e = s.get("english") or {}
        if not e: continue
        lo = first[3] if si == first[0] else 0
        hi = after[3] if after and si == after[0] else len(e["text"])
        if si < first[0] or (after and si > after[0]): continue
        if lo < hi: add(e["text"], e.get("bekker", []), lo, hi, page(s))

english = re.sub(r"[ \t]+", " ", english)
assert "[^" not in english and "[[" not in english, "markup left in English"
words = [m.group() for m in re.finditer(r"[A-Za-z’'-]+", english)]

# parts: split after a token whose line text puts a full stop (. · ;) right after it
ids = [g for g, _ in greek]
ends = set()
for g, f in greek:
    lid, i = g.rsplit(".", 1)
    txt = lines[lid]
    pos = 0
    for k, (gg, ff) in enumerate([x for x in greek if x[0].rsplit(".", 1)[0] == lid]):
        at = txt.find(ff, pos)
        if at < 0: break   # token not in its line's text as printed (15 chapters, 2026-12-05): no sentence end here
        pos = at + len(ff)
        if gg == g:
            if re.match(r"\s*[.·;·;]", txt[pos:]): ends.add(g)
            break
import math
n_parts = 1 if len(ids) <= a.part * 1.15 else math.ceil(len(ids) / a.part)   # the tested chapters ran 264-306 tokens whole
target = len(ids) / n_parts
parts, cur = [], []
for g in ids:
    cur.append(g)
    if len(parts) < n_parts - 1 and g in ends and len(cur) >= target * 0.85: parts.append(cur); cur = []
if cur: parts.append(cur)
assert sum(map(len, parts)) == len(ids)

json.dump({"greek": greek, "lines": lines, "english": english, "words": words, "ticks": ticks,
           "translator": a.translator, "chapters": chs, "parts": parts}, open(a.out, "w"), ensure_ascii=False, indent=1)
print(f"{a.out}: {len(greek)} tokens, {len(words)} words, {len(ticks)} ticks, parts {[len(p) for p in parts]}")
print("  starts:", english[:90].replace("\n", " "), "…")
print("  ends:  …", english[-90:].replace("\n", " "))
