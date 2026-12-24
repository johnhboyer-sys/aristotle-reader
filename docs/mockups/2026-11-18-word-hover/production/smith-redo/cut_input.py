"""Make the cutter's input from the built book files: Smith only, and no Greek line number used twice.

  python3 -I cut_input.py <book dir> <src dir>

Two changes, so that prep.py, cut.py and prompt.py run as they are:
- the `ross` slot (Wallace) is left out, so prep.py cuts `english` (Smith) alone;
- a line whose number and letter have already stood in its column gets the next free letter. The Greek prints
  430b20 in two halves round the supplement 20a-20b, and both halves are numbered 20. The second becomes 430b20c.
Prints every line it letters; the words and their order are not touched.
"""
import json, sys
from pathlib import Path
src, out = map(Path, sys.argv[1:3]); out.mkdir(parents=True, exist_ok=True)
n = 0
for b in (1, 2, 3):
    d = json.loads((src / f"book-0{b}.json").read_text())
    for s in d["segments"]:
        s.pop("ross", None)
        used = {(l["n"], l.get("sub")) for l in s["greek"]}; seen = set()
        for l in s["greek"]:
            k = (l["n"], l.get("sub"))
            if k in seen:
                l["sub"] = next(c for c in "abcdefgh" if (l["n"], c) not in used)
                used.add((l["n"], l["sub"])); n += 1
                print(f"{s['column']}{l['n']} (second) -> {s['column']}{l['n']}{l['sub']}: {l['text']}")
            seen.add((l["n"], l.get("sub")))
    (out / f"DA-0{b}.json").write_text(json.dumps(d, ensure_ascii=False))
print(n, "lines lettered")
