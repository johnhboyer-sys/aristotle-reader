"""One book's corrections, from a short list into ostwald-corrections.json.

  WL_WORK=<folder with cuts/> python3 docs/word-links/tools/fix_book.py <book> <fixes.txt>

Every word that one model gave as Literal and the vote left linked to nothing goes back as Literal, unless a line below says
otherwise. A line of fixes.txt is  chapter | greek | what | words | why  with the refs and word labels read_book.py prints
(and2 = the second "and" of its sentence; and2@14 when the sentence, EN14, is not one the Greek sentence is linked to):

  2 | b27.9 | loose | is2 | …          lit, loose, sup or none
  2 | b27.9 | join | b27.10 b28.0 | …  one unit from two or more; split takes Greek words out to stand alone
  2 | b27.9 | skip | is2 |             do not put this dropped word back: it stays linked to nothing
"""
import collections, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read_book as rb
OUT = os.getcwd() + "/pipeline/data/word-links/EN/ostwald-corrections.json"
book = int(sys.argv[1]); fixes = collections.defaultdict(list)
for n, raw in enumerate(open(sys.argv[2]), 1):
    if raw.strip() and not raw.startswith("#"):
        c, g, to, words, why = [x.strip() for x in (raw.rstrip("\n") + " | ").split("|")[:5]]
        assert to in ("lit", "loose", "sup", "none", "join", "split", "skip") and words and (why or to == "skip"), (n, raw)
        fixes[c].append((n, g, to, words.split(), why))
rows, left = [], {}
chapters = [os.path.basename(f)[:-5].split("-", 2)[2] for f in glob.glob(f"{rb.P}/merged3/en-{book}-*.json")]
for c in sorted(chapters, key=lambda x: [int(y) for y in x.split("-")]):
    d, m, pos, oth = rb.load(book, c); G, E, sp = rb.sents(d); W = d["words"]; ch = d["chapters"]
    def lab(w):
        same = [x for x in range(len(W)) if E[x] == E[w] and W[x].lower() == W[w].lower()]
        return W[w] + (str(same.index(w) + 1) if len(same) > 1 else "")
    def full(n, ref):                       # 7a16.6 when the chapter has both 1106a16 and 1107a16
        hit = [g for g in pos if g[4:] == ref or g[3:] == ref]
        assert len(hit) == 1, f"line {n}: {ref} fits {hit or 'nothing'} in {c}"
        return hit[0]
    unit = {g: u for u in m for g in u["g"]}; by_s = collections.defaultdict(set)
    for u in m:
        for k in ("lit", "loose", "sup"): by_s[G[pos[u["g"][0]]]] |= {E[w] for w in u[k]}
    def find(n, g, word):
        name, _, at = word.partition("@")
        for where in ([int(at)],) if at else ({E[w] for k in ("lit", "loose", "sup") for w in unit[g][k]}, by_s[G[pos[g]]]):
            hit = [w for w in range(len(W)) if E[w] in where and lab(w) == name]
            if hit: break
        assert len(hit) == 1, f"line {n}: {word} fits {len(hit)} words of {c}"
        return hit[0]
    mine, spoken = [], set()
    for n, g, to, words, why in fixes.pop(c, []):
        g = full(n, g)
        if to in ("join", "split"): mine.append(dict(book=book, chapters=ch, greek=g, **{to: [full(n, x) for x in words]}, why=why)); continue
        ws = [find(n, g, w) for w in words]; spoken |= set(ws)
        if to != "skip": mine.append(dict(book=book, chapters=ch, greek=g, to=to, words=[[w, W[w]] for w in ws], why=why))
    used = {w for u in m for k in ("lit", "loose", "sup") for w in u[k]}; base = oth["claude-opus-5-5"]; back = set()
    for u in m:
        ws = sorted({w for g in u["g"] for w in base[g]["lit"]} - used - spoken); back |= set(ws)
        if ws: rows.append(dict(book=book, chapters=ch, greek=u["g"][0], to="lit", words=[[w, W[w]] for w in ws], why="one model gave it and the vote dropped it; read and restored"))
    rows += mine; got = back | {w for r in mine if "to" in r for w, _ in r["words"] if r["to"] != "none"}
    taken = used - {w for r in mine if r.get("to") == "none" for w, _ in r["words"]}
    rest = [f"{lab(w)}@{E[w]}" for w in range(len(W)) if w not in taken and w not in got]
    if rest: left[c] = rest
assert not fixes, f"no chapter {list(fixes)}"
old = [r for r in json.load(open(OUT))["corrections"] if r["book"] != book]
rows = sorted(old + rows, key=lambda r: r["book"])
open(OUT, "w").write('{"v":1,"work":"EN","translation":"ostwald","corrections":[\n' + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n]}\n")
new = [r for r in rows if r["book"] == book]; restored = sum(len(r["words"]) for r in new if "vote dropped" in r["why"])
print(len(new), "rows;", restored, "words put back;", collections.Counter(r.get("to") or ("join" if "join" in r else "split") for r in new if "vote dropped" not in r["why"]), "\nstill linked to nothing:", left)
