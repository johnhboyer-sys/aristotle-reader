"""The kind two fresh readers found wrong in Books I and IX: a linking verb cut off from the word that completes it, where the English
has one verb for the two (γενόμενος ἐπήβολος ‘has won’, γένοιτο δῆλον ‘clarify’), so that the verb lights only ‘he’, ‘we’, ‘has’ or ‘to’.
Lists every form of εἰμί, γίνομαι, ἔχω, ποιῶ, δοκῶ that lights words but none with a verb's meaning.
  python3 -I docs/word-links/tools/linking_verbs.py <build/dist> <book> …"""
import json, re, sys, unicodedata
from pathlib import Path
bare = lambda t: "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c)).strip("'’᾽")
V = re.compile(r"^(ειναι|εστιν?|εισιν?|ειη|ειεν|ειησαν|ην|ησαν|ωσιν?|εσται|εσονται|εσεσθαι|εσομεν\w+|οντ\w+|ουσ\w+|(προσ|παρα|εγ|συγ|δια|επι)?(γιν|γεν|γεγεν|γεγον|εγεν|εγιν)(ο|η|ε|α)\w*|(εχ|ειχ|εξ)(ω|ει|ο|ε)\w*|ποι(ω|ει|ου|η|ο)\w*|πεποι\w+|εποι\w+)$")
NOT = set("γενος γενη γενους γενει γενεσις γενεσεως γενεσιν γενεσεις γενναιος εχθρος εξω ποιος ποιου ποιον ποιοι ποιους ποιοις ποιω ποιητης ποιητην ποιηται ποιησις ποιησιν ποιησεως ποιησει ποιοτης γενεσεων εξει εξεις εξεως εξεων εξεσι εξεσιν ποιοτητες".split())
WEAK = set("he she it we they i you one him them us his her its their our has have had having will would may might can could shall should must to that who which what whom the a an of in with for by and not do does did if when as so then there this these those himself themselves".split())
n = 0
for b in sys.argv[2:]:
    for g in json.loads((Path(sys.argv[1]) / f"EN/word-links/ostwald-{int(b):02d}.json").read_text())["groups"]:
        U = g["units"]
        for i, u in enumerate(U):
            gr = [t for *_, t in u[0]]
            if len(gr) != 1 or not V.match(bare(gr[0])) or bare(gr[0]) in NOT: continue
            n += 1; w = [t.lower() for k in (1, 2) for _, t in u[k]]
            has = {"has", "have", "had", "having"} & set(w)
            if not w or set(w) - WEAK or (has and re.match(r"(εχ|ειχ|εξ)", bare(gr[0]))): continue
            f = lambda v: " ".join(t for *_, t in v[0]) + "=" + " ".join([t for _, t in v[1]] + ["~" + t for _, t in v[2]] + ["+" + t for _, t in v[3]])
            print(f"{b}.{'-'.join(g['chapters'])} {u[0][0][0]}.{u[0][0][1]} **{f(u)}** |", " / ".join(f(U[j]) for j in range(max(0, i - 4), min(len(U), i + 4)) if j != i))
print(n, "verbs looked at")
