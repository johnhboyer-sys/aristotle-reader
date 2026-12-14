"""Brief for Codex's source-checked review of the I.2 rulings cards.

  python3 -I rulings-i2/codex_brief.py   # writes rulings-i2/codex-brief.md (gitignored: holds Rackham's text)
"""
import runpy, io, contextlib, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.argv = ["x"]
with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"))
W, form, SJ = B["W"], B["form"], B["SJ"]
lab = lambda t: " | ".join(f"{k}: " + " ".join(f"{W[i]}[{i}]" for i in t[k]) for k in ("lit", "loose", "sup") if t[k]) or "(no English)"
n = len(B["items"])
out = [f"""# Independent Greek review of proposed changes to an alignment, checked against sources

You are a Greek philologist. The text is Aristotle, Nicomachean Ethics I.2 (1094a18–b11), Greek against
H. Rackham's English (Loeb, 1926). John Boyer aligned it by hand on 18 November, before he set the
rules below. Claude (another model) proposes {n} changes to bring it up to those rules. Review each
independently: **every claim about grammar or meaning must rest on a source you open in this run,
quoted.** If you cannot find a source, say "unsourced".

## Sources (local files; read with grep, sed, python; do not modify them)

- Smyth: `/Users/johnboyer/Developer/grammars/data/smyth/sections.jsonl` (one JSON object per line: n, head,
  html). Cite `Smyth §n`, URL `https://grammata.pages.dev/smyth/n`.
- Goodwin, Moods and Tenses: `/Users/johnboyer/Developer/grammars/data/goodwin-gmt/sections.jsonl`. Cite `GMT §n`.
- LSJ: `/Applications/Diogenes.app/Contents/dependencies/data/grc.lsj.xml` (each entry a `<div2 ... key="BETACODE">`
  element; grep the key and print only that entry). Cite `LSJ s.v. <lemma>`.
- Quotes: at most 15 words each.

## The rules (John's; apply them, don't argue with them)

- **Literal**: the English means what the Greek means, including grammar spelled out (a case shown by a
  preposition, an auxiliary, "to" with an infinitive, a pronoun for a finite verb's person ending, the
  conjunction that turns a participle into a clause, "would/must/will" for ἄν). "Man/person" for a
  masculine substantive and a plain "things" for a neuter are Literal.
- **Loose**: a phrasing that does not match the literal Greek: another verb, a paraphrased preposition, a
  preposition made into a noun, a sense the word lacks, added sense, a recast construction (e.g. active made
  passive).
- **Supplied**: English added, with the verb or context as its basis, to make the English complete: a subject
  of a word with no person ending (infinitive, participle, adjective) or a noun subject named for a finite
  verb; a verb the Greek leaves out; a noun the context leaves understood; words repeated from an earlier
  clause. But a subject that is part of a Loose recasting stays Loose.
- Units: article + noun (with an attributive adjective between); a preposition with its object; εἰ … καί.
- One English word belongs to one unit, except a frame or Supplied word shared by coordinated units.
- Every English word belongs to some unit.

## Output

Write one JSON file, `docs/mockups/2026-11-18-word-hover/test-i3/rulings-i2/codex-review.json` (relative to the
repository root; create only this file):

```json
{{"items": [{{"id": "s1-2", "verdict": "proposal|john|neither|split",
             "rows": [{{"tokens": ["a19.7", "a19.8"], "lit": [26], "loose": [], "sup": []}}],
             "reason": "one or two sentences",
             "sources": [{{"ref": "LSJ s.v. διά", "url": "", "quote": "..."}}]}}],
 "new": [{{"tokens": ["a18.6"], "lit": [], "loose": [], "sup": [], "reason": "...", "sources": [...]}}]}}
```

- `items`: one per card below, same id. `proposal` = Claude right; `john` = John's reading stands; `split` /
  `neither`: give `rows` with your reading (word numbers as below).
- `new`: anything else in John's reading that breaks the rules above and no card covers. Only with a source.
- Success: valid JSON, {n} items with matching ids, each with a quoted source or "unsourced" in its reason.

## Notation
English words are `word[n]`, n its number in Rackham's English (0–390). Token ids are Bekker line + position
(`a19.7` = 1094a19, 8th word).
"""]
for s in B["sentences"]:
    out.append(f"\n## Sentence {s['n']} ({s['bekker']})\n")
    out.append("Greek: " + " ".join(f"{f}[{k}]" for k, f in s["greek"]))
    out.append("\nRackham: " + " ".join(f"{W[i]}[{i}]" for i in range(s["w0"], s["w1"] + 1)))
    toks = {k for k, _ in s["greek"]}
    out.append("\nJohn's reading, unit by unit:")
    for u in SJ.units:
        if u[0] in toks:
            L = sorted(SJ.G_lit[u]); O = sorted(SJ.G_all[u] - SJ.G_lit[u])
            out.append(f"- {'+'.join(u)} {' '.join(form[k] for k in u)}: {lab({'lit': L, 'loose': O, 'sup': []})}")
    items = [i for i in B["items"] if i["s"] == s["n"]]
    if items:
        out.append("\nClaude's proposals:")
        for it in items:
            out.append(f"\n**{it['id']}** ({it['kind']}). {it['note']}")
            for r in it["rows"]:
                out.append(f"- {'+'.join(r['toks'])} {r['greek']} (units now: {' · '.join(r['now'])})\n  - John: {lab(r['yours'])}\n  - Claude: {lab(r['prop'])}")
(HERE / "codex-brief.md").write_text("\n".join(out) + "\n")
print("wrote codex-brief.md,", n, "cards")
