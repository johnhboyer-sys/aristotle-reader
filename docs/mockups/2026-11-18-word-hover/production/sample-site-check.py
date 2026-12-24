"""John's check of the word links before release: a random sample of Greek units from chapters he has not corrected.

  python3 -I production/sample-site-check.py <build/dist> <out.json> [book]

Seed 20261224 + the book's number. From one book, 40 units drawn with random.Random(seed).sample from every unit of every
chapter except I.3-I.5, in file order; with no book named, 6 from each of the ten (seed 20261224). Nothing is filtered: units with no English are in, since a reader who taps one sees that.
"""
import json, random, re, sys
from pathlib import Path
ONLY = int(sys.argv[3]) if len(sys.argv) > 3 else None
SEED, PER_BOOK = (20261224 + ONLY, 40) if ONLY else (20261224, 6)
dist, out = Path(sys.argv[1]), Path(sys.argv[2])
WORD = re.compile(r"[A-Za-z’'-]+"); MARK = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]"); ROMAN = "I II III IV V VI VII VIII IX X".split()
rng = random.Random(SEED); items = []; frame = 0
for b in ([ONLY] if ONLY else range(1, 11)):
    book = json.loads((dist / f"EN/book-{b:02d}.json").read_text()); links = json.loads((dist / f"EN/word-links/ostwald-{b:02d}.json").read_text())
    lines = [(s["column"] + str(l["n"]) + l.get("sub", ""), l) for s in book["segments"] for l in s["greek"]]
    toks, gaps = [], []                      # every Greek word of the book, and the text after it
    for lid, l in lines:
        at = 0
        for i, t in enumerate(l["tokens"]):
            k = l["text"].find(t["t"], at)
            if k < 0: k = at
            if toks and at <= k and i: gaps[-1] = l["text"][at:k]
            elif toks: gaps[-1] += " "
            toks.append((lid, i, t["t"])); at = k + len(t["t"]); gaps.append(l["text"][at:])
    index = {(a, i): n for n, (a, i, _) in enumerate(toks)}
    sent, s = [], 0
    for g in gaps:
        sent.append(s); s += bool(re.search(r"[.\u00b7\u0387;\u037e]", g))
    pool = [(g, u) for g in links["groups"] if not (b == 1 and g["chapters"][0] in ("3", "4", "5")) for u in range(len(g["units"]))]
    frame += len(pool)
    for g, u in rng.sample(pool, PER_BOOK):
        text = " ".join(" ".join(MARK.sub("", p["text"]).strip() for sg in book["segments"] for p in sg.get("third") or [] if p["chapter"] == c) for c in g["chapters"])
        spans = [m.span() for m in WORD.finditer(text)]; es, k = [], 0
        for i, (x, y) in enumerate(spans):
            es.append(k); k += bool(re.search(r"[.?!]", text[y:spans[i + 1][0] if i + 1 < len(spans) else len(text)]))
        unit = g["units"][u]; gi = [index[(l, i)] for l, i, _ in unit[0]]
        kind = {w: n for n, ws in enumerate(unit[1:]) for w, _ in ws}
        near = [w for d in (-2, -1, 0, 1, 2) if 0 <= u + d < len(g["units"]) for ws in g["units"][u + d][1:] for w, _ in ws]
        want = {es[w] for w in kind} | ({es[w] for w in near} if not kind else set())
        gs = {sent[n] for n in gi}; gr = [n for n in range(len(toks)) if sent[n] in gs]
        en = [w for w in range(len(spans)) if min(want) <= es[w] <= max(want)] if want else []
        G = [[toks[n][2], gaps[n], int(n in gi)] for n in gr]
        E = [[text[spans[w][0]:spans[w][1]], text[spans[w][1]:spans[w + 1][0] if w + 1 < len(spans) else len(text)], kind.get(w, -1)] for w in en]
        items.append({"id": f"{b}-{toks[gi[0]][0]}-{gi[0]}", "ref": f"{ROMAN[b-1]}.{'–'.join(g['chapters'])} · {toks[gi[0]][0]}", "g": G, "e": E})
json.dump({"seed": SEED, "frame": frame, "items": items}, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
print(len(items), "of", frame, "units; no English:", sum(all(e[2] < 0 for e in i["e"]) for i in items), "; longest English", max(len(i["e"]) for i in items), "words")
