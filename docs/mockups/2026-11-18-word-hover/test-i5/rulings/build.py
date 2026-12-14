"""I.5 check page (2026-11-23): places in John's I.5 reading worth a second look before
scoring (one unlinked word, words placed twice, one unit his own rules would join, and
consistency with his I.4 rulings). Base = john-snap-1 via score_i5.py.

  python3 -I rulings/build.py          # writes rulings/page.html (gitignored) and items.json
  python3 -I rulings/build.py --brief  # writes rulings/codex-brief.md (gitignored) for Codex's sourced review
"""
import json, re, sys, io, contextlib, runpy
from pathlib import Path
HERE = Path(__file__).parent; T5 = HERE.parent
BRIEF = "--brief" in sys.argv
sys.argv = ["x", "--db=john-snap-1"]   # the snapshot these cards were built on
S = runpy.run_path(str(T5 / "score_i5.py"))
d, G, UNITS, W, form, order, pos = S["d"], S["G"], S["UNITS"], S["W"], S["form"], S["order"], S["pos"]
unit_of = {k: u for u in UNITS for k in u}
T = lambda lit=(), loose=(), sup=(): {"lit": sorted(lit), "loose": sorted(loose), "sup": sorted(sup)}
cur = lambda toks: (lambda us: T(*(set().union(*(G[u][i] for u in us)) for i in range(3))))(list(dict.fromkeys(unit_of[k] for k in toks)))
eng = d["english"]
wpos = [(m.start(), m.end()) for m in re.finditer(r"[A-Za-z’'-]+", eng)]

ITEMS = [
 ("Frame", "“To” (3) is Loose under both Ἡμεῖς λέγωμεν (“to return to”) and ὅθεν (“to the point”). Proposal: under ὅθεν only, "
  "with “the point”, since “to the point from which” renders ὅθεν (“whence”). The two units are not coordinated, so rule 8’s shared frames do not apply.",
  [(("b14.0", "b14.2"), T([], [1, 2]))]),
 ("Not linked", "“With” (43) is linked to nothing. “Identify … with” is the frame Ostwald builds for ὑπολαμβάνειν, where you have "
  "“identify” Loose. Proposal: “with” Loose under ὑπολαμβάνειν too.",
  [(("b16.0",), T([], [17, 41, 43]))]),
 ("Consistency", "οἱ πολλοί is “the many”, and LSJ also gives “the people, the commonalty”. In I.4 you ruled “the common run” as "
  "“the common” Literal and “run” Loose. Here “The common run of people” is all Literal, twice. Proposal, to match I.4: “The common … people” "
  "Literal, “run of” Loose.",
  [(("b16.1", "b16.3"), T([32, 33, 36], [34, 35])), (("b19.4", "b19.7"), T([76, 77, 80], [78, 79]))]),
 ("Join", "διά takes the articular infinitive τὸ … ὁμοιοπαθεῖν as its object (Smyth §2034 b, the accusative articular infinitive "
  "“after prepositions”). Your rule makes a preposition and its object one unit, the object’s article included. Proposal: join διά with "
  "τὸ … ὁμοιοπαθεῖν; “because” Literal for the unit with “share the feelings”. πολλοὺς τῶν ἐν ταῖς ἐξουσίαις, standing between, stays separate.",
  [(("b21.3", "b21.4", "b22.0"), T([102, 108, 109, 110]))]),
 ("Placed twice", "“A man’s own possession” for οἰκεῖόν τι. You have “possession” Literal under οἰκεῖον and Supplied under τι, and "
  "“a” Loose under οἰκεῖον and Literal under τι. LSJ οἰκεῖος: “one’s own”. Proposal: οἰκεῖον gets “own” Literal and “man’s” Loose; "
  "τι keeps “a” Literal and “possession” Supplied (a specific noun for what τι leaves open, rule 5).",
  [(("b26.0",), T([174], [173]))]),
 ("Placed twice", "“To” (249) is Loose under both δὲ καί (“go so far as to”) and ὑπολάβοι (“to … as”). ὑπολάβοι is an optative, "
  "not an infinitive, so “to” comes from the frame “go so far as to”. Proposal: keep it under δὲ καί only.",
  [(("b31.5",), T([250], [255]))]),
 ("Placed twice", "“And while in addition undergoing the greatest sufferings and misfortunes.” You have “undergoing” as a frame "
  "shared by κακοπαθεῖν and ἀτυχεῖν, but “while” Loose under ἀτυχεῖν and Supplied under πρὸς τούτοις. Proposal: “while undergoing” "
  "as one frame, Loose for both infinitives (rule 8); πρὸς τούτοις keeps “in addition”.",
  [(("b33.8", "b33.9"), T([], [289, 290])), (("a1.0",), T([294], [288, 291]))]),
 ("Loose", "εἴρηται is the perfect passive of εἴρω “say, speak, tell” (LSJ): “has been said”. “Treated” is another verb, so Loose by "
  "your definition; “has been” stays Literal, spelling out the perfect passive.",
  [(("a4.0",), T([321, 322], [324]))]),
]

