"""Gate for rulings/crib.json: every word present, every parse one Morpheus offered,
every LSJ quote in that lemma's entry, every Smyth/GMT quote in the cited section.

  python3 -I rulings/crib_check.py            # exits 1 on any failure
  python3 -I rulings/crib_check.py --selftest # must report the planted failures
"""
import json, re, sys, html, unicodedata
from pathlib import Path
HERE = Path(__file__).parent
G = Path.home() / "Developer/grammars/data"
LSJ = Path("/Applications/Diogenes.app/Contents/dependencies/data/grc.lsj.xml").read_text(encoding="utf-8")
norm = lambda s: "".join(ch for ch in unicodedata.normalize("NFC", html.unescape(re.sub(r"<[^>]+>", " ", s))).lower() if ch.isalnum())
book = lambda name: {o["n"]: norm(o.get("html", "")) for o in map(json.loads, open(G / name / "sections.jsonl")) if "n" in o}
SM, GMT = book("smyth"), book("goodwin-gmt")
ENTRY = {}   # LSJ key (beta, digits kept) and head text -> [normalized entry text]
for m in re.finditer(r'<div2[^>]*key="([^"]+)"[^>]*>\s*<head[^>]*>([^<]+)</head>', LSJ):
    j = LSJ.find("<div2", m.end()); t = norm(LSJ[m.start():j])
    for k in {m.group(1), re.sub(r"\d+$", "", m.group(1)), unicodedata.normalize("NFC", m.group(2)).strip().rstrip(",")}:
        ENTRY.setdefault(k, []).append(t)

# Morpheus lemma -> LSJ headword key, where LSJ files the word under another spelling (checked by hand, 2026-11-21)
ALIAS = {"za/w": "zw=", "a)podekte/os": "a)podekte/on", "froimia/zomai": "prooimia/zomai"}

def lsj_has(cand_lemma, greek_lemma, quote):
    keys = {cand_lemma, re.sub(r"\d+$", "", cand_lemma), unicodedata.normalize("NFC", greek_lemma or "").strip(), ALIAS.get(cand_lemma, "")}
    q = norm(quote)
    return bool(q) and any(q in t for k in keys for t in ENTRY.get(k, []))

def check(crib, ci):
    bad = []
    toks = {t["id"]: t for t in ci["tokens"]}
    got = {}
    for x in crib["tokens"]:
        if x["id"] in got: bad.append(("dup", x["id"]))
        got[x["id"]] = x
    for k in toks:
        if k not in got: bad.append(("missing", k)); continue
        x, t = got[k], toks[k]
        if not (0 <= x.get("cand", -1) < len(t["cand"])): bad.append(("cand out of range", k)); continue
        c = t["cand"][x["cand"]]
        if not set(re.split(r"[ /()]", x.get("parse", ""))) <= set(re.split(r"[ /()]", c["parse"])) | {""}:
            bad.append(("parse not Morpheus's", k, x.get("parse"), c["parse"]))
        if not lsj_has(c["lemma"], x.get("lemma"), x.get("lsj", "")): bad.append(("LSJ quote not found", k, x.get("lemma"), x.get("lsj")))
    for s in crib["sentences"]:
        for c in s.get("constructions", []):
            src = SM if "gmt" not in str(c.get("source", "")).lower() else GMT
            n = c.get("smyth") or c.get("gmt")
            if not (n and norm(c.get("quote", "")) and norm(c["quote"]) in src.get(int(n), "")):
                bad.append(("Smyth quote not found", s["n"], n, c.get("quote")))
            for k in c.get("tokens", []):
                if k not in toks: bad.append(("construction cites unknown token", s["n"], k))
    return bad

ci = json.loads((HERE / "crib-input.json").read_text())
if "--selftest" in sys.argv:
    t0, t1 = ci["tokens"][0], ci["tokens"][1]
    fake = {"tokens": [{"id": t0["id"], "cand": 0, "lemma": "x", "parse": "masc nom sg", "lsj": "a sense nobody wrote"},
                       {"id": t1["id"], "cand": 0, "lemma": "x", "parse": "", "lsj": ""},
                       {"id": t1["id"], "cand": 0, "lemma": "x", "parse": "", "lsj": ""}],
            "sentences": [{"n": 13, "constructions": [{"tokens": ["zz"], "smyth": 1608, "quote": "may, might, can (especially with a negative)"}]}]}
    kinds = {b[0] for b in check(fake, ci)}
    need = {"dup", "missing", "LSJ quote not found", "Smyth quote not found", "construction cites unknown token"}
    print("selftest", "PASS" if need <= kinds else f"FAIL: missing {need - kinds}"); sys.exit(0 if need <= kinds else 1)
crib = json.loads((HERE / "crib.json").read_text())
bad = check(crib, ci)
for b in bad: print(*b)
n = len(crib["tokens"]); m = sum(len(s.get("constructions", [])) for s in crib["sentences"])
print(f"{n} tokens, {m} constructions, {len(bad)} failures")
sys.exit(1 if bad else 0)
