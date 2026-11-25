"""Morpheus candidates for every word of the chosen I.3 sentences, for the crib.

  python3 -I rulings/crib_prep.py 13 19   # writes rulings/crib-input.json and rulings/crib-brief.md

Source: Diogenes' greek-analyses.txt (Morpheus): one line per form,
`form<TAB>{id 9 lemma-form,lemma<TAB>short gloss<TAB>parse}{...}`.
"""
import json, re, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).parent; T3 = HERE.parent
AN = Path("/Applications/Diogenes.app/Contents/dependencies/data/greek-analyses.txt")
a, b = int(sys.argv[1]), int(sys.argv[2])
d = json.loads((T3 / "i3.json").read_text()); order = [g for g, _ in d["greek"]]; form = dict(d["greek"])
sys.argv = ["x"]
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(str(HERE / "build.py"), run_name="crib")
sents = [s for s in B["sentences"] if a <= s["n"] <= b]

LET = dict(zip("αβγδεζηθικλμνξοπρστυφχψωςϲ", "abgdezhqiklmncoprstufxyws s".replace(" ", "")))
LET["ς"] = "s"
MARK = {"̓": ")", "̔": "(", "́": "/", "̀": "/", "͂": "=", "̈": "+", "ͅ": "|"}
ELIDED = {"δ'": "δέ", "δʼ": "δέ", "ἀπ'": "ἀπό", "δι'": "διά", "καθ'": "κατά", "ἐφ'": "ἐπί", "οὐδ'": "οὐδέ", "ἀλλ'": "ἀλλά"}

def beta(w, accents=True):
    w = ELIDED.get(w, w)
    out = []
    for ch in unicodedata.normalize("NFD", w.lower()):
        if ch in LET: out.append(LET[ch])
        elif ch in MARK:
            if accents or MARK[ch] in ")(+|": out.append(MARK[ch])
    s = "".join(out)
    # Morpheus keys put breathing before accent: a)/ not a/)
    return re.sub(r"([/=])([)(])", r"\2\1", s)

def strip_acc(k): return re.sub(r"[/\\=]", "", k)

need = {}
for s in sents:
    for k, f in s["greek"]:
        bk = beta(f)
        need.setdefault(bk, []).append(k)
        need.setdefault("~" + strip_acc(bk), []).append(k)   # accentless fallback (enclitic accents)
found = {}
with open(AN, encoding="utf-8") as fh:
    for line in fh:
        key, _, rest = line.partition("\t")
        for probe in (key, "~" + strip_acc(key)):
            if probe in need:
                for m in re.finditer(r"\{(\d+) \d+ ([^\t]*)\t([^\t]*)\t([^}]*)\}", rest):
                    lem = m.group(2).split(",")[-1]
                    found.setdefault(probe, []).append({"lemma": lem, "gloss": m.group(3), "parse": m.group(4), "key": key})
tokens = []
for s in sents:
    for k, f in s["greek"]:
        bk = beta(f)
        c = found.get(bk) or found.get("~" + strip_acc(bk)) or []
        seen, cand = set(), []
        for x in c:
            t = (x["lemma"], x["parse"])
            if t not in seen: seen.add(t); cand.append(x)
        tokens.append({"id": k, "s": s["n"], "form": f, "beta": bk, "cand": cand})
miss = [t["id"] + " " + t["form"] for t in tokens if not t["cand"]]
(HERE / "crib-input.json").write_text(json.dumps({"sentences": [s["n"] for s in sents], "tokens": tokens}, ensure_ascii=False, indent=1))
print(len(tokens), "tokens;", sum(1 for t in tokens if len(t["cand"]) == 1), "with one parse; no parse:", miss)
