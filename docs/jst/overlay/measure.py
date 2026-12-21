"""What the overlay's own check catches, on pages the type was not learned from (pick.test_pages).

    KRAKEN_PYTHON docs/jst/overlay/measure.py [--show] [--pages N]

1. False alarms: flags on lines where kraken, Opus and our text agree to the letter (`use`).
2. Planted errors: one a line, the line set afresh, counted as caught if a flag falls within 45 pixels
   (about two letters) that was not there before.
3. VN's wrong words set back into lines whose correction John confirmed (quick-check p131-p137).
It prints what it examined and what it could not use."""
import collections, json, random, re, sys, time
import numpy as np
import columns as C, pick, type_fit as tf

NEAR = 45
PAIRS = {"c": "e", "e": "c", "u": "n", "n": "u", "b": "h", "h": "b", "i": "l", "l": "i", "t": "r", "r": "t", "a": "o", "o": "a",
         "s": "a", "d": "a", "m": "n", "q": "g", "æ": "œ", "f": "t", "v": "y", "p": "q"}


def plant(text, kind, rng):
    """(text with one error, number of the sort it stands at, what was done) or None."""
    ch = [i for i, c in enumerate(text) if not c.isspace()]
    if kind == "drop":        # of a word of two letters or more, so that the words keep their numbers
        ok = [i for i in ch if text[i].isalpha() and (text[max(0, i - 1):i].isalpha() or text[i + 1:i + 2].isalpha())]
        if not ok: return None
        i = rng.choice(ok); return text[:i] + text[i + 1:], i, f"{text[i]}->"
    if kind == "add":
        i = rng.choice([i for i in ch if text[i].isalpha()]); c = rng.choice("aeiounst"); return text[:i] + c + text[i:], i, f"->{c}"
    if kind in ("one for two", "two for one"):         # the strokes agree, only a dot differs
        at = [(m.start(), m.group()) for m in re.finditer("in|ri" if kind == "one for two" else "m|n", text)]
        if not at: return None
        i, w = rng.choice(at); c = {"in": "m", "m": "in", "ri": "n", "n": "ri"}[w]; return text[:i] + c + text[i + len(w):], i, f"{w}->{c}"
    if kind == "ii":          # what every reader does: two letters read as one
        at = [m.start() for m in re.finditer("ii|ff|ss|nn|mm", text)]
        if not at: return None
        i = rng.choice(at); return text[:i] + text[i + 1:], i, f"{text[i:i + 2]}->{text[i]}"
    ok = [i for i in ch if {"stop": text[i] in ".,", "digit": text[i].isdigit(), "letter": text[i] in PAIRS}[kind]]
    if not ok: return None
    i = rng.choice(ok)
    c = {".": ",", ",": "."}[text[i]] if kind == "stop" else rng.choice([d for d in "0123456789" if d != text[i]]) if kind == "digit" else PAIRS[text[i]]
    return text[:i] + c + text[i + 1:], i, f"{text[i]}->{c}"


def flags(l, ty):
    return [f for f in tf.flags(l, tf.score(l, ty), count=ty.count) if f["kind"] not in ("unseen", "worn")]


def fresh(F, base):
    """The flags that were not there before the error was planted, the line set the same way both times."""
    return [f for f in F if not any(f["kind"] == b["kind"] and f["has"] == b["has"] and f["fits"] == b["fits"] and abs(f["x"] - b["x"]) <= 8 for b in base)]


def reset(l, text, here):
    """The line set afresh with another text, the column's inking kept.  The style trials run again on
    this text, from the styles the first look at the ink gave (`first`, kept by set_column): a planted
    error must pass through them as a real one would (Codex, 2026-12-18)."""
    if "first" in l:
        l["it"], l["sc"], l["bd"] = l["first"][0], dict(l["first"][1]), l["first"][2]
    tf.set_text(l, text); tf.place(l, here.idx, here.off)
    tf.fit(l, here.T, here.r, here.q, here.idx, (("guess", 2), ("chain", 2)))
    if "first" in l:
        tf.restyled(l, here, here.T)
        tf.fit(l, here.T, here.r, here.q, here.idx)


def styles(l):
    return l.get("it"), l.get("sc"), l.get("bd")


def selftest():
    """reset must start the trials from the first look's styles, not from what a trial on the true text left."""
    real, seen = (tf.set_text, tf.place, tf.fit, tf.restyled), []
    tf.set_text = tf.place = tf.fit = lambda *a, **k: None
    tf.restyled = lambda l, ty, T: seen.append(styles(l))
    try:
        l = {"it": frozenset({0}), "sc": {1: True}, "bd": frozenset({2}), "first": (frozenset(), {1: False}, frozenset())}
        class Here: idx = off = T = r = q = None
        reset(l, "a b c", Here)
        assert seen == [(frozenset(), {1: False}, frozenset())], seen
        l["sc"][1] = True
        assert l["first"][1] == {1: False}, "a trial's change reached the kept styles"
        seen.clear(); held = {"it": frozenset({0})}
        reset(held, "a", Here)
        assert seen == [] and held == {"it": frozenset({0})}, "a line with no kept styles went through the trials"
    finally:
        tf.set_text, tf.place, tf.fit, tf.restyled = real
    print("selftest ok")


