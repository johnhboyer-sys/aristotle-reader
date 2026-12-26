"""One book's check page: 40 Greek units drawn at random, each in its passage, every Greek word tappable.

  python3 -I docs/word-links/tools/sample_page.py <build/dist> <out.html> <book>

The draw is production/sample-site-check.py's: seed 20261224 + book, 40 units from every unit of the book in file order
(I.3-I.5 left out, corrected by hand), so the ids and the words match an earlier page of the same book. The cards are then
shuffled with the same seed. The page holds Ostwald's text, so the output is never committed; sample-page.html is the template.

A card shows whole sentences, at least three Greek lines each side of the unit, and the English sentences they are linked to.
The word card follows shared/components/WordPopup.svelte: one card per dictionary entry, less likely readings last.
"""
import json, random, re, sys
from pathlib import Path

dist, out, B = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
SEED, COUNT, AROUND = 20261224 + B, 40, 3
WORD = re.compile(r"[A-Za-z’'-]+"); MARK = re.compile(r"\[\^[^\]]+\]|\[\[[^\]]+\]\]"); ROMAN = "I II III IV V VI VII VIII IX X".split()
load = lambda p: json.loads((dist / p).read_text())
book, links = load(f"EN/book-{B:02d}.json"), load(f"EN/word-links/ostwald-{B:02d}.json")
analyses, heads, lemmata = load("EN/analyses.json"), load("lsj-heads.json"), load("lemmata.json")

# ---- the Greek: every word of the book, the text after it, its line and its sentence
toks, gaps, line_of, line_ids = [], [], [], []
for s in book["segments"]:
    for l in s["greek"]:
        lid, at = s["column"] + str(l["n"]) + l.get("sub", ""), 0
        line_ids.append(lid)
        for i, t in enumerate(l["tokens"]):
            k = l["text"].find(t["t"], at)
            if k < 0: k = at
            if toks and at <= k and i: gaps[-1] = l["text"][at:k]
            elif toks: gaps[-1] += " "
            toks.append((lid, i, t["t"], t["k"])); line_of.append(len(line_ids) - 1)
            at = k + len(t["t"]); gaps.append(l["text"][at:])
index = {(a, i): n for n, (a, i, *_) in enumerate(toks)}
sent, s = [], 0
for g in gaps:
    sent.append(s); s += bool(re.search(r"[.··;;]", g))

# ---- the English: the groups run on, so a passage can cross a chapter's edge
en, en_sent, units, draw, es = [], [], [], [], 0
for g in links["groups"]:
    text = " ".join(" ".join(MARK.sub("", p["text"]).strip() for sg in book["segments"] for p in sg.get("third") or [] if p["chapter"] == c) for c in g["chapters"])
    spans, base = [m.span() for m in WORD.finditer(text)], len(en)
    for i, (x, y) in enumerate(spans):
        gap = text[y:spans[i + 1][0]] if i + 1 < len(spans) else text[y:] + "\n"
        en.append([text[x:y], gap]); en_sent.append(es); es += bool(re.search(r"[.?!\n]", gap)) if i + 1 < len(spans) else 1
    for u, unit in enumerate(g["units"]):
        for ws in unit[1:]:
            for w, t in ws: assert en[base + w][0] == t, (g["chapters"], w, t)
        if not (B == 1 and g["chapters"][0] in ("3", "4", "5")): draw.append((g, u, len(units)))
        units.append([[index[(l, i)] for l, i, _ in unit[0]], *[[base + w for w, _ in ws] for ws in unit[1:]]])
unit_of = {n: k for k, u in enumerate(units) for n in u[0]}
assert len(unit_of) == len(toks), "a Greek word is in no unit"

# ---- the word card
NOTES = json.loads((Path(__file__).parent / "word-card-notes.json").read_text())   # what the site's data leaves blank
ORDER = "noun verb adj article pronoun adverb prep conj particle exclam numeral letter".split()
NAMES = {"adj": "adjective", "prep": "preposition", "conj": "conjunction", "exclam": "interjection"}
DIALECTS = "attic epic doric ionic aeolic homeric".split()
def split_parse(p):
    p = (p or "").strip(); m = re.search(r"\(([^)]*)\)\s*$", p); named = [w for w in m[1].split() if w in DIALECTS] if m else []
    if not named: return p, ""
    return p[:m.start()].strip(), "" if "attic" in named else named[0] + " only" if len(named) == 1 else " ".join(named)
def no_indecl(t):
    if not re.search(r"\bindeclform\b", t): return t.strip()
    return " ".join(w for w in re.sub(r"[()]", " ", re.sub(r"\bindeclform\b\s*(\([^)]*\)|[^\s()]+)?", " ", t)).split() if w != "attic")
