"""Shared loaders for the links-other audit (stdlib only). Read-only on every source."""
import json, re, os, glob
from pathlib import Path
REPO = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/level-space")
DIST = Path("/Users/johnboyer/Developer/aristotle-reader/build/dist")
WH = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/word-hover-i3/docs/mockups/2026-11-18-word-hover/production")
HC = Path.home()/"Developer/word-hover-cuts"
WRE = re.compile(r"[A-Za-z’'-]+")
FN = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")

# key -> (work, translation label, dist slot, cut dir, out dir, stem pattern, role)
TARGETS = {
 "Top-owen":    dict(work="Top",  trans="owen",    slot="ross",    cuts=HC/"top-se/cuts",             outs=WH/"topse/out",    role="target", anchors="top-owen"),
 "SE-owen":     dict(work="SE",   trans="owen",    slot="ross",    cuts=HC/"top-se/cuts",             outs=WH/"topse/out",    role="target", anchors="se-owen"),
 "EN-peters":   dict(work="EN",   trans="peters",  slot="peters",  cuts=HC/"ethics-ross-peters",      outs=WH/"ethics/out",   role="target", anchors="en-peters"),
 "Poet-butcher":dict(work="Poet", trans="butcher", slot="ross",    cuts=HC/"poetics/cuts",            outs=WH/"poetics/out",  role="target", anchors="poet-butcher"),
 "Top-pickard": dict(work="Top",  trans="pickard", slot="english", cuts=HC/"top-se/cuts",             outs=WH/"topse/out",    role="control", anchors="top-pickard"),
 "SE-pickard":  dict(work="SE",   trans="pickard", slot="english", cuts=HC/"top-se/cuts",             outs=WH/"topse/out",    role="control", anchors="sr-pickard"),
 "Poet-fyfe":   dict(work="Poet", trans="fyfe",    slot="english", cuts=HC/"poetics/cuts",            outs=WH/"poetics/out",  role="control", anchors="poet-fyfe"),
}

def cut_files(t):
    """[(stem, path)] in book/chapter order for one target."""
    w, tr = t["work"], t["trans"]
    out = []
    for p in sorted(t["cuts"].glob(f"{w}*-*-{tr}.json")):
        m = re.fullmatch(rf"{w}(\d*)-(\d+)-{tr}", p.stem)
        if not m: continue
        out.append(((int(m.group(1) or 1), int(m.group(2))), p.stem, p))
    out.sort()
    return [(s, p) for _, s, p in out]

def book_no(stem):
    m = re.match(r"[A-Za-z]+(\d*)-", stem); return int(m.group(1) or 1)

def rebuild(book, chapters, slot):
    """Replica of production/cut.py's text and tick logic that also records each tick's page.
    Returns dict(english_raw, words(list), wstart(list), ticks[(label,offset,real,page,n)], greek_ids, lines, fulltok)."""
    segs = book["segments"]; chs = [str(c) for c in chapters]
    page = lambda s: s["id"].split(":")[1]
    starts = []
    for si, s in enumerate(segs):
        for c in s.get("chapterStarts") or []:
            starts.append((si, c["beforeLine"], c["wordIndex"], c.get("engOffset"), c["chapter"]))
    first = next(x for x in starts if x[4] == chs[0])
    after = next((x for x in starts if (x[0], x[1], x[2]) > (first[0], first[1], first[2]) and x[4] not in chs), None)
    inside = lambda si, n, i: (si, n, i) >= first[:3] and (after is None or (si, n, i) < after[:3])
    greek, lines, fulltok = [], {}, {}
    for si, s in enumerate(segs):
        for l in s["greek"]:
            keep = [(i, t["t"]) for i, t in enumerate(l["tokens"]) if inside(si, l["n"], i)]
            if not keep: continue
            lid = f"{page(s)}{l['n']}{l.get('sub', '')}"
            lines[lid] = l["text"]; fulltok[lid] = len(l["tokens"])
            for i, t in keep: greek.append([f"{lid}.{i}", t])
    state = {"english": "", "ticks": [], "chunks": []}
    def strip(raw):
        keep = [True]*len(raw)
        for m in FN.finditer(raw):
            for i in range(m.start(), m.end()): keep[i] = False
        newpos, n = [], 0
        for i in range(len(raw)+1):
            newpos.append(n)
            if i < len(raw) and keep[i]: n += 1
        return "".join(ch for ch, k in zip(raw, keep) if k), newpos
    def add(raw, bek, lo, hi, pg):
        text, newpos = strip(raw); lo2, hi2 = newpos[lo], newpos[hi]
        piece = text[lo2:hi2]; lead = len(piece)-len(piece.lstrip())
        base = len(state["english"]) + (1 if state["english"] else 0)
        state["chunks"].append(base)
        for t in bek:
            if lo <= t["offset"] < hi:
                label = pg if t["n"] == 1 else str(t["n"])
                state["ticks"].append((label, base+max(0, newpos[t["offset"]]-lo2-lead), t["real"], pg, t["n"]))
        state["english"] = (state["english"]+" " if state["english"] else "")+piece.strip()
    if slot in ("third", "ross", "peters"):
        for s in segs:
            for c in ((s.get("overlays") or {}).get("peters") if slot == "peters" else s.get(slot)) or []:
                if c["chapter"] in chs: add(c["text"], c.get("bekker", []), 0, len(c["text"]), page(s))
    else:
        for si, s in enumerate(segs):
            e = s.get("english") or {}
            if not e: continue
            lo = first[3] if si == first[0] else 0
            hi = after[3] if after and si == after[0] else len(e["text"])
            if si < first[0] or (after and si > after[0]): continue
            if lo < hi: add(e["text"], e.get("bekker", []), lo, hi, page(s))
    eng = state["english"]
    ms = list(WRE.finditer(eng))
    return dict(english_raw=eng, words=[m.group() for m in ms], wstart=[m.start() for m in ms], wend=[m.end() for m in ms],
                ticks=state["ticks"], chunks=state["chunks"], greek_ids=[g for g, _ in greek], lines=lines, fulltok=fulltok)

def load_units(t, stem, nparts):
    units, missing = [], []
    for k in range(1, nparts+1):
        f = t["outs"]/f"{stem}-p{k}-opus.json"
        if not f.exists(): missing.append(f.name); continue
        units += json.load(open(f))["units"]
    return units, missing
