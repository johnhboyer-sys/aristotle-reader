"""Write the brief for an independent, source-checked review of John's I.3 reading.

  python3 -I rulings/codex_brief.py   # writes rulings/codex-brief.md (gitignored: holds Ostwald's text)
"""
import json, sys, runpy, io, contextlib
from pathlib import Path

HERE = Path(__file__).parent
sys.argv = ["x", "john-snap-3"]
with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"))
d, W, form = B["d"], B["W"], B["form"]
R = B["R"]
lab = lambda t: " | ".join(f"{k}: " + " ".join(f"{W[i]}[{i}]" for i in t[k]) for k in ("lit", "loose", "sup") if t[k]) or "(no English)"

out = []
out.append(f"""# Independent Greek review of an alignment, checked against sources

You are a Greek philologist reviewing a word alignment of Aristotle, Nicomachean Ethics I.3
(1094b11–1095a13), Greek against Martin Ostwald's English translation (1962). John Boyer made the
alignment by hand. Claude (another model) reviewed it and proposed 52 changes. Your job is an
independent review: **every claim you make about grammar or meaning must rest on a source you open
in this run, quoted.** Answers from memory alone are worthless here; if you cannot find a source,
say "unsourced".

## Sources (local files; read them with grep, sed, python — do not modify them)

- Smyth, *Greek Grammar*: `/Users/johnboyer/Developer/grammars/data/smyth/sections.jsonl`, one JSON
  object per line: `n` (section number), `head`, `path`, `html`. Cite as `Smyth §n` and give the URL
  `https://grammata.pages.dev/smyth/n`.
- Goodwin, *Moods and Tenses*: `/Users/johnboyer/Developer/grammars/data/goodwin-gmt/sections.jsonl`,
  same shape. Cite as `GMT §n`.
- LSJ: `/Applications/Diogenes.app/Contents/dependencies/data/grc.lsj.xml` (110 MB, not one XML
  document; each entry is a `<div2 ... key="BETACODE" ...>` element, e.g. τύπος is `key="tu/pos"`,
  and the Greek headword appears in the entry text). Find an entry with grep and print only that
  entry. Cite as `LSJ s.v. <lemma>` with the sense you rely on.
- Quotes: at most 15 words each.

## The labels (John's definitions; apply them, don't argue with them)

- **Literal**: the English word means what the Greek word means, including grammar spelled out
  (a case shown by an English preposition, a tense by an auxiliary, an infinitive's "to", a pronoun
  that only spells out a finite verb's person ending).
- **Loose**: a phrasing that does not match the literal Greek (a paraphrase, another verb, a recast
  construction).
- **Supplied**: English added, with the verb or the context as its basis, to make the English
  complete where a literal rendering would be ungrammatical (an added subject of a word that has no
  person, a repeated word in an ellipsis, a noun the Greek leaves understood).
- An English word belongs to one Greek unit. One frame serving two coordinated phrases (e.g.
  "Problems of what is noble and just") may be shared, as Loose on both.
- **Units**: an article and its noun/adjective are one unit; τε … καί, μέν … δέ, εἰ … καί are units;
  Claude proposes that a preposition and its object be one unit too (John has not ruled).

## Output

Write one JSON file, `docs/mockups/2026-11-18-word-hover/test-i3/rulings/codex-review.json`
(relative to the repository root; create only this file, edit nothing else):

```json
{{"items": [{{"id": "s6-4", "verdict": "proposal|john|neither|split",
             "rows": [{{"tokens": ["b20.6"], "lit": [127], "loose": [], "sup": []}}],
             "reason": "one or two sentences",
             "sources": [{{"ref": "LSJ s.v. τύπος", "url": "", "quote": "in outline, in general"}}]}}],
 "new": [{{"tokens": ["b13.1"], "lit": [], "loose": [], "sup": [], "reason": "...", "sources": [...]}}]}}
```

- `items`: one entry for each of the 52 findings below, same `id`. `verdict`: `proposal` (Claude is
  right), `john` (John's reading stands), `split` (right on some rows, wrong on others), or `neither`.
  For `split` and `neither`, give `rows` with the reading you'd put (English word numbers as in the
  text below); otherwise `rows` may be empty.
- `new`: anything wrong in John's reading that no finding covers. Only with a source.
- Success: valid JSON; 52 `items`, ids matching; every item and every `new` entry has at least one
  source with a quote, or says "unsourced" in `reason`.

## Notation

English words are given as `word[n]`, n being the word's number in Ostwald's English (0–437).
Token ids are Bekker line + position (`b20.6` = 1094b20, 7th word; `a3.1` = 1095a3, 2nd word).
""")

for s in B["sentences"]:
    out.append(f"\n## Sentence {s['n']} ({s['bekker']})\n")
    out.append("Greek: " + " ".join(f"{f}[{k}]" for k, f in s["greek"]))
    out.append("\nOstwald: " + " ".join(f"{W[i]}[{i}]" for i in range(s["w0"], s["w1"] + 1)))
    toks = {k for k, _ in s["greek"]}
    out.append("\nJohn's reading, unit by unit:")
    for u in R["scope"]:
        if u[0] in toks:
            t = {"lit": sorted(R["G_lit"][u]), "loose": sorted(R["G_lo"][u] - R["G_sup"][u]), "sup": sorted(R["G_sup"][u])}
            out.append(f"- {'+'.join(u)} {' '.join(form[k] for k in u)}: {lab(t)}")
    items = [i for i in B["items"] if i["s"] == s["n"]]
    if items:
        out.append("\nClaude's findings:")
        for it in items:
            out.append(f"\n**{it['id']}** ({it['kind']}). {it['note']}")
            for r in it["rows"]:
                now = " · ".join(r["now"])
                out.append(f"- {'+'.join(r['toks'])} {r['greek']} (units now: {now})\n  - John: {lab(r['yours'])}\n  - Claude: {lab(r['prop'])}")
(HERE / "codex-brief.md").write_text("\n".join(out) + "\n")
print("wrote", HERE / "codex-brief.md", sum(1 for _ in out))
