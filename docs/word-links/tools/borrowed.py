"""Two kinds fresh readers found wrong in the later draws of Books I and IX:
  E  a form of εἰμί alone lighting words with a meaning of their own (ὄντες ‘never shift’, where the sense is in ἐπὶ τῶν αὐτῶν)
  C  a word that is no conjunction, particle, relative or participle lighting ‘though’, ‘because’, ‘but’ … (ἄλογος ‘though irrational’)
  python3 -I docs/word-links/tools/borrowed.py <build/dist> <book> …"""
import json, re, sys, unicodedata
from pathlib import Path
bare = lambda t: "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c)).strip("'’᾽")
BE = re.compile(r"^(ειναι|εστιν?|εισιν?|ειη|ειεν|ειησαν|ην|ησαν|ωσιν?|εσται|εσονται|εσεσθαι|οντ\w+|ουσ\w+|ων|ον)$")
WEAK = set("""he she it we they i you one him them us his her its their our has have had having will would may might can could shall should must to that who
 which what whom the a an of in with for by and not do does did if when as so then there this these those themselves is are was were be been being am exist
 exists existence exact since because while although though where at on or from possible such cannot case cases man men person people thing things something""".split())
CONJ = set("though although because but whereas unless however yet nevertheless nonetheless while still since if when".split())
PTCP = re.compile(r"(ων|ουσα|ον|οντ\w*|ουσ\w*|ουντ\w*|ουμεν\w+|ομεν\w+|μεν\w+|ας|αντ\w*|ασα\w*|ασ[ηα]\w*|εις|εντ\w*|εισ\w+|ως|οτ[αεοω]\w*|υι\w+|ωντ\w*|ωσ\w+|σας|σαι\w*)$")
PART = set("""και δε δ γαρ μεν οτι ει εαν αν ην επει επειδη επειδαν διοτι ως ωσπερ οταν οτε αλλα αλλ μη ου ουκ ουχ καιτοι καιπερ μεντοι μην ομως ουν τε τ γε γ δη η ουδε
 μηδε ουδ μηδ ουτε μητε ουτ μητ διο ινα οπως καθαπερ ειπερ ος ο ον οι α ους ων οις ω οστις οτω εως πριν ετι καν ειτε ειτ αρα πλην""".split())
for b in sys.argv[2:]:
    for g in json.loads((Path(sys.argv[1]) / f"EN/word-links/ostwald-{int(b):02d}.json").read_text())["groups"]:
        U = g["units"]; f = lambda v: " ".join(t for *_, t in v[0]) + "=" + " ".join([t for _, t in v[1]] + ["~" + t for _, t in v[2]] + ["+" + t for _, t in v[3]])
        for i, u in enumerate(U):
            gr = [bare(t) for *_, t in u[0]]; w = [t.lower() for k in (1, 2) for _, t in u[k]]
            kind = "E" if len(gr) == 1 and BE.match(gr[0]) and set(w) - WEAK else "C" if set(w) & CONJ and not any(x in PART or PTCP.search(x) for x in gr) else ""
            if kind: print(kind, f"{b}.{'-'.join(g['chapters'])} {u[0][0][0]}.{u[0][0][1]} **{f(u)}** |", " / ".join(f(U[j]) for j in range(max(0, i - 3), min(len(U), i + 4)) if j != i))
