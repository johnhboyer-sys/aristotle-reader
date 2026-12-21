"""Write a rules-placed anchors file for each primary translation that already has one (Cat, Int Edghill; APr Jenkinson;
APo Mure), in the sources/<dir>/anchors.yaml format.

    cd pipeline && uv run python -I ../docs/level-columns/apply/gen.py [srcdir ...]

Writes out/<srcdir>.anchors.yaml and out/<srcdir>.json (one row per line, for the spot-check page). Nothing in sources/
changes. Per line, in order:
  - John's tap, on a line he ruled (taps.place);
  - else the rules' word (rules.place), when the line has word links;
  - else the line's current anchor, kept as it is;
  - a tick that would not rise with the line number within its book is left out (the gutter interpolates it).
Each phrase is the prose's own words from the tick's word on, lengthened until it occurs exactly once in the whole
translation, which is what `anchor_cuts` needs of a column's line 1 and what makes every other line resolve in place.
"""
import sys, json, re, bisect, collections, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SRC = REPO / "sources"
sys.path.insert(0, str(REPO / "pipeline"))
import yaml
from aristotle_pipeline.stage1_archive import _load_prose
sys.path.insert(0, str(HERE))
import rules
import taps    # John's taps are final on the lines he ruled

BACK = 6000
WORDCH = "A-Za-z’'\\-"


def tok_re(w):
    return re.escape(w).replace("’", "['’]").replace("'", "['’]").replace("\\'", "['’]")


def prose_of(srcdir, work=None):
    """The pipeline's chapter prose for the manifest slot (primary, secondary, third, or an overlay) with this dir."""
    for m in ([work] if work else ("Cat", "Int", "APr", "APo")):
        eng = yaml.safe_load((REPO / "manifests" / f"{m}.yaml").read_text())["english"]
        for cfg in [eng.get(k) for k in ("primary", "secondary", "third")] + list(eng.get("overlays") or []):
            if cfg and cfg.get("dir") == srcdir:
                return _load_prose(cfg)
    raise SystemExit(f"no slot with dir {srcdir}")


def locate(W, pos, texts, hi=24):
    """(chapter key, offset) in the prose of the word W[pos], found by W[pos:pos+n] for the n that matches exactly
    once (trying 5..hi, then shorter when a longer run crosses a chapter's end). None if no n is unique."""
    def hits(n):
        part = W[pos:pos + n]
        pat = re.compile(f"(?<![{WORDCH}])" + f"[^{WORDCH}]+".join(tok_re(w) for w in part) + f"(?![{WORDCH}])")
        return [(k, m.start()) for k, t in texts.items() for m in pat.finditer(t)]
    for n in range(5, hi + 1):
        h = hits(n)
        if len(h) == 1: return h[0]
        if not h:
            for k in range(4, 0, -1):
                h = hits(k)
                if len(h) == 1: return h[0]
            return None
        if pos + n >= len(W): return None
    return None


def at_from(texts, key, start, end=None, back=False, lo=5, hi=24):
    """The shortest phrase from texts[key][start:end] (at least `lo` words, or fewer at the end) that the pipeline's
    own pattern (stage1_archive: words joined by \\s+, no word boundaries) finds exactly once. None if there is none.

    The pipeline looks for the whole phrase in the column first, then for its first 8, 6, 5, or 4 words. A prefix
    match only happens for a phrase that runs past its column's cut, so a phrase ends before the next column's
    anchored line 1 (`end`); where that cut is an estimate (`back`), its first four words must not occur in the BACK
    characters of prose before it (a column's English runs 2,000-3,000), or the fallback could land there."""
    ws = texts[key][start:end].split()
    count = lambda words, ts=texts.values(): sum(len(re.findall(r"\s+".join(re.escape(w) for w in words), t)) for t in ts)
    if back:
        keys = list(texts); i = keys.index(key)
        before = (texts[keys[i - 1]] + " " if i else "") + texts[key][:start]
        if count(ws[:4], [before[-BACK:]]):
            return None
    for n in list(range(lo, hi + 1)) + list(range(lo - 1, 1, -1)):
        if n > len(ws): continue
        if count(ws[:n]) == 1:
            return " ".join(ws[:n])
    return None


