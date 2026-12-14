"""Check every quote in codex-review.json against the source it cites.

  python3 -I check_quotes.py [file]   # default codex-review.json; prints each unverified quote; exits 1 if any
"""
import json, re, sys, html, unicodedata
from pathlib import Path
G = Path.home() / "Developer/grammars/data"
LSJ = Path("/Applications/Diogenes.app/Contents/dependencies/data/grc.lsj.xml")
norm = lambda s: "".join(ch for ch in unicodedata.normalize("NFC", html.unescape(re.sub(r"<[^>]+>", " ", s))).lower() if ch.isalnum())   # letters and digits only: markup spacing and punctuation vary
def book(name):
    return {o["n"]: norm(o.get("html", "")) for o in map(json.loads, open(G / name / "sections.jsonl")) if "n" in o}
smyth, gmt = book("smyth"), book("goodwin-gmt")
lsj_text = LSJ.read_text(encoding="utf-8")
heads = {}
for m in re.finditer(r'<div2[^>]*key="([^"]+)"', lsj_text):
    heads.setdefault(m.group(1), m.start())
def lsj_entries(lemma):
    """Entries whose plain text starts with the lemma (accents compared NFC)."""
    lem = unicodedata.normalize("NFC", lemma).strip()
    out = []
    for m in re.finditer(r'<div2[^>]*>\s*<head[^>]*>([^<]+)</head>', lsj_text):
        if unicodedata.normalize("NFC", m.group(1)).strip().rstrip(",") == lem:
            j = lsj_text.find("<div2", m.end())
            out.append(norm(lsj_text[m.start():j]))
    return out
r = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "codex-review.json"))
bad = n = 0
for e in r["items"] + r["new"]:
    for s in e.get("sources", []):
        ref, q = s.get("ref", ""), norm(s.get("quote", ""))
        n += 1
        if not q: print("EMPTY", e.get("id", e.get("tokens")), ref); bad += 1; continue
        m = re.search(r"(Smyth|GMT)\s*§?\s*(\d+)", ref)
        if m:
            src = (smyth if m.group(1) == "Smyth" else gmt).get(int(m.group(2)), "")
            ok = q in src
        elif "LSJ" in ref:
            lem = ref.split("s.v.")[-1].split(",")[0].strip()
            ok = any(q in t for t in lsj_entries(lem))
        else:
            ok = False
        if not ok:
            bad += 1; print("UNVERIFIED", e.get("id", e.get("tokens")), "|", ref, "|", s.get("quote"))
print(f"{n} quotes, {bad} unverified")
sys.exit(1 if bad else 0)
