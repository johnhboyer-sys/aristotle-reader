"""The case a preposition governs, against the word after it: a finder, never a fixer.

    python3 -I docs/jst/sweeps/prep_case.py            # report, write scan/work/sweeps/prep-case.jsonl
    python3 -I docs/jst/sweeps/prep_case.py --selftest

"ad rationibus" cannot stand: ad takes the accusative. The word after the
preposition is analysed by Whitaker's Words data (DICTLINE.GEN, INFLECTS.LAT,
UNIQUES.LAT in scan/work/ww/data; stem + ending matched as in wwlex.py, but
keeping the case). A hit needs every analysis of the word to be a declined form
(noun, adjective, pronoun, participle, numeral) and none in a case the
preposition allows. A word with any other reading (adverb, verb, conjunction,
indeclinable) or none at all is skipped, and the report counts each reason.
"cum" is left out: it is also the conjunction.
"""
import json, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from marks_sweep import paragraphs, strip_notes, OUT

D = Path("sources/john-of-st-thomas-vetera-novis/scan/work/ww/data")
ACC, ABL = {"ACC"}, {"ABL"}
GOVERN = {**{p: ACC for p in "ad ante apud circa circum contra erga extra infra inter intra iuxta ob penes per post "
                             "praeter prope propter secundum supra trans ultra adversus".split()},
          **{p: ABL for p in "a ab abs de e ex prae pro sine coram absque".split()},
          **{p: ACC | ABL for p in "in sub super subter".split()}}
ADVERBIAL = {"supra", "infra", "post", "ante", "contra", "extra", "intra", "ultra", "prope", "circa"}
DECL = {"N", "ADJ", "PRON", "VPAR", "NUM"}
TACK = ("que", "ne", "ue", "met", "cumque", "dem", "libet", "uis", "nam", "piam", "quam", "pte", "ce")
SPELL = (("e", "ae"), ("e", "oe"), ("ae", "e"), ("oe", "e"), ("ci", "ti"), ("ti", "ci"), ("y", "i"), ("i", "y"))


def norm(w):
    w = unicodedata.normalize("NFD", w.lower().replace("æ", "ae").replace("œ", "oe"))
    w = "".join(c for c in w if not unicodedata.combining(c))
    return re.sub(r"[^a-z]", "", w.replace("j", "i").replace("v", "u"))


class Cases:
    """norm(word) -> set of (pos, case); case None for an undeclined reading."""
    def __init__(self):
        if not (D / "DICTLINE.GEN").exists():
            raise SystemExit(f"{D}: Whitaker data missing")
        self.stems, self.other = defaultdict(set), set()
        for line in open(D / "DICTLINE.GEN", encoding="latin-1"):
            if len(line) < 80 or not line[76:].split():
                continue
            st = [norm(line[i:i + 19]) for i in (0, 19, 38, 57)]
            t = line[76:].split()
            if t[0] in {"ADV", "PREP", "CONJ", "INTERJ", "PACK", "TACKON", "PREFIX", "SUFFIX", "X"} \
                    or t[0] == "NUM" and t[1:3] == ["0", "0"]:
                self.other.add(st[0]); continue
            for k, s in enumerate(st, 1):
                if s and s != "zzz":
                    self.stems[(s, k)].add((t[0], t[1], t[2]))
        self.infl = defaultdict(list)
        for line in open(D / "INFLECTS.LAT", encoding="latin-1"):
            t = line.split("--")[0].split()
            if len(t) < 6:
                continue
            if t[-3] == "0":
                key, end = t[-4], ""
            else:
                key, end = t[-5], norm(t[-3])
            if key.isdigit():
                case = t[3] if t[0] in DECL and t[3] in {"NOM", "GEN", "DAT", "ACC", "ABL", "VOC", "LOC", "X"} else None
                self.infl[end].append((t[0], t[1], t[2], int(key), case))
        lines = open(D / "UNIQUES.LAT", encoding="latin-1").read().splitlines()
        self.uniq = {norm(lines[i]) for i in range(0, len(lines) - 2, 3)}
        self.cache = {}

    def _stem(self, w):
        out = set()
        if w in self.other or w in self.uniq:
            out.add(("OTHER", None))
        for n in range(0, min(len(w), 8) + 1):
            stem, end = w[:len(w) - n], (w[len(w) - n:] if n else "")
            if not stem:
                continue
            for pos, which, var, key, case in self.infl.get(end, ()):
                for p2, w2, v2 in self.stems.get((stem, key), ()):
                    if p2 != pos and not (pos in ("VPAR", "SUPINE") and p2 == "V"):
                        continue
                    if which != "0" and w2 != which or var != "0" and v2 != var:
                        continue
                    out.add((pos, case))
        return out

    def of(self, word):
        w = norm(word)
        if w in self.cache:
            return self.cache[w]
        cands = {w} | {w[:m.start()] + b + w[m.end():] for a, b in SPELL for m in re.finditer(a, w)}
        out = set()
        for c in cands:
            out |= self._stem(c)
            for t in TACK:
                if c.endswith(t) and len(c) > len(t) + 1:
                    out |= self._stem(c[:-len(t)])
        self.cache[w] = out
        return out


