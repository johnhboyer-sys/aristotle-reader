"""Write the v6 prompt for each part of a cut (2026-11-23).

  python3 -I production/prompt.py production/cuts/<cut>.json "<title>" [<out dir>]   # writes production/prompts/<cut>-p<k>.txt

v6's INSTRUCTIONS are used unchanged. A passage longer than the tested chapters (264-306 tokens)
is aligned in parts; each part's prompt gives the whole passage's Greek and English for context
and lists only that part's tokens, with a note that English rendering other parts' Greek is left out.
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "test-i3"))
from prompt_v6 import INSTRUCTIONS

cut = Path(sys.argv[1]); title = sys.argv[2]
d = json.loads(cut.read_text()); form = dict(d["greek"])
out = Path(sys.argv[3]) if len(sys.argv) > 3 else HERE / "prompts"; out.mkdir(exist_ok=True)
greek_text = "\n".join(f"{k}: {v}" for k, v in d["lines"].items())
words = " ".join(f"{i}:{w}" for i, w in enumerate(d["words"]))
n = len(d["parts"])
for k, part in enumerate(d["parts"], 1):
    note = ("" if n == 1 else
            f"\n\nTHIS PROMPT IS PART {k} OF {n} of the passage. The Greek lines and the English below are the whole passage, for context. "
            f"Align only the {len(part)} Greek tokens listed. English that renders Greek outside this list belongs to another part: leave it out. "
            "Rule 12 (every English word belongs to some unit) applies only to English that renders these tokens.")
    toks = "\n".join(f"{g} {form[g]}" for g in part)
    p = (f"{INSTRUCTIONS}{note}\n\n<greek_lines>\n{greek_text}\n</greek_lines>\n\n"
         f"Align these Greek tokens ({title}{'' if n == 1 else f', part {k} of {n}'}); there are {len(part)}, and every one must appear in a unit:\n"
         f"<greek_tokens>\n{toks}\n</greek_tokens>\n\n<english_text>\n{d['english']}\n</english_text>\n\n<english_words>\n{words}\n</english_words>")
    (out / f"{cut.stem}-p{k}.txt").write_text(p)
print(cut.stem, n, "prompts")
