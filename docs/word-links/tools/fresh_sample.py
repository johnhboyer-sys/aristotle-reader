"""A random draw from a corrected book, as plain text, for a reader who has not seen the corrections.

  python3 -I docs/word-links/tools/fresh_sample.py <build/dist> <book> <how many> <seed>

Each item: the Greek sentence with the unit in [[ ]], the English sentences it is linked to (or its neighbours are) with the
lit words marked L( ), l( ) or s( ) for Literal, Loose and Supplied. The output holds Ostwald's text: never commit it.
"""
import json, random, re, sys
from pathlib import Path
dist, B, N, SEED = Path(sys.argv[1]), *map(int, sys.argv[2:5])
WORD = re.compile(r"[A-Za-z’'-]+"); MARK = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]")
book, links = (json.loads((dist / p).read_text()) for p in (f"EN/book-{B:02d}.json", f"EN/word-links/ostwald-{B:02d}.json"))
toks, gaps = [], []
for s in book["segments"]:
    for l in s["greek"]:
        at = 0
        for i, t in enumerate(l["tokens"]):
            k = max(l["text"].find(t["t"], at), at)
            if toks: gaps[-1] = l["text"][at:k] if i else gaps[-1] + " "
            toks.append((s["column"] + str(l["n"]) + l.get("sub", ""), i, t["t"])); at = k + len(t["t"]); gaps.append(l["text"][at:])
index = {(a, i): n for n, (a, i, _) in enumerate(toks)}; sent, s = [], 0
for g in gaps: sent.append(s); s += bool(re.search(r"[.··;;]", g))
pool = [(g, u) for g in links["groups"] if not (B == 1 and g["chapters"][0] in "345") for u in range(len(g["units"]))]
for no, (g, u) in enumerate(random.Random(SEED).sample(pool, N), 1):
    text = " ".join(" ".join(MARK.sub("", p["text"]).strip() for sg in book["segments"] for p in sg.get("third") or [] if p["chapter"] == c) for c in g["chapters"])
    spans = [m.span() for m in WORD.finditer(text)]; es, k = [], 0
    for i, (_, y) in enumerate(spans): es.append(k); k += bool(re.search(r"[.?!]", text[y:spans[i + 1][0]])) if i + 1 < len(spans) else 0
    unit = g["units"][u]; gi = [index[(l, i)] for l, i, _ in unit[0]]; kind = {w: n for n, ws in enumerate(unit[1:]) for w, _ in ws}
    gs = {sent[n] for n in gi}; near = {w for v in g["units"] if {sent[index[(l, i)]] for l, i, _ in v[0]} & gs for ws in v[1:] for w, _ in ws}
    want = sorted({es[w] for w in kind} | {es[w] for w in near})
    gr = "".join((f"[[{t[2]}]]" if n in gi else t[2]) + gaps[n] for n, t in enumerate(toks) if sent[n] in gs)
    en = "".join((f"{'Lls'[kind[w]]}({text[a:z]})" if w in kind else text[a:z]) + text[z:spans[w + 1][0] if w + 1 < len(spans) else len(text)] for w, (a, z) in enumerate(spans) if es[w] in want)
    print(f"#{no} {'-'.join(g['chapters'])} {unit[0][0][0]}  {' … '.join(t for *_, t in unit[0])}{'' if kind else '   (NO ENGLISH LIT)'}\nGR {gr.strip()}\nEN {en.strip()}\n")