def check(ref, text, cases, tally):
    words = re.sub(r"\*+|^#+ ", "", strip_notes(text), flags=re.M).split()
    hits = []
    for i in range(len(words) - 1):
        p = words[i]
        if re.search(r"[^\w]$", p) or norm(p) not in GOVERN or p != p.lower() and i and not words[i - 1].endswith((".", ":")):
            continue          # a mark after the preposition, or a capital mid-sentence (a name, a letter)
        nxt = words[i + 1]
        if not re.fullmatch(r"[\w’']+[,.;:]?", nxt) or norm(nxt) == "ly":
            tally["skip: not a plain word"] += 1; continue
        if nxt[0].isupper():   # a name (Porphyrio) or a syllogism's (Celantes): Whitaker does not decline them
            tally["skip: capital"] += 1; continue
        if norm(p) in ADVERBIAL and (norm(nxt).endswith("ndo") or re.search(r"(ns|nte|ntibus|tis|tus|to|ta|sis|sus|so|sa)$", norm(nxt))):
            tally["skip: adverb before a participle or gerund"] += 1; continue   # "supra dictis", "infra agendo"
        an = cases.of(nxt)
        tally["examined"] += 1
        if not an:
            tally["skip: unknown to Whitaker"] += 1; continue
        if any(pos not in DECL for pos, _ in an):
            tally["skip: has an undeclined reading"] += 1; continue
        found = {c for _, c in an}
        w = re.sub(r"(met|que)$", "", norm(nxt))
        if norm(p) == "secundum" and found <= {"NOM", "VOC"}:
            tally["skip: secundum the ordinal"] += 1; continue   # "secundum remissio": the second
        # Whitaker marks no vowel length: a final -a read as nominative can be the
        # ablative (ipsa, illa); a final -i read as dative can be the ablative (priori)
        if w.endswith("a") and found & {"NOM", "ACC"} or w.endswith("i") and "DAT" in found:
            found |= {"ABL"}
        if "GEN" in found:     # a genitive may stand before its noun: "ad eius naturam"
            tally["skip: can be genitive"] += 1; continue
        if found & (GOVERN[norm(p)] | {"X"}):
            continue
        tally["hit"] += 1
        hits.append({"ref": ref, "kind": "prep-case", "word": f"{p} {nxt}",
                     "governs": "/".join(sorted(GOVERN[norm(p)])), "cases": sorted(c for c in found if c),
                     "quote": " ".join(words[max(0, i - 5):i + 6])})
    return hits


def selftest():
    c, t = Cases(), Counter()
    assert check("x", "propter rationibus dictis", c, t), "ad/propter + ablative not found"
    assert check("x", "ex rationem dicta", c, t), "ex + accusative not found"
    assert not check("x", "propter rationes dictas et ex ratione dicta in re ipsa", c, t)
    print("selftest ok", dict(t))


def main():
    c, tally, hits = Cases(), Counter(), []
    n = 0
    for ref, p in paragraphs():
        hits += check(ref, p, c, tally); n += 1
    if not tally["examined"]:
        raise SystemExit("examined nothing")
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "prep-case.jsonl", "w") as f:
        for h in hits:
            f.write(json.dumps(h, ensure_ascii=False) + "\n")
    print(f"{n} paragraphs;", dict(tally), "->", OUT / "prep-case.jsonl")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