def vn_back(text, vn, right):
    """The line with VN's word where John confirmed the print's, or None if the word is not whole on it."""
    form = lambda w: C.LR.diplomatic(w)
    core = lambda w: re.sub(r"^\W+|\W+$", "", form(w))
    ws = text.split()
    at = [k for k, w in enumerate(ws) if re.sub(r"^\W+|\W+$", "", w) == core(right)]
    if len(at) != 1 or core(vn) == core(right): return None
    ws[at[0]] = ws[at[0]].replace(core(right), core(vn))
    return " ".join(ws)


def changed(a, b, loose=()):
    """The sorts of `b` that differ from `a`'s; for letters left out, those on both sides of the hole."""
    A, B = tf.split(a, loose)[0], tf.split(b, loose)[0]
    return sorted({min(k, len(B) - 1) for t, _, _, j0, j1 in tf.difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes()
                   if t != "equal" for k in (range(j0, j1) if j1 > j0 else (max(0, j0 - 1), j0))})


def main():
    t0, show = time.time(), "--show" in sys.argv
    n = int(sys.argv[sys.argv.index("--pages") + 1]) if "--pages" in sys.argv else 30
    ty, fix, rng = tf.Type.load(C.OUT / "type.npz"), pick.confirmed(), random.Random(1217)
    kinds = ("letter", "stop", "digit", "drop", "add", "ii", "one for two", "two for one")
    hit, tried, miss = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    alarms, lines, cols, gross, unused, kindc = 0, 0, 0, collections.Counter(), [], collections.Counter()
    vn_hit, vn_miss, worn = [], [], collections.Counter()
    turned = collections.Counter()      # plants that left the line's styles other than the true text's: tried, caught
    seen, skipped, lost = set(json.loads((C.OUT / "learned.json").read_text())), 0, []
    pages = pick.test_pages(n)
    if not seen or seen & set(pages):
        raise SystemExit(f"learned from test pages: {sorted(seen & set(pages))} of {len(seen)} known")
    for p in pages:
        for side in "LR":
            col, off = C.column(p, side)
            lost += off
            if not any(l["id"] in fix for l in col):
                skipped += 1; continue
            here = tf.set_column(col, ty); cols += 1
            for l in col:
                gross[l["col"]] += len(flags(l, here))
                was, text = l["text"], l["text"]
                if l["use"]:
                    worn.update(f"{f['has']}→{f['fits']}" for f in tf.flags(l, tf.score(l, here), count=here.count) if f["kind"] == "worn")
                    F = flags(l, here); lines += 1; alarms += len(F); kindc.update(f["kind"] for f in F)
                    reset(l, text, here); own = flags(l, here); true = styles(l)
                    if show:
                        for f in F:
                            i = f["i"]; s = l["ch"]
                            print(f"  {f['kind']:7} {f['by']:5.1f} {l['id']} {f['has']}→{f['fits']}  {''.join(s[max(0, i - 7):i])}[{s[i]}]{''.join(s[i + 1:i + 7])}")
                    for kind in kinds:
                        g = plant(text, kind, rng)
                        if not g: continue
                        reset(l, g[0], here)
                        j = changed(text, g[0], l.get("loose", ())); x = [l["xi"][k] for k in j]; tried[kind] += 1
                        ok = any(min(abs(f["x"] - v) for v in x) <= NEAR for f in fresh(flags(l, here), own))
                        if ok: hit[kind] += 1
                        else: miss[kind].append(g[2])
                        if styles(l) != true:
                            turned["tried"] += 1; turned["caught"] += ok
                            if not ok: print(f"  style turned, not caught: {l['id']} {kind} {g[2]}", flush=True)
                    reset(l, was, here)
                if l["id"] in fix:
                    t = vn_back(text, *fix[l["id"]])
                    if t is None:
                        unused.append(l["id"]); continue
                    reset(l, text, here); before = flags(l, here)
                    reset(l, t, here); x = [l["xi"][k] for k in changed(text, t, l.get("loose", ()))]
                    ok = any(min(abs(f["x"] - v) for v in x) <= NEAR for f in fresh(flags(l, here), before))
                    (vn_hit if ok else vn_miss).append((l["id"], *fix[l["id"]]))
                    reset(l, was, here)
        print(p, f"{time.time() - t0:.0f}s", flush=True)
    print(f"{cols} columns; {lines} agreed lines: {alarms} flags, {alarms / max(1, cols):.1f} a column, {dict(kindc)}")
    print(f"columns left out, no corrected word on them: {skipped}; lines not placed: {len(lost)} {lost[:8]}")
    print(f"worn letters, not counted as alarms: {sum(worn.values())} {worn.most_common(8)}")
    print(f"all lines, agreed or not: {sum(gross.values()) / max(1, cols):.1f} flags a column")
    for k in kinds:
        print(f"planted {k:11} caught {hit[k]} of {tried[k]}   missed: {collections.Counter(miss[k]).most_common(8)}")
    print(f"plants that changed what the style trials found: {turned['tried']}, caught {turned['caught']}")
    print(f"VN's wrong words set back: caught {len(vn_hit)} of {len(vn_hit) + len(vn_miss)}; missed {vn_miss}")
    print(f"not usable (word split over the line end, or not found once): {len(unused)}")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["--selftest"] else main()