def chapter_start_snap(texts, key, start, first):
    """A column's first line, where a Greek chapter also starts, can only begin the column where the English chapter
    begins: within three words of the chapter's start, with no sentence end between, it moves there."""
    head = texts[key][:start]
    if first and start and len(head.split()) <= 3 and not re.search(r"[.;:?!]", head):
        return 0
    return start


def lis(seq):
    """Indices of a longest strictly increasing subsequence."""
    tails, idx, prev = [], [], [-1] * len(seq)
    for i, v in enumerate(seq):
        k = bisect.bisect_left(tails, v)
        if k == len(tails): tails.append(v); idx.append(i)
        else: tails[k] = v; idx[k] = i
        prev[i] = idx[k - 1] if k else -1
    out, i = [], idx[-1] if idx else -1
    while i >= 0: out.append(i); i = prev[i]
    return out[::-1]


def spine_order(work):
    """From the live build: {line id: index} in the Greek's order, each column's first line, and the lines a Greek
    chapter starts at."""
    import common_o as co
    order, colfirst, chap = {}, set(), set()
    for p in sorted((co.DIST / work).glob("book-*.json")):
        for seg in json.load(open(p))["segments"]:
            # a column's first line; not a book that starts mid-column, where the book boundary is the cut
            if seg["greek"] and not any(c.startswith(seg["column"]) and c[len(seg["column"]):].isdigit() for c in colfirst):
                colfirst.add(f"{seg['column']}{seg['greek'][0]['n']}")
            for cs in seg.get("chapterStarts") or []: chap.add(f"{seg['column']}{cs['beforeLine']}")
            for l in seg["greek"]:
                order.setdefault(f"{seg['column']}{l['n']}", len(order))
    return order, colfirst, chap


def run(work, trans, src, label, genre):
    cases = rules.main_cases(work, trans, src, label, genre, unplaced=True)
    anch = rules.collect.load_anch(src)
    texts = {f"{b}:{c}": t for (b, c), t in prose_of(src).items()}
    rows = []
    for c in cases:
        pos, rule = (c["cur"], "kept") if c.get("unplaced") else taps.place(c)
        rows.append(dict(bekker=c["bekker"], book=c["book"], col=c["col"], first=c["first"], rule=rule, pos=pos,
                         cur=c["cur"], W=c["win"].W, alt=rules.place(c) if rule == "John" else None))
    stats = collections.Counter()
    # an anchor today that the word frame cannot find: left out, and counted
    seen = {r["bekker"] for r in rows}
    lost = sorted(ln for ln in anch if ln not in seen)
    if lost: stats["old anchor not in word frame (left out)"] = len(lost)
    return write(src, label, rows, texts, stats, spine_order(work))


def run_overlay(key, label, genre):
    """An overlay (Top and SE Owen, NE Peters, Poetics Butcher): every live tick gets an entry, the rules' word where
    the links place the line, else the live (interpolated) tick's word. An overlay with an anchors file shows only
    anchored ticks, so a live tick outside the word-link cuts is read from the live build and kept too."""
    import common_o as co
    t = co.TARGETS[key]; src = key.lower()
    texts = {f"{b}:{c}": x for (b, c), x in prose_of(src, t["work"]).items()}
    rows = []
    for c in rules.other_cases(key, label, genre):
        pos, rule = (c["cur"], "kept") if c.get("unplaced") else taps.place(c)
        rows.append(dict(bekker=c["bekker"], book=c["book"], col=c["col"], first=c["first"], rule=rule, pos=pos,
                         cur=c["cur"], W=c["win"].W, alt=rules.place(c) if rule == "John" else None))
    seen = {r["bekker"] for r in rows}; stats = collections.Counter()
    for p in sorted((co.DIST / t["work"]).glob("book-*.json")):
        for seg in json.load(open(p))["segments"]:
            e = seg.get(t["slot"]) if t["slot"] in seg else (seg.get("overlays") or {}).get(t["trans"])
            for pc in (e if isinstance(e, list) else [e] if e else []):
                for tk in pc.get("bekker", []):
                    lid = f"{seg['column']}{tk['n']}"
                    if lid in seen: continue
                    seen.add(lid); stats["kept from the live build (outside the cuts)"] += 1
                    W = re.findall(r"[A-Za-z’'-]+", pc["text"][tk["offset"]:tk["offset"] + 400])
                    rows.append(dict(bekker=lid, book=p.stem, col=seg["column"], first=tk["n"] == 1, rule="kept",
                                     pos=0, cur=0, W=W))
    return write(src, label, rows, texts, stats, spine_order(t["work"]))


