"""Haiku hover links -> Bekker line start. Read-only over build/dist.
For each Greek line: the earliest English word linked to the line's first linked tokens."""
import json, glob, re, collections
DIST = "/Users/johnboyer/Developer/aristotle-reader/build/dist"
def load(work, slot="english"):
    out = []
    for f in sorted(glob.glob(f"{DIST}/{work}/book-*.json")):
        bn = int(re.search(r"book-(\d+)", f).group(1))
        lf = f"{DIST}/{work}/level/book-{bn:02d}.json"
        try: L = json.load(open(lf))["t"]
        except FileNotFoundError: continue
        if slot not in L: continue
        B = json.load(open(f))
        # chapter word lists: (segment idx, char offset) per word, chapter numbering from chapterStarts
        words = collections.defaultdict(list)   # ch -> [(si, off, word)]
        segch = []
        ch = None
        for si, s in enumerate(B["segments"]):
            cs = s.get("chapterStarts") or []
            if isinstance(cs, str): cs = eval(cs)
            txt = s["english"]["text"]
            starts = sorted((c.get("engOffset", 0), str(c["chapter"])) for c in cs)
            for m in re.finditer(r"\S+", txt):
                while starts and m.start() >= starts[0][0]: ch = starts.pop(0)[1]
                words[ch].append((si, m.start(), m.group()))
        out.append(dict(work=work, book=bn, B=B, words=words, a=L[slot]["a"], src=L[slot].get("src")))
    return out
def linestarts(bk, K=2):
    """{(col,line): (ch, wordidx)} from the first K linked tokens of each line."""
    by = collections.defaultdict(list)
    for col, ln, tok, ch, wi, w in bk["a"]:
        if str(ln).isdigit(): by[(col, int(ln))].append((tok, ch, wi))
    res = {}
    for key, v in by.items():
        v.sort(); toks = sorted({t for t, _, _ in v})[:K]
        cand = [(ch, wi) for t, ch, wi in v if t in toks]
        ch = cand[0][0]; res[key] = (ch, min(wi for c, wi in cand if c == ch), toks[0])
    return res
def ticks(bk):
    """current real ticks: {(col,line): (si, charoffset)}"""
    t = {}
    for si, s in enumerate(bk["B"]["segments"]):
        for b in s["english"].get("bekker", []):
            if b.get("real"): t[(s["column"], int(b["n"]))] = (si, b["offset"])
    return t
def tick_word(bk, si, off):
    """(ch, wordidx) of first word at/after char offset in segment si"""
    for ch, ws in bk["words"].items():
        for i, (s, o, w) in enumerate(ws):
            if s == si and o >= off: return ch, i
    return None
def windows(bk):
    """{(col,line): dict(ch, lo, hi, guess, tok0)}: lo = word after the previous line's last linked
    English word (same chapter), hi = earliest English word of this line's first linked token(s)."""
    by = collections.defaultdict(list)
    for col, ln, tok, ch, wi, w in bk["a"]:
        if str(ln).isdigit(): by[(col, int(ln))].append((tok, ch, wi))
    keys = sorted(by, key=lambda k: (min((ch, wi) for _, ch, wi in by[k])))
    ls = linestarts(bk)
    out = {}
    order = []
    for s in bk["B"]["segments"]:
        for g in s["greek"]:
            if isinstance(g.get("n"), int): order.append((s["column"], g["n"]))
    prev = None
    for k in order:
        if k not in ls: prev = prev; continue
        ch, hi, tok0 = ls[k]
        lo = hi
        if tok0 > 0 and prev in by:
            pend = [wi for t, c, wi in by[prev] if c == ch and wi < hi]
            lo = max(pend) + 1 if pend else max(0, hi - 3 * tok0)
            lo = max(lo, hi - 4 * tok0 - 2)   # cap: about 4 English words per unlinked Greek word
        out[k] = dict(ch=ch, lo=lo, hi=hi, tok0=tok0)
        prev = k
    return out
