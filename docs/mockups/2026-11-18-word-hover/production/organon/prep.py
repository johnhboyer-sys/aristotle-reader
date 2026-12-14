"""Organon rerun under v6 (John, 2026-12-02): turn the cloud session's per-column cuts into
production cuts and v6 prompts.

  python3 -I production/organon/prep.py [<organon cuts dir>]   # default ~/Developer/word-hover-cuts/organon/cuts

Reads <id>.json (one Bekker column, every translation) and writes, per column and translation,
cuts/<id>-<trans>.json in production/cut.py's shape (greek, lines, english, words, parts) and
prompts/<id>-<trans>-p<k>.txt: v6 INSTRUCTIONS unchanged, the part note from production/prompt.py,
and the v4 run's column-edge note. Parts as production/cut.py: whole up to 368 tokens, else runs
of about 320 split after a full stop.
"""
import json, math, re, sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "test-i3"))
from prompt_v6 import INSTRUCTIONS  # noqa: E402

SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Developer/word-hover-cuts/organon/cuts"
PART = 320
WORKS = {"Cat": "Categories", "Int": "De Interpretatione", "APr": "Prior Analytics", "APo": "Posterior Analytics"}
EDGE = ("\n\nThis passage is one Bekker column. The Greek and the English were each cut at the column edge, and the cuts "
        "do not match exactly. A few English words at the start or end may render Greek that lies in the next or previous "
        "column: leave those words unlinked. A few Greek tokens at the start or end may have their English in the "
        "neighbouring column: give those empty lists. Every Greek token listed must still appear in exactly one unit.")


def parts_of(greek, lines):
    ids = [g for g, _ in greek]
    ends, pos = set(), {}
    for g, f in greek:
        lid = g.rsplit(".", 1)[0]
        txt = lines[lid]
        at = txt.find(f, pos.get(lid, 0))
        if at < 0: continue   # editor's brackets inside the word (τὴ<ν>): no split point here
        pos[lid] = at + len(f)
        if re.match(r"\s*[.··;;]", txt[pos[lid]:]): ends.add(g)
    n = 1 if len(ids) <= PART * 1.15 else math.ceil(len(ids) / PART)
    target, parts, cur = len(ids) / n, [], []
    for g in ids:
        cur.append(g)
        if len(parts) < n - 1 and g in ends and len(cur) >= target * 0.85: parts.append(cur); cur = []
    if cur: parts.append(cur)
    assert sum(map(len, parts)) == len(ids)
    return parts


idx = json.loads((SRC / "index.json").read_text())
names = idx["translations"]
(HERE / "cuts").mkdir(exist_ok=True); (HERE / "prompts").mkdir(exist_ok=True)
npairs = nprompts = 0
for c in idx["chunks"]:
    ch = json.loads((SRC / f"{c['id']}.json").read_text())
    parts = parts_of(ch["greek"], ch["lines"])
    form = dict(ch["greek"])
    greek_text = "\n".join(f"{k}: {v}" for k, v in ch["lines"].items())
    book = f" book {ch['book']}," if ch["work"] in ("APr", "APo") else ""
    for t, e in ch["english"].items():
        stem = f"{c['id']}-{t}"
        cut = {"greek": ch["greek"], "lines": ch["lines"], "english": e["text"], "words": e["words"],
               "translator": names[t], "work": ch["work"], "column": ch["column"], "parts": parts}
        (HERE / "cuts" / f"{stem}.json").write_text(json.dumps(cut, ensure_ascii=False, indent=1))
        title = f"{WORKS[ch['work']]},{book} Bekker column {ch['column']}, translated by {names[t]}"
        words = " ".join(f"{i}:{w}" for i, w in enumerate(e["words"]))
        n = len(parts)
        for k, part in enumerate(parts, 1):
            note = ("" if n == 1 else
                    f"\n\nTHIS PROMPT IS PART {k} OF {n} of the passage. The Greek lines and the English below are the whole passage, for context. "
                    f"Align only the {len(part)} Greek tokens listed. English that renders Greek outside this list belongs to another part: leave it out. "
                    "Rule 12 (every English word belongs to some unit) applies only to English that renders these tokens.")
            toks = "\n".join(f"{g} {form[g]}" for g in part)
            p = (f"{INSTRUCTIONS}{note}{EDGE}\n\n<greek_lines>\n{greek_text}\n</greek_lines>\n\n"
                 f"Align these Greek tokens ({title}{'' if n == 1 else f', part {k} of {n}'}); there are {len(part)}, and every one must appear in a unit:\n"
                 f"<greek_tokens>\n{toks}\n</greek_tokens>\n\n<english_text>\n{e['text']}\n</english_text>\n\n<english_words>\n{words}\n</english_words>")
            (HERE / "prompts" / f"{stem}-p{k}.txt").write_text(p)
            nprompts += 1
        npairs += 1
print(f"{npairs} column-translation pairs, {nprompts} prompts")