def run_ne(key, label):
    """NE Ross (an anchors file laid over the gloss map: stage1_ross._apply_anchor_phrases) and NE Ostwald (phrases
    in sources/ostwald/bekker_corrections.json; only Book I has word links). Cases from collect2."""
    import collect2
    from aristotle_pipeline import stage1_ostwald
    from aristotle_pipeline.align.reference import default_target
    if key == "EN-ross":
        src, prose = "ross", default_target("EN")[1]
    else:
        src = "ostwald"
        prose, *_ , titles = stage1_ostwald.parse_ostwald(SRC / "ostwald" / "ostwald-ethics.md")
        stage1_ostwald.renumber_by_book(prose, titles, {})
        prose = {k: stage1_ostwald._without_refs(t)[0] for k, t in prose.items()}   # corrections match the bare text
    texts = {f"{b}:{c}": t for (b, c), t in prose.items()}
    rows = []
    for c in collect2.cases():
        if c["label"] != label: continue
        pos, rule = taps.place(c)
        rows.append(dict(bekker=c["bekker"], book=c["book"], col=c["col"], first=c["first"], rule=rule, pos=pos,
                         cur=c["cur"], W=c["win"].W, alt=rules.place(c) if rule == "John" else None))
    stats = write(src, label, rows, texts, collections.Counter(), spine_order("EN"))
    if src == "ostwald":
        corr = json.loads(subprocess.run(["git", "-C", str(REPO), "show", f"{rules.BASE}:sources/ostwald/bekker_corrections.json"],
                                         capture_output=True, text=True, check=True).stdout)
        n = 0
        for r in json.load(open(HERE / "out" / "ostwald.json")):
            if r.get("at") and not r["status"].startswith("dropped"):
                # apply_corrections matches with str.find: the phrase exactly as the text has it, line breaks included
                m = re.search(r"\s+".join(re.escape(w) for w in r["at"].split()), texts[r["key"]])
                corr.setdefault(r["key"], {})[r["bekker"]] = m.group(); n += 1
        (HERE / "out" / "ostwald.bekker_corrections.json").write_text(json.dumps(corr, ensure_ascii=False, indent=1) + "\n",
                                                                     encoding="utf-8")
        print(f"  ostwald: {n} corrections set from the rules")
    return stats


def write(src, label, rows, texts, stats, spine):
    """_write, and where John's tap cannot be written (no unique phrase, or out of order), the rules' spot instead."""
    trial = [dict(r) for r in rows]
    _write(src, label, trial, texts, collections.Counter(stats), spine, quiet=True)
    back = {r["bekker"] for r in trial if r["rule"] == "John" and not r.get("at")}
    for r in rows:
        if r["bekker"] in back: r["pos"], r["rule"] = r["alt"]; r["tap_unwritable"] = True
    if back: stats["John's tap unwritable: the rules' spot instead"] = len(back)
    return _write(src, label, rows, texts, stats, spine)