def span(toks, words):
    """Greek: the whole Bekker lines of the tokens; English: the sentence(s) around the words."""
    lines = {k.split(".")[0] for k in toks}
    g = [k for k in order if k.split(".")[0] in lines]
    a, b = min(words), max(words)
    s = eng.rfind(".", 0, wpos[a][0]); s = 0 if s < 0 else s + 1
    e = eng.find(".", wpos[b][1]); e = len(eng) if e < 0 else e + 1
    w0 = next(i for i, (x, _) in enumerate(wpos) if x >= s); w1 = max(i for i, (x, _) in enumerate(wpos) if x < e)
    return g, w0, w1, eng[wpos[w0][0]:e].strip()

items, sentences = [], []
for n, (kind, note, rows) in enumerate(ITEMS, 1):
    toks = [k for u, _ in rows for k in u]
    words = [w for u, p in rows for k in ("lit", "loose", "sup") for w in p[k] + cur(u)[k]]
    g, w0, w1, text = span(toks, words)
    sentences.append({"n": n, "greek": [[k, form[k]] for k in g], "bekker": ("1096" if g[0][0] == "a" else "1095") + g[0].split(".")[0],
                      "eng": text, "end": 0, "w0": w0, "w1": w1})
    out = []
    for u, p in rows:
        assert p != cur(u) or len({unit_of[k] for k in u}) > 1, ("no change", u)
        out.append({"toks": list(u), "greek": " ".join(form[k] for k in u),
                    "now": list(dict.fromkeys("+".join(unit_of[k]) for k in u)), "yours": cur(u), "prop": p})
    items.append({"id": f"s{n}-1", "s": n, "kind": kind, "note": note, "rows": out})

# the proposals leave every word linked and the double-placed words single
own = {}
prop_of = {k: r["prop"] for it in items for r in it["rows"] for k in r["toks"]}
joined = {k: tuple(r["toks"]) for it in items for r in it["rows"] for k in r["toks"]}
for u in UNITS:
    us = joined.get(u[0], u); t = prop_of.get(u[0]) or cur(u)
    for k in ("lit", "loose", "sup"):
        for w in t[k]: own.setdefault(w, set()).add(us)
assert all(w in own for w in range(len(W))), [w for w in range(len(W)) if w not in own]
for w in (3, 43, 172, 175, 249): assert len(own[w]) == 1, (w, own[w])
assert own[288] == own[291] == {("a1.0",), ("a1.2",)}, (own[288], own[291])   # "while undergoing": one frame for both infinitives

