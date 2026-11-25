"""Brief for the sourced word-for-word crib (Codex). Writes rulings/crib-brief.md (gitignored)."""
import json
from pathlib import Path
HERE = Path(__file__).parent
d = json.loads((HERE.parent / "i3.json").read_text()); W = d["words"]
ci = json.loads((HERE / "crib-input.json").read_text())
import runpy, io, contextlib, sys
sys.argv = ["x"]
with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"), run_name="crib")
S = {s["n"]: s for s in B["sentences"]}
out = ["""# A sourced word-for-word crib of Aristotle, NE I.3 (sentences %s)

You are a Greek philologist. For each Greek word below, choose its parse from the Morpheus
candidates given (they come from Diogenes' greek-analyses.txt), and say what it means *here*,
quoting the LSJ sense you rely on. Then name the constructions, citing Smyth. A reader will use
this crib to judge how Martin Ostwald's English renders each word, so it must be literal and exact.
**Every gloss rests on a quote you read in LSJ in this run; every construction on a Smyth section
you read.** Nothing from memory alone; if you cannot find it, write "unsourced".

## Sources (read-only; grep/sed/python)

- LSJ: `/Applications/Diogenes.app/Contents/dependencies/data/grc.lsj.xml`. Entries are
  `<div2 ... key="BETACODE"><head ...>lemma</head> ...`; the beta-code keys match the Morpheus
  lemmas below (e.g. `ou(=tos`, `a)/peiros1` → key `a)/peiros` or `a)/peiros1`). Print one entry, find the sense.
- Smyth: `/Users/johnboyer/Developer/grammars/data/smyth/sections.jsonl` (one JSON per line: `n`, `head`, `html`).
- Goodwin, *Moods and Tenses*: `/Users/johnboyer/Developer/grammars/data/goodwin-gmt/sections.jsonl`.
- Quotes: verbatim from the file, at most 15 words.

## Output

Write `docs/mockups/2026-11-18-word-hover/test-i3/rulings/crib.json` (path from the repository
root); create nothing else, edit nothing else:

```json
{"tokens": [{"id": "a3.1", "cand": 0, "lemma": "ἄπειρος", "parse": "masc nom sg",
             "gloss": "without experience (of)", "lsj": "without trial or experience of a thing"}],
 "sentences": [{"n": 13, "literal": "For he is without experience of the actions ...",
                "constructions": [{"tokens": ["a3.1", "a3.3", "a3.7"], "name": "genitive with adjective of experience",
                                   "smyth": 1421, "quote": "..."}]}]}
```

- `cand`: index into the word's candidate list (0-based). `lemma`: in Greek letters. `parse`: as in
  the chosen candidate (you may narrow "masc/fem" to the one that applies, and say so in `gloss`).
- `gloss`: 1–6 words of literal English for this word in this sentence (brackets for words English
  needs but the Greek leaves out, e.g. "[is]").
- `lsj`: the verbatim LSJ words your gloss rests on (for articles and very common particles, the
  LSJ sense of ὁ / δέ / καί you mean).
- `literal`: a literal translation of the whole sentence, following the Greek closely, square
  brackets for anything English needs that the Greek doesn't say.
- `constructions`: each construction a reader needs to see (case uses, participles, articular
  infinitive, ellipsis of the copula, potential optative, verbal adjective in -τέος, etc.), with
  the Smyth section and a verbatim quote from it.
- Success: valid JSON; every token id below present once; every `lsj` and `quote` verbatim in the
  source; validate with `python3 -m json.tool`.

## Text
""" % ", ".join(map(str, ci["sentences"]))]
for n in ci["sentences"]:
    s = S[n]
    out.append(f"\n### Sentence {n} ({s['bekker']})\n\nGreek: {' '.join(f for _, f in s['greek'])}\n\nOstwald: {s['eng']}\n")
    for t in ci["tokens"]:
        if t["s"] != n: continue
        out.append(f"- **{t['id']} {t['form']}** — " + " | ".join(f"[{i}] {c['lemma']} «{c['gloss']}» {c['parse']}" for i, c in enumerate(t["cand"])))
(HERE / "crib-brief.md").write_text("\n".join(out) + "\n")
print("ok", sum(len(x) for x in out), "chars")