def _write(src, label, rows, texts, stats, spine, quiet=False):
    """Locate each row in the prose, keep the longest run whose ticks rise in the Greek's line order, and write the
    anchors file and the rows."""
    keys = list(texts); order, colfirst, chap = spine
    for r in rows: r["colfirst"] = r["bekker"] in colfirst
    rows.sort(key=lambda r: order.get(r["bekker"], len(order)))
    placed = []
    for r in rows:
        loc = locate(r["W"], r["pos"], texts)
        if loc is None:
            r["status"] = "dropped: not found once in the prose"; stats["not found once in prose"] += 1; continue
        key, start = loc
        snapped = chapter_start_snap(texts, key, start, r["colfirst"] and r["bekker"] in chap)
        if snapped != start:
            stats["line 1 moved to its chapter's start"] += 1; r["snap"] = start - snapped
        # the rules' words drop an opening bracket or quote, and split "e.g."; a tick goes before them, where the
        # word starts (not back across a dash: in "nature—for" the tick belongs after the dash)
        t = texts[key]; w0 = snapped
        m = re.search(r"(?<!\S)(?:\w\.)+$", t[:snapped])
        if m: snapped = m.start()
        while snapped > 0 and t[snapped - 1] in "([{\"'‘“": snapped -= 1
        if snapped != w0: stats["phrase starts at the word's real start"] += 1
        r["loc"] = (keys.index(key), snapped); r["key"] = key
        placed.append(r)
    keep = set(lis([r["loc"] for r in placed]))
    out = []
    for i, r in enumerate(placed):
        if i not in keep:
            r["status"] = "dropped: out of line order"; stats["dropped for order"] += 1; continue
        out.append(r)
    # where each column's English begins, when an entry cuts it (line 1, or `cut: true`)
    column = lambda r: re.match(r"\d+[ab]", r["bekker"]).group()
    cuts = {column(r): r["loc"] for r in out if r["colfirst"] and at_from(texts, r["key"], r["loc"][1])}
    colseq = list(dict.fromkeys(re.match(r"\d+[ab]", ln).group() for ln in order))
    nxt = dict(zip(colseq, colseq[1:]))
    kept = []
    for r in out:
        cut = cuts.get(nxt.get(column(r)))
        if cut and cut[0] == r["loc"][0] and cut[1] > r["loc"][1]:
            ph = at_from(texts, r["key"], r["loc"][1], end=cut[1])
        elif cut and cut[0] > r["loc"][0]:
            ph = at_from(texts, r["key"], r["loc"][1])          # the next column starts in a later chapter
        else:
            ph = at_from(texts, r["key"], r["loc"][1], back=True)
        if ph is None:
            r["status"] = "dropped: no unique phrase"; stats["no unique phrase"] += 1; continue
        r["at"] = ph
        if r["rule"] == "kept": r["status"] = "kept"
        elif r["cur"] is None: r["status"] = "new"
        else: r["status"] = "moved" if abs(r["pos"] - r["cur"]) > 2 else "same"
        stats[r["status"]] += 1
        kept.append(r)
    out = kept
    lines = ["# Bekker ticks placed by rules R1-R7 (docs/level-columns/bekker-tick-rules.md), written by",
             "# docs/level-columns/apply/gen.py from the Opus word links. A line marked 'kept' has no links; its tick",
             "# stays at the word of its earlier (anchored or interpolated) tick."]
    for r in out:
        lines.append(f'- bekker: "{r["bekker"]}"' + ("  # kept" if r["status"] == "kept" else ""))
        lines.append('  at: "' + r["at"].replace("\\", "\\\\").replace('"', '\\"') + '"')
        if r["colfirst"] and not r["first"]:
            lines.append("  cut: true                 # the column opens below line 1")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / f"{src}.anchors.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    json.dump([{k: v for k, v in r.items() if k != "W"} for r in rows], open(HERE / "out" / f"{src}.json", "w"), indent=0)
    if not quiet: print(f"{label:14} lines {len(rows)}: " + ", ".join(f"{k} {v}" for k, v in sorted(stats.items())))
    return stats


if __name__ == "__main__":
    want = set(sys.argv[1:])
    for m in rules.MAIN:
        if not want or m[2] in want:
            run(*m)
    for key, lab, genre in rules.collect.OTH:
        if not want or key.lower() in want:
            run_overlay(key, lab, genre)
    for key, lab in (("EN-ross", "NE/Ross"), ("EN-ostwald", "NE/Ostwald")):
        if not want or key.split("-")[1] in want:
            run_ne(key, lab)
