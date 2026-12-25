"""The kind fresh readers found wrong in the last draws of Books I and IX: a Supplied ‘it’, ‘he’, ‘they’, ‘them’ hung on a noun it does
not stand for. Lists every Supplied pronoun on a unit that also has a noun or other word of its own lit, with the English around it.
  python3 -I docs/word-links/tools/pronouns.py <build/dist> <book> …"""
import json, sys
from pathlib import Path
P = set("it he they them him she her".split()); WEAK = P | set("is are was were be been being the a an to of and or that which who as do does did has have had will would in for if since when not".split())
VERB = "ει εις ειν ειναι ουσι ουσιν εται ονται εσθαι"
n = 0
for b in sys.argv[2:]:
    for g in json.loads((Path(sys.argv[1]) / f"EN/word-links/ostwald-{int(b):02d}.json").read_text())["groups"]:
        W = {i: t for u in g["units"] for k in (1, 2, 3) for i, t in u[k]}
        for u in g["units"]:
            own = [t for k in (1, 2) for _, t in u[k] if t.lower() not in WEAK]
            art = any(t in "ὁ ἡ οἱ αἱ τὸ τὰ τὸν τὴν τοὺς τὰς τοῦ τῆς τῶν τῷ τῇ τοῖς ταῖς τό τά τήν τόν τούς τάς".split() for *_, t in u[0])
            for i, t in u[3]:
                if t.lower() in P and own and art:
                    n += 1; near = " ".join(("[" + W[j] + "]" if j == i else W.get(j, "…")) for j in range(i - 13, i + 7) if j >= 0)
                    print(f"{b}.{'-'.join(g['chapters'])} {u[0][0][0]}.{u[0][0][1]} {' '.join(x for *_, x in u[0])} = {' '.join(own)} :: {near}")
print(n, "listed")
