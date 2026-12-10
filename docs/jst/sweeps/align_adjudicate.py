"""Decide the ink check's new candidates with Opus's cold reading of each line.

    python3 -I docs/jst/sweeps/align_adjudicate.py

Inputs: scan/work/align-out/new-candidates.json (align_triage.py: VN's word scored low,
kraken read the print otherwise, on a line nobody had flagged) and
scan/work/opus-read/align/chunk-*.jsonl (Opus read each line image without seeing VN).

Per candidate, comparing words with case, accents, ae/æ and punctuation set aside:
  vn-right  Opus has VN's word: kraken misread (often broken type); VN stands
  vn-wrong  Opus lacks VN's word and has one word kraken read that VN lacks, like
            VN's word (similarity 0.6 or more), claimed by no other VN word on the
            line, and not marked unsure: two readers of the ink against VN
  john      anything else (Opus agrees with neither, or is unsure): a card
Writes scan/work/align-out/adj-{vn-right,vn-wrong,john}.jsonl and prints the counts, and
docs/jst/rulings/machine-vn-wrong-2.jsonl for the corrections ledger: whole words, as
machine-vn-wrong-1 has them (a half at a line's edge is joined to the other half on the
neighbouring line, VN's from VN's words there, the print's from kraken's), stops dropped.
"""
import collections, difflib, glob, json, re, unicodedata
from pathlib import Path

W = Path(__file__).resolve().parents[3] / "sources/john-of-st-thomas-vetera-novis/scan/work"


def core(s):
    s = unicodedata.normalize("NFD", s.lower().replace("æ", "ae").replace("œ", "oe"))
    return re.sub(r"[^a-z0-9]", "", s.encode("ascii", "ignore").decode())


def decide(c, opus):
    """c: candidate; opus: {"text", "unsure"} -> (class, print reading or None)."""
    if not opus:
        return "john", None
    ow = {core(w): w for w in opus["text"].split()}
    unsure = {core(w) for w in opus.get("unsure", [])}
    v = core(c["vn"])
    if v in ow:
        return "vn-right", None
    vn_line = {core(w) for w in c.get("vn_line", "").split()}
    alts = [core(w) for w in c["kraken"].split() if core(w) and core(w) not in vn_line and core(w) != v]
    hits = [a for a in alts if a in ow and a not in unsure]
    if len(hits) == 1 and re.search(r"[^\w\-]", ow[hits[0]].strip(".,;:?!»«()[]⁰¹²³⁴⁵⁶⁷⁸⁹†")):
        return "john", None        # a mark inside the print's word: an OCR artifact, not a reading
    if len(hits) == 1 and (v.startswith(hits[0]) or v.endswith(hits[0])):
        return "john", None        # the print's word is a piece of VN's: only the line break differs
    if len(hits) == 1 and difflib.SequenceMatcher(None, v, hits[0]).ratio() >= 0.6:
        return "vn-wrong", ow[hits[0]]
    return "john", None


STOPS = ".,;:?!»«()[]⁰¹²³⁴⁵⁶⁷⁸⁹†"


def neighbour(lid, step):
    t, p, c, n = lid.split("-")
    return f"{t}-{p}-{c}-{int(n) + step:02d}"


def whole(x, cmp_):
    """The candidate as a whole-word machine verdict: join a hyphen-split half with
    its other half on the neighbouring line (VN's half from VN's words, the print's
    from kraken's)."""
    vn, pr = x["vn"].strip(STOPS), (x["print"] or "").strip(STOPS)
    me = cmp_.get(x["id"], {"vn": [], "ocr": []})
    vws = [w for w, _ in me["vn"]]
    if vws and x["vn"] == vws[0]:                       # first word: the end of a word begun above?
        up = cmp_.get(neighbour(x["id"], -1))
        if up and up["vn"] and up["vn"][-1][0].endswith("-") and up["ocr"]:
            vn = up["vn"][-1][0][:-1] + vn
            pr = up["ocr"][-1][0].rstrip("-") + pr
    if vws and x["vn"] == vws[-1] and x["vn"].endswith("-"):   # last word: begun here, ends below
        dn = cmp_.get(neighbour(x["id"], 1))
        if dn and dn["vn"] and dn["ocr"]:
            vn = vn.rstrip("-") + dn["vn"][0][0].strip(STOPS)
            pr = pr.rstrip("-") + dn["ocr"][0][0].strip(STOPS)
    return {"id": x["id"], "class": "ink-check", "vn": vn, "print": pr, "opus_line": x["opus"],
            "basis": "machine: kraken and Opus against VN, after the ink check (not spot-checked)",
            # VN's e for the print's oe (incepit/incoepit) is a VN error: John, 12-08 ("I say that's an error")
            "verdict": "machine: ink check (VN word scored below 0.5), kraken and Opus read the print otherwise"}


