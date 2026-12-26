"""Corrections that gave an English word to one Greek unit while another still lights it: each is either meant (one phrase of
two units) or a move whose old link was left. A move needs a second line in fixes/, with ‘none’, for the unit it leaves.
  python3 -I docs/word-links/tools/moved.py <build/dist> <book> …"""
import json, sys
from pathlib import Path
rows = json.load(open("pipeline/data/word-links/EN/ostwald-corrections.json"))["corrections"]
for b in sys.argv[2:]:
    for g in json.loads((Path(sys.argv[1]) / f"EN/word-links/ostwald-{int(b):02d}.json").read_text())["groups"]:
        for r in rows:
            if r["book"] != int(b) or "to" not in r or r["to"] == "none" or "vote dropped" in r["why"] or [str(c) for c in r["chapters"]] != g["chapters"]: continue
            for w, t in r["words"]:
                on = [u for u in g["units"] if any(x == w for k in (1, 2, 3) for x, _ in u[k])]
                if len(on) > 1: print(b, "-".join(g["chapters"]), r["greek"], r["to"], t, "| on:", "; ".join(" ".join(x for *_, x in u[0]) + f" ({next('LlS'[k-1] for k in (1,2,3) if any(x == w for x, _ in u[k]))})" for u in on), "|", r["why"][:60])
