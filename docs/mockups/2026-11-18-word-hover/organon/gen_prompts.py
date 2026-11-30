"""Write one aligner prompt per chunk and translation: prompt v4
(../test-i3/prompt_v4.py) unchanged, plus a note on the column edge.

  python3 -I gen_prompts.py      # cuts/*.json → cuts/prompts/<work>-<col>-<trans>.txt
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "test-i3"))
from prompt_v4 import prompt  # noqa: E402

WORKS = {"Cat": "Categories", "Int": "De Interpretatione", "APr": "Prior Analytics", "APo": "Posterior Analytics"}
EDGE = """

This passage is one Bekker column. The Greek and the English were each cut at the column edge, and the cuts do not match exactly. A few English words at the start or end may render Greek that lies in the next or previous column: leave those words unlinked. A few Greek tokens at the start or end may have their English in the neighbouring column: give those empty lists. Every Greek token listed must still appear in exactly one unit."""

idx = json.loads((HERE / "cuts" / "index.json").read_text())
out = HERE / "cuts" / "prompts"
out.mkdir(exist_ok=True)
n = 0
for c in idx["chunks"]:
    ch = json.loads((HERE / "cuts" / f"{c['id']}.json").read_text())
    for k, e in ch["english"].items():
        name = idx["translations"][k]
        d = {"greek": ch["greek"], "lines": ch["lines"], "english": e["text"], "words": e["words"]}
        book = f" book {ch['book']}," if ch["work"] in ("APr", "APo") else ""
        title = f"{WORKS[ch['work']]},{book} Bekker column {ch['column']}, translated by {name}"
        (out / f"{c['id']}-{k}.txt").write_text(prompt(d, title) + EDGE)
        n += 1
print(n, "prompts")