def selftest():
    c = {"vn": "fectionem", "kraken": "fectiorem redderet speciem,", "vn_line": "fectionem redderet speciem,"}
    assert decide(c, {"text": "fectiorem redderet speciem,", "unsure": []}) == ("vn-wrong", "fectiorem")
    c = {"vn": "ut", "kraken": "habet vt definiens", "vn_line": "habet ut definiens"}
    assert decide(c, {"text": "habet ut definiens", "unsure": []}) == ("vn-right", None)
    assert decide(c, None) == ("john", None)
    c = {"vn": "eo", "kraken": "masse, ut ad", "vn_line": "eo ut ad"}
    assert decide(c, {"text": "masse, ut ad", "unsure": []}) == ("john", None)   # unlike words: a pairing, not a reading
    c = {"vn": "quidditatem", "kraken": "quiddita:rem et", "vn_line": "quidditatem et"}
    assert decide(c, {"text": "quiddita:rem et", "unsure": []}) == ("john", None)
    c = {"vn": "collimasse,", "kraken": "masse, ut ad", "vn_line": "eo collimasse, ut ad"}
    assert decide(c, {"text": "masse, ut ad", "unsure": []}) == ("john", None)   # a piece of VN's word


def main():
    selftest()
    cands = json.loads((W / "align-out/new-candidates.json").read_text())
    if not cands:
        raise SystemExit("no candidates: examined nothing")
    lines, cmp_ = {}, {}
    for l in map(json.loads, open(W / "cmp-kraken/lines.jsonl")):
        lines[l["id"]] = " ".join(w for w, _ in l["vn"])
        cmp_[l["id"]] = l
    reads = {}
    for f in glob.glob(str(W / "opus-read/align/chunk-*.jsonl")):
        for r in map(json.loads, open(f)):
            reads[r["id"]] = r
    out = collections.defaultdict(list)
    for c in cands:
        c = dict(c, vn_line=lines.get(c["id"], ""))
        k, p = decide(c, reads.get(c["id"]))
        out[k].append(dict(c, opus=(reads.get(c["id"]) or {}).get("text"), print=p))
    claims = collections.Counter((x["id"], core(x["print"])) for x in out["vn-wrong"])
    for x in [x for x in out["vn-wrong"] if claims[(x["id"], core(x["print"]))] > 1]:
        out["vn-wrong"].remove(x); out["john"].append(dict(x, print=None))   # two VN words, one print word
    for x in [x for x in out["vn-wrong"] if re.search(r"[^\w]", whole(x, cmp_)["print"])]:
        out["vn-wrong"].remove(x); out["john"].append(dict(x, print=None))   # a mark inside the joined word
    rows = [json.dumps(whole(x, cmp_), ensure_ascii=False) + "\n" for x in out["vn-wrong"]]
    (W.parents[3] / "docs/jst/rulings/machine-vn-wrong-2.jsonl").write_text("".join(rows))
    for k in ("vn-right", "vn-wrong", "john"):
        with open(W / f"align-out/adj-{k}.jsonl", "w") as f:
            f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out[k]))
    print(len(cands), "candidates;", len(reads), "Opus readings;", {k: len(v) for k, v in out.items()})


if __name__ == "__main__":
    main()