unnamed = set()
def word_cards(key, form):
    cards = {}
    if key not in analyses: return NOTES["forms"].get(form, [])
    for a in analyses[key]:
        if NOTES["heads"].get(a["lemma"]) == "": continue            # a spelling the analyser invented (δια-ὡρίζω)
        keys = a.get("lsj") or [""]; exact = len(keys) == 1; page = a.get("page")
        for k in keys:
            cid = "page:" + page if page else k or "lemma:" + a["lemma"]
            if cid not in cards:
                head = (lemmata.get(page) or {}).get("head") if page else (heads.get(k) or {}).get("head") or (lemmata.get(k) or {}).get("head")
                if not head: head = NOTES["heads"].get(a["lemma"])
                if not head: unnamed.add(a["lemma"]); head = a["lemma"]
                cards[cid] = dict(head=head, key=k or a["lemma"], hom="" if page else (heads.get(k) or {}).get("hom", ""), gloss=a.get("gloss", ""), exact=exact,
                                  name=a["lemma"].startswith("*"), rows=[], pos=[], unlikely=True)
            c, gl = cards[cid], a.get("gloss", "")
            if exact:
                if gl: c["gloss"] = gl
                elif not c["exact"]: c["gloss"] = ""
                c["exact"] = True
            elif not c["exact"] and not c["gloss"]: c["gloss"] = gl
            said = re.findall(r"\b(noun|adverb|article|pronoun|prep|conj|particle|exclam|numeral)\b", a.get("parse") or "") if "indeclform" in (a.get("parse") or "") else []
            c["pos"] += a.get("pos") or said
            if not a.get("unlikely"): c["unlikely"] = False
            t, d = split_parse(a.get("parse")); t = no_indecl(t)
            if (t or d) and (t, d) not in c["rows"]: c["rows"].append((t, d))
    cs = list(cards.values()); mixed = any(c["unlikely"] for c in cs) and not all(c["unlikely"] for c in cs)
    cs.sort(key=lambda c: mixed and c["unlikely"])
    cls = lambda pos: " and ".join(NAMES.get(p, p) for p in sorted(set(pos), key=lambda p: ORDER.index(p) if p in ORDER else 99))
    made = [[c["head"], c["hom"], c["gloss"] or NOTES["glosses"].get(re.sub(r"[_^]", "", c["key"]), "") or ("proper name" if c["name"] else ""), cls(c["pos"]), [" ".join(filter(None, r)) for r in c["rows"]], int(mixed and c["unlikely"])] for c in cs]
    return [c for i, c in enumerate(made) if c[:1] + c[2:] not in [m[:1] + m[2:] for m in made[:i]]]     # LSJ's two κατά entries say the same here

# ---- the cards
lex, lex_at, items = [], {}, []
rng = random.Random(SEED)
for g, u, k in rng.sample(draw, COUNT):
    gi = units[k][0]
    lo, hi = min(gi), max(gi)
    first, last = max(0, line_of[lo] - AROUND), min(len(line_ids) - 1, line_of[hi] + AROUND)
    a = next(n for n in range(len(toks)) if line_of[n] >= first); z = max(n for n in range(len(toks)) if line_of[n] <= last)
    gr = [n for n in range(len(toks)) if sent[a] <= sent[n] <= sent[z]]
    shown = sorted({unit_of[n] for n in gr})
    inside = [j for j in shown if set(units[j][0]) <= set(gr)]
    ws = [w for j in inside for kind in units[j][1:] for w in kind]
    es_lo, es_hi = min(en_sent[w] for w in ws), max(en_sent[w] for w in ws)
    er = [w for w in range(len(en)) if es_lo <= en_sent[w] <= es_hi]
    G, seen, prev = [], {n: i for i, n in enumerate(gr)}, None
    for n in gr:
        key = toks[n][3]
        if key not in lex_at: lex_at[key] = len(lex); lex.append(word_cards(key, toks[n][2]))
        G.append([toks[n][2], gaps[n], shown.index(unit_of[n]), lex_at[key], line_ids[line_of[n]] if line_of[n] != prev else 0]); prev = line_of[n]
    U = []
    for j in shown:
        kinds = [[w - er[0] for w in ws if er[0] <= w <= er[-1]] for ws in units[j][1:]]
        U.append([[seen[n] for n in units[j][0] if n in seen], *kinds, sum(map(len, units[j][1:])) - sum(map(len, kinds))])
    items.append({"id": f"b{B}-{B}-{toks[gi[0]][0]}-{gi[0]}", "ref": f"{ROMAN[B-1]}.{'–'.join(g['chapters'])} · {toks[gi[0]][0]}",
                  "k": shown.index(k), "g": G, "e": [en[w] for w in er], "u": U})
random.Random(SEED).shuffle(items)

scope = " outside your chapters 3 to 5" if B == 1 else ""
data = json.dumps({"items": items, "lex": lex}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
page = (Path(__file__).parent / "sample-page.html").read_text()
for name, value in {"BOOK": ROMAN[B - 1], "FRAME": f"{len(draw):,}", "SCOPE": scope, "SEED": str(SEED), "DATA": data}.items(): page = page.replace("{{" + name + "}}", value)
out.write_text(page)
q = lambda f: "/".join(str(sorted(map(f, items))[i]) for i in (0, COUNT // 2, COUNT - 1))
print(f"Book {B}: {COUNT} of {len(draw)} units; Greek words per card {q(lambda i: len(i['g']))} (fewest/middle/most), English {q(lambda i: len(i['e']))}")
print("no dictionary card:", sorted({t[0] for i in items for t in i["g"] if not lex[t[3]]}), "; no head found:", sorted(unnamed))
print("no definition on any likely card:", sorted({t[0] for i in items for t in i["g"] if not any(c[2] for c in lex[t[3]] if not c[5])}), "; units reaching outside the passage:", sum(u[4] > 0 for i in items for u in i["u"]))
