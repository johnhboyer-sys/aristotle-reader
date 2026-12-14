"""Brief for Codex's source-checked review of the I.2 round-3 cards.

  python3 -I rulings-i2/codex_brief_r3.py   # writes rulings-i2/codex-brief-r3.md (gitignored: holds Rackham's text)
"""
import runpy, io, contextlib, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.argv = ["x", "--round3"]
with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"))
W, form, G2 = B["W"], B["form"], B["gold2"]
lab = lambda t: " | ".join(f"{k}: " + " ".join(f"{W[i]}[{i}]" for i in sorted(t[k])) for k in ("lit", "loose", "sup") if t[k]) or "(no English)"
items = B["items"]; n = len(items)
out_path = "docs/mockups/2026-11-18-word-hover/test-i3/rulings-i2/codex-review-r3.json"
out = [f"""# Independent Greek review of proposed changes to an alignment, checked against sources

You are a Greek philologist. The text is Aristotle, Nicomachean Ethics I.2 (1094a18–b11), Greek against
H. Rackham's English (Loeb, 1926). John Boyer aligned it by hand and has brought it up to the rules below
in rounds of rulings. Claude (another model) proposes {n} more changes: places where three models, working
under the rules, all read as Loose or Supplied what John's reading has as Literal. Review each independently:
**every claim about grammar or meaning must rest on a source you open in this run, quoted.** If you cannot
find a source, say "unsourced". Do not run any model and do not edit any file except the one output.

## Sources (local files; read with grep, sed, python; do not modify them)

- Smyth: `/Users/johnboyer/Developer/grammars/data/smyth/sections.jsonl` (one JSON object per line: n, head,
  html). Cite `Smyth §n`, URL `https://grammata.pages.dev/smyth/n`.
- Goodwin, Moods and Tenses: `/Users/johnboyer/Developer/grammars/data/goodwin-gmt/sections.jsonl`. Cite `GMT §n`.
- LSJ: `/Applications/Diogenes.app/Contents/dependencies/data/grc.lsj.xml` (each entry a `<div2 ... key="BETACODE">`
  element; grep the key and print only that entry). Cite `LSJ s.v. <lemma>`.
- Quotes: at most 15 words each, copied exactly from the source text.

## The rules (John's; apply them, don't argue with them)

- **Literal**: the English means what the Greek means, including grammar spelled out (a case shown by a
  preposition, an auxiliary, "to" with an infinitive, a pronoun for a finite verb's person ending, the
  conjunction that turns a participle into a clause, "would/must/will" for ἄν, an English article in the
  noun phrase). "Man/person" for a masculine substantive and a plain "things" for a neuter are Literal.
- **Loose**: a phrasing that does not match the literal Greek: another verb, a paraphrased preposition, a
  preposition made into a noun, a sense the word lacks, added sense, a recast construction. When the
  translator changes the part of speech, the word that carries the meaning stays Literal and the frame built
  around it is Loose.
- **Supplied**: English added to make the English complete: a subject of a word with no person ending or a
  noun subject named for a finite verb; a verb the Greek leaves out; a noun the context leaves understood.
  English repeated in a clause that borrows another clause's verb or predicate goes, as Supplied, under the
  Greek word it repeats (ruled 2026-11-23).
- One English word belongs to one unit, except a frame or Supplied word shared by coordinated units.

## Output

Write one JSON file, `{out_path}` (relative to the repository root; create only this file):

```json
{{"items": [{{"id": "s2-1", "verdict": "proposal|john|neither|split",
             "rows": [{{"tokens": ["a22.5"], "lit": [], "loose": [79, 80], "sup": []}}],
             "reason": "one or two sentences",
             "sources": [{{"ref": "Smyth §2651", "url": "", "quote": "..."}}]}}],
 "new": []}}
```

- `items`: one per card below, same id. `proposal` = Claude right; `john` = John's reading stands; `split` /
  `neither`: give `rows` with your reading (word numbers as below), for the card's tokens only.
- Check Claude's sourced claims in the notes too; if a note misquotes LSJ or Smyth, say so in `reason`.
- `new`: leave empty.
- Success: valid JSON, {n} items with matching ids, each with a quoted source or "unsourced" in its reason.

## Notation
English words are `word[n]`, n its number in Rackham's English (0–390). Token ids are Bekker line + position
(`a22.5` = 1094a22, 6th word).
"""]
for s in B["sentences"]:
    its = [i for i in items if i["s"] == s["n"]]
    if not its: continue
    out.append(f"\n## Sentence {s['n']} ({s['bekker']})\n")
    out.append("Greek: " + " ".join(f"{f}[{k}]" for k, f in s["greek"]))
    out.append("\nRackham: " + " ".join(f"{W[i]}[{i}]" for i in range(s["w0"], s["w1"] + 1)))
    toks = {k for k, _ in s["greek"]}
    out.append("\nJohn's reading, unit by unit:")
    for u in G2.UNITS:
        if u[0] in toks:
            g = G2.GOLD[u]
            out.append(f"- {'+'.join(u)} {' '.join(form[k] for k in u)}: {lab({'lit': g[0], 'loose': g[1], 'sup': g[2]})}")
    out.append("\nClaude's proposals:")
    for it in its:
        out.append(f"\n**{it['id']}** ({it['kind']}). {it['note']}")
        for r in it["rows"]:
            out.append(f"- {'+'.join(r['toks'])} {r['greek']}\n  - John: {lab(r['yours'])}\n  - Claude: {lab(r['prop'])}")
(HERE / "codex-brief-r3.md").write_text("\n".join(out) + "\n")
print("wrote codex-brief-r3.md,", n, "cards")