lab = lambda t: " | ".join(f"{k}: " + " ".join(f"{W[i]}[{i}]" for i in t[k]) for k in ("lit", "loose", "sup") if t[k]) or "(no English)"
if BRIEF:
    out_path = "docs/mockups/2026-11-18-word-hover/test-i5/rulings/codex-review.json"
    B = [f"""# Independent Greek review of proposed changes to an alignment, checked against sources

You are a Greek philologist. The text is Aristotle, Nicomachean Ethics I.5 (1095b14–1096a10), Greek against Martin
Ostwald's English (1962). John Boyer aligned it by hand and is unsure of some readings. Claude (another model) proposes
{len(items)} changes. Review each independently: **every claim about grammar or meaning must rest on a source you open in this
run, quoted.** If you cannot find a source, say "unsourced". Run no model; edit no file except the one output.

## Sources (local files; read with grep, sed, python; do not modify them)
- Smyth: `/Users/johnboyer/Developer/grammars/data/smyth/sections.jsonl` (one JSON object per line: n, head, html). Cite `Smyth §n`.
- Goodwin, Moods and Tenses: `/Users/johnboyer/Developer/grammars/data/goodwin-gmt/sections.jsonl`. Cite `GMT §n`.
- LSJ: `/Applications/Diogenes.app/Contents/dependencies/data/grc.lsj.xml` (entries are `<div2 ... key="BETACODE">`; grep the key and
  print only that entry). Cite `LSJ s.v. <lemma>`.
- Quotes: at most 15 words each, copied exactly from the source text.

## The rules (John's; apply them, don't argue with them)
- **Literal**: the English means what the Greek means, including grammar spelled out (a case shown by a preposition, an auxiliary,
  "to" with an infinitive, a pronoun for a finite verb's person ending, an English article in the noun phrase). "Man/person" for a
  masculine substantive and a plain "thing(s)" for a neuter are Literal; a more specific noun the context supplies is Supplied.
- **Loose**: a phrasing that does not match the literal Greek: another verb, a paraphrased preposition, a sense the word lacks,
  added sense, a recast construction. When the part of speech changes, the word carrying the meaning stays Literal and its frame is Loose.
  An English idiom that means the same as the Greek may stay Literal (his ruling on I.2).
- **Supplied**: English added to complete the English: an added subject, an omitted verb, a noun the context leaves understood.
- Units: article + noun; a preposition with its object, the object's article included; words whose meaning belongs together.
- One English word belongs to one unit, except a frame or Supplied word shared by coordinated units (rule 8).
- Every English word belongs to some unit.

## Output
Write one JSON file, `{out_path}` (relative to the repository root; create only this file):
```json
{{"items": [{{"id": "s1-1", "verdict": "proposal|john|neither|split",
             "rows": [{{"tokens": ["b14.0", "b14.2"], "lit": [], "loose": [1, 2], "sup": []}}],
             "reason": "one or two sentences", "sources": [{{"ref": "LSJ s.v. ὅθεν", "url": "", "quote": "..."}}]}}], "new": []}}
```
- `proposal` = Claude right; `john` = John's reading stands; `split`/`neither`: give `rows` with your reading, the card's tokens only.
- Check Claude's quoted sources too; if a note misquotes, say so in `reason`.
- Success: valid JSON, {len(items)} items with matching ids, each with a quoted source or "unsourced" in its reason.

## Notation
English words are `word[n]`, n its number in Ostwald's English (0–{len(W) - 1}). Token ids are Bekker line + position (`b14.3` = 1095b14,
4th word; `a4.0` = 1096a4, 1st word).
"""]
    for it, s in zip(items, sentences):
        B.append(f"\n## {it['id']} ({it['kind']})\n\nGreek: " + " ".join(f"{f}[{k}]" for k, f in s["greek"]))
        B.append("\nOstwald: " + " ".join(f"{W[i]}[{i}]" for i in range(s["w0"], s["w1"] + 1)))
        B.append("\nJohn's reading of the nearby units:")
        for u in dict.fromkeys(unit_of[k] for k, _ in s["greek"]):
            B.append(f"- {'+'.join(u)} {' '.join(form[k] for k in u)}: {lab(T(*G[u]))}")
        B.append(f"\nClaude's proposal: {it['note']}")
        for r in it["rows"]:
            B.append(f"- {'+'.join(r['toks'])} {r['greek']} (units now: {' · '.join(r['now'])})\n  - John: {lab(r['yours'])}\n  - Claude: {lab(r['prop'])}")
    (HERE / "codex-brief.md").write_text("\n".join(B) + "\n"); print("wrote codex-brief.md"); sys.exit()

CX = HERE / "codex-review.json"
if CX.exists():
    cx = {e["id"]: e for e in json.loads(CX.read_text())["items"]}
    assert set(cx) == {i["id"] for i in items}, "Codex ids differ"
    for it in items:
        e = cx[it["id"]]
        rows = [{"toks": r["tokens"], "greek": " ".join(form[k] for k in r["tokens"]),
                 "now": list(dict.fromkeys("+".join(unit_of[k]) for k in r["tokens"])), "yours": cur(tuple(r["tokens"])),
                 "prop": {k: sorted(set(r.get(k, []))) for k in ("lit", "loose", "sup")}} for r in e.get("rows", [])]
        srcs = [{"ref": x["ref"], "quote": x["quote"],
                 "url": (f"https://grammata.pages.dev/smyth/{m.group(1)}" if (m := re.search(r"Smyth\s*§?\s*(\d+)", x["ref"])) else "")}
                for x in e.get("sources", [])]
        it["codex"] = {"verdict": e["verdict"], "reason": e["reason"], "sources": srcs, "rows": rows}
data = {"snapshot": "I.5 (test-i5/john-snap-1)", "crib": {}, "eng": eng, "form": form, "words": [[a, b] for a, b in wpos],
        "sentences": sentences, "items": items}
tpl = (T5.parent / "test-i3" / "rulings" / "template.html").read_text().replace("I.3 Rulings", "I.5 Check")
(HERE / "page.html").write_text(tpl.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)))
json.dump({"items": [{"id": i["id"], "rows": [{"toks": r["toks"], "prop": r["prop"]} for r in i["rows"]],
                      "codex": [{"toks": r["toks"], "prop": r["prop"]} for r in (i.get("codex") or {}).get("rows", [])]} for i in items]},
          open(HERE / "items.json", "w"), ensure_ascii=False, indent=1)
print(len(items), "cards", "(with Codex)" if CX.exists() else "(no Codex review yet)")
