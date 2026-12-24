"""The kind a fresh reader found wrong in Book IX's second draw: ἄν alone lighting ‘are’, which is the verb's. Lists each small
particle standing alone (ἄν, γάρ, δέ, μέν, τε, γε, δή, οὖν, μήν, ἄρα) that lights a word outside its usual English.
  python3 -I docs/word-links/tools/particles.py <build/dist> <book> …"""
import json, sys, unicodedata
from pathlib import Path
bare = lambda t: "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c)).strip("'’᾽")
OK = {k: set(v.split()) for k, v in {
 "αν": "would could might may can will shall should must cannot not ever whatever whoever whenever wherever if probably perhaps possibly possible likely unlikely able",
 "γαρ": "for since because as the reason is that after all in fact indeed thus namely", "δε": "but and however now yet whereas while on the other hand moreover also or again then for though although too still so furthermore as well",
 "δ": "but and however now yet whereas while on the other hand moreover also or again then for though although too still so furthermore as well",
 "μεν": "while on the one hand although though indeed whereas of course", "τε": "and both also moreover furthermore further too again as well not only besides",
 "τ": "and both also moreover furthermore further too again as well not only besides", "γε": "at least any rate indeed in fact of course even", "γ": "at least any rate indeed in fact of course even",
 "δη": "then so now thus therefore accordingly consequently indeed of course surely in fact hence obviously clearly", "ουν": "then so now thus therefore accordingly consequently hence at any rate well",
 "μην": "yet however nevertheless surely indeed moreover but nonetheless", "αρα": "then so thus therefore accordingly consequently hence it follows that"}.items()}
n = 0
for b in sys.argv[2:]:
    for g in json.loads((Path(sys.argv[1]) / f"EN/word-links/ostwald-{int(b):02d}.json").read_text())["groups"]:
        U = g["units"]
        for i, u in enumerate(U):
            if len(u[0]) != 1 or bare(u[0][0][-1]) not in OK: continue
            n += 1; ok = OK[bare(u[0][0][-1])]
            odd = [t for k in (1, 2) for _, t in u[k] if t.lower() not in ok]
            if odd:
                near = " ".join(t for j in range(max(0, i - 3), min(len(U), i + 4)) for *_, t in U[j][0])
                print(f"{b}.{'-'.join(g['chapters'])} {u[0][0][0]}.{u[0][0][1]} {u[0][0][-1]} =", " ".join(f"{'LlS'[k-1]}({t})" for k in (1, 2, 3) for _, t in u[k]), "[", near, "]")
print(n, "particles looked at")
