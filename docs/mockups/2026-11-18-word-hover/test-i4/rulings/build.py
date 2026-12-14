"""I.4 rulings page: the four English words John's I.4 gold puts under two units
(2026-11-23, after the Supplied restore; base = john-snap-2 via score_i4.py).

  python3 -I rulings/build.py   # writes rulings/page.html (gitignored) and rulings/items.json
"""
import json, re, sys, io, contextlib, runpy
from pathlib import Path
HERE = Path(__file__).parent; T4 = HERE.parent
sys.argv = ["x", "--db=john-snap-2"]   # the snapshot these cards were built on
with contextlib.redirect_stdout(io.StringIO()):
    S = runpy.run_path(str(T4 / "score_i4.py"))
d, G, UNITS, W, form, order, pos = S["d"], S["G"], S["UNITS"], S["W"], S["form"], S["order"], S["pos"]
unit_of = {k: u for u in UNITS for k in u}
T = lambda lit=(), loose=(), sup=(): {"lit": sorted(lit), "loose": sorted(loose), "sup": sorted(sup)}
cur = lambda u: T(*G[u])
eng = d["english"]
wpos = [(m.start(), m.end()) for m in re.finditer(r"[A-Za-z’'-]+", eng)]
assert len(wpos) == len(W)

# (card sentence: greek first/last token, english first/last word), kind, note, rows [(unit tokens, proposal)]
ITEMS = [
 (("a14.0", "a17.0", 0, 34), "Frame",
  "“The aim of politics” recasts τὴν πολιτικὴν ἐφίεσθαι (“politics aims at”): “aim” carries ἐφίεσθαι, Literal, and “the … of” is the frame "
  "built around it (rule 7), Loose for ἐφίεσθαι. Your reading also puts “the” under οὗ and “of” under τὴν πολιτικήν. "
  "Proposal: the frame under ἐφίεσθαι only. Keeping yours is allowed too: a frame built for several units may be Loose for each (rule 8).",
  [(("a15.5",), T()), (("a15.7", "a16.0"), T([26]))]),
 (("a20.2", "a22.0", 73, 97), "Frame",
  "“The account given by the common run” recasts οἱ πολλοὶ … ἀποδιδόασιν (“the many render”) as a passive: “by” belongs to that recast. "
  "Your reading has “by” Loose under both οἱ πολλοί and ἀποδιδόασιν. Proposal: under ἀποδιδόασιν only, with the rest of the frame. "
  "Keeping yours is allowed too (rule 8).",
  [(("a21.5", "a21.6"), T([89, 90], [91]))]),
 (("a26.4", "a28.5", 177, 209), "Literal",
  "οἴομαι takes the infinitive (Smyth §2018: “Verbs of thinking almost always take the infinitive”), so “that” spells out εἶναι’s construction: "
  "Literal under εἶναι (rule 2), where you have it. It also sits Loose under ᾤοντο. Proposal: drop it from ᾤοντο.",
  [(("a26.6",), T([179, 180, 181]))]),
 (("b7.4", "b9.2", 412, 447), "Literal",
  "“Them” renders τούτων (“of these”), Literal, where you have it. It also sits Supplied under ἀρχάς, from Opus’s reading: the repeat rule does "
  "not apply, since the clause has its own Greek word for it. Proposal: drop it from ἀρχάς.",
  [(("b8.2",), T([424, 425], [426, 427, 428, 429, 430]))]),
]

items, sentences = [], []
for n, ((ga, gb, ea, eb), kind, note, rows) in enumerate(ITEMS, 1):
    toks = order[pos[ga]:pos[gb] + 1]
    end = wpos[eb][1]
    while end < len(eng) and eng[end] in ".;:,·?)’”\"": end += 1
    sentences.append({"n": n, "greek": [[k, form[k]] for k in toks], "bekker": ("1095" + ga.split(".")[0]),
                      "eng": eng[wpos[ea][0]:end], "end": end, "w0": ea, "w1": eb})
    out = []
    for u, p in rows:
        assert unit_of[u[0]] == tuple(u), (u, unit_of[u[0]])
        assert all(k in toks for k in u) and all(ea <= w <= eb for k in p for w in p[k]), (n, u)
        assert p != cur(tuple(u)), ("no change", u)
        out.append({"toks": list(u), "greek": " ".join(form[k] for k in u), "now": ["+".join(u)], "yours": cur(tuple(u)), "prop": p})
    items.append({"id": f"s{n}-1", "s": n, "kind": kind, "note": note, "rows": out})

# after the proposals, every word still has an owner, and the four words have one each
own = {}
for u in UNITS:
    t = next((r["prop"] for it in items for r in it["rows"] if tuple(r["toks"]) == u), cur(u))
    for k in ("lit", "loose", "sup"):
        for w in t[k]: own.setdefault(w, set()).add(u)
assert all(w in own for w in range(len(W))), "a proposal leaves a word unlinked"
for w in (23, 25, 88, 182, 439): assert len(own[w]) == 1, (w, own[w])

data = {"snapshot": "I.4 gold (test-i4/john-snap-2)", "crib": {}, "eng": eng, "form": form, "words": [[a, b] for a, b in wpos],
        "sentences": sentences, "items": items}
tpl = (T4.parent / "test-i3" / "rulings" / "template.html").read_text().replace("I.3 Rulings", "I.4 Rulings")
(HERE / "page.html").write_text(tpl.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)))
json.dump({"items": [{"id": i["id"], "rows": [{"toks": r["toks"], "prop": r["prop"]} for r in i["rows"]]} for i in items]},
          open(HERE / "items.json", "w"), ensure_ascii=False, indent=1)
print(len(items), "cards;", [s["eng"][:40] + "…" + s["eng"][-25:] for s in sentences])
