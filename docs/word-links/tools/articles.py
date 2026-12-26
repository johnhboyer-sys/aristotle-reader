"""Two kinds a fresh reader found wrong in Book VI, listed wherever they could occur:
  A  an article alone lighting ‘which’, ‘who’, ‘that’, ‘what’: the word may belong to a relative pronoun beside it
  S  ‘in addition’, ‘together’, ‘again’, ‘before’ and the like marked Supplied: the word may be a verb's prefix
  python3 -I docs/word-links/tools/articles.py <build/dist> <book> …"""
import json, sys, unicodedata
from pathlib import Path
bare = lambda t: "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))
ART = set("ο η το τον την του της τω τη οι αι τα τους τας των τοις ταις".split())
REL = set("which who whom whose that what".split()); PRE = set("addition together again before beforehand also too further another with against back away out up".split())
for b in sys.argv[2:]:
    for g in json.loads((Path(sys.argv[1]) / f"EN/word-links/ostwald-{int(b):02d}.json").read_text())["groups"]:
        U = g["units"]
        for i, u in enumerate(U):
            gr = [t for *_, t in u[0]]; near = " ".join(t for j in range(max(0, i - 2), min(len(U), i + 5)) for *_, t in U[j][0])
            lit = [t for _, t in u[1]]; at = f"{b}.{'-'.join(g['chapters'])} {u[0][0][0]}.{u[0][0][1]} {' '.join(gr)}"
            if all(bare(t) in ART for t in gr) and set(gr) & set("τὸ τό τὰ τά τοῦ τῷ τῶν τοῖς τὸν τὴν τῆς τῇ ταῖς τοὺς τὰς".split()) and {t.lower() for t in lit} & REL: print("A", at, "=", " ".join(lit), "[", near, "]")
            sup = [t for _, t in u[3]]
            if {t.lower() for t in sup} & PRE: print("S", at, "=", " ".join(sup), "[", near, "]")
