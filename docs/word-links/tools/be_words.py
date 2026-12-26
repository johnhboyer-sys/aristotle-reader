"""The kind a fresh reader found wrong in Book IX: a form of ‘to be’ lighting a preposition that belongs to the English of another
verb (‘understand by’). Lists every form of εἰμί, γίνομαι or δοκεῖ that lights a preposition.
  python3 -I docs/word-links/tools/be_words.py <build/dist> <book> …"""
import json, sys, unicodedata
from pathlib import Path
bare = lambda t: "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c)).strip("'’᾽")
BE = set("ειναι εστι εστιν εισι εισιν ειη ην ησαν η ωσι ωσιν ων ουσα ον οντος οντα οντες οντων ουσης ουσαν εσται εσονται γινεται γινεσθαι γενεσθαι γινονται γενοιτο γινοιτο δοκει δοκουσι δοκουσιν".split())
PREP = set("by in on at with from about for against into upon under over between among through toward towards after before".split())
n = 0
for b in sys.argv[2:]:
    for g in json.loads((Path(sys.argv[1]) / f"EN/word-links/ostwald-{int(b):02d}.json").read_text())["groups"]:
        U = g["units"]
        for i, u in enumerate(U):
            gr = [t for *_, t in u[0]]
            if len(gr) > 1 or bare(gr[0]) not in BE: continue
            n += 1
            if {t.lower() for k in (1, 2, 3) for _, t in u[k]} & PREP:
                near = " ".join(t for j in range(max(0, i - 4), min(len(U), i + 5)) for *_, t in U[j][0])
                print(f"{b}.{'-'.join(g['chapters'])} {u[0][0][0]}.{u[0][0][1]} {gr[0]} =", " ".join(f"{'LlS'[k-1]}({t})" for k in (1, 2, 3) for _, t in u[k]), "[", near, "]")
print(n, "forms looked at")
