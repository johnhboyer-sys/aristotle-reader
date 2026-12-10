"""Decide the full-width preface lines: VN against kraken (the ink check on the joined
lines) and Opus's cold reading, by align_adjudicate.decide (the ink check's rule).

    python3 -I docs/jst/sweeps/fullwidth_adjudicate.py

Inputs: scan/work/fullwidth/lines.jsonl (fullwidth_lines.py), the align_check run on
those lines in fullwidth/run (Kaggle kernel jst-fullwidth), and
opus-read/fullwidth/chunk-*.jsonl and opus-read/p405*/ (t2 p. 405, re-cut at its gutter).
1. Each lettered word of VN's scored below 0.5 is a candidate for decide():
   vn-right, vn-wrong (a machine verdict), or john (a card).
2. Every other place where Opus's words differ from VN's (case, accents, ae/æ, and
   punctuation set aside): one VN word goes to decide() too (kraken and Opus against
   VN: the three-reader rule); else a card when kraken's reading agrees with Opus there,
   set aside when kraken agrees with VN (Opus alone against two).
A line with no VN words is print-only (headings VN keeps as section titles, page
signatures, footnote lines): listed, not carded. CUT_BOX lines: VN stands.
Writes fullwidth/adj-{vn-right,vn-wrong,john,opus-alone,print-only}.jsonl, fullwidth/lines-read.jsonl
(the joined lines with kraken's reading as their print text, for the ledger), and
docs/jst/rulings/machine-vn-wrong-7.jsonl; prints the counts.
"""
import collections, difflib, glob, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import align_adjudicate as AA  # noqa: E402
import badbox_triage as BT  # noqa: E402

W = AA.W
ROOT = W.parents[3]
FW = W / "fullwidth"
BASIS = "machine: kraken and Opus against VN, on the full-width preface lines (not spot-checked)"
# Tesseract's box starts inside the line ("tor hanc dedicationem præfixit:"): both readers saw a
# piece; the page shows "Huic tertiæ Philosophiæ parti auctor hanc ...", VN's words (Claude, 12-09)
CUT_BOX = {"t2-p0554-F-17"}
RULING_GLOBS = ["vn-adj-p*.json", "spot-vn-wrong-*.json", "probe-p*.json", "vn-dropped-lines*.json"]   # build_ledger's


def diff_hunks(vn_words, opus_words):
    """(VN words, Opus words) for each place the two differ, compared by core."""
    a = [w for w in vn_words if AA.core(w)]
    b = [w for w in opus_words if AA.core(w)]
    sm = difflib.SequenceMatcher(None, [AA.core(w) for w in a], [AA.core(w) for w in b], autojunk=False)
    return [(a[i1:i2], b[j1:j2]) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal"]


def selftest():
    assert diff_hunks(["diffuere,", "in"], ["diffluere,", "in"]) == [(["diffuere,"], ["diffluere,"])]
    assert diff_hunks(["praefatione", "*Prima*"], ["præfatione", "Prima"]) == []
    assert diff_hunks(["a", "b"], ["a", "x", "b"]) == [([], ["x"])]


def main():
    AA.selftest(); selftest()
    lines = {l["id"]: l for l in map(json.loads, open(FW / "lines.jsonl", encoding="utf-8"))}
    run = BT.load(FW / "run")
    if set(run) != set(lines):
        raise SystemExit(f"the run has {len(run)} lines, fullwidth_lines.py {len(lines)}: examined nothing")
    reads = {}
    for f in glob.glob(str(W / "opus-read/fullwidth/chunk-*.jsonl")) + glob.glob(str(W / "opus-read/p405*/chunk-*.jsonl")):
        for r in map(json.loads, open(f)):
            reads[r["id"]] = r
    missing = [i for i in lines if i not in reads]
    if missing:
        raise SystemExit(f"{len(missing)} lines without an Opus reading, e.g. {missing[:3]}")
    ruled = set()
    for pat in RULING_GLOBS:   # John's rulings, as the ledger reads them (not the ground-truth batches)
        for f in (ROOT / "docs/jst/rulings").glob(pat):
            ruled |= set(json.loads(f.read_text()))
    # the joined lines with kraken's own reading as their print text (whole() and the ledger use it)
    cmp_ = {i: dict(l, ocr=[[w, None] for w in (run[i].get("read") or "").split()]) for i, l in lines.items()}
    out = collections.defaultdict(list)
    n_low = 0
    for i, l in lines.items():
        if i in ruled:
            out["ruled"].append({"id": i}); continue
        vn_words = [w for w, _ in l["vn"]]
        kr = run[i].get("read") or ""
        if not vn_words:
            out["print-only"].append({"id": i, "opus": reads[i]["text"], "kraken": kr}); continue
        if i in CUT_BOX:
            out["vn-right"].append({"id": i, "vn": " ".join(vn_words), "kraken": kr, "note": "cut box"}); continue
        c0 = {"id": i, "kraken": kr, "vn_line": " ".join(vn_words)}
        done = set()   # VN words settled in step 1
        for w in run[i].get("words") or []:
            if w["score"] is None or w["score"] >= 0.5 or not BT.AT.core(w["w"]) or w["w"] in done:
                continue
            n_low += 1
            done.add(w["w"])
            c = dict(c0, vn=w["w"])
            k, p = AA.decide(c, reads[i])
            out[k].append(dict(c, opus=reads[i]["text"], print=p))
        kcore = collections.Counter(AA.core(w) for w in kr.split())
        for vs, os_ in diff_hunks(vn_words, reads[i]["text"].split()):
            if any(AA.core(v) in {AA.core(d) for d in done} for v in vs):
                continue
            x = dict(c0, vn=" ".join(vs), opus=reads[i]["text"], opus_words=" ".join(os_), print=None)
            if len(vs) == 1:
                k, p = AA.decide(dict(c0, vn=vs[0]), reads[i])
                if k == "vn-wrong":
                    out[k].append(dict(x, print=p, high=True)); continue
            k_has_opus = all(kcore[AA.core(o)] for o in os_)
            k_has_vn = vs and all(kcore[AA.core(v)] for v in vs)
            out["opus-alone" if k_has_vn and not k_has_opus else "john"].append(x)
    claims = collections.Counter((x["id"], AA.core(x["print"])) for x in out["vn-wrong"])
    for x in [x for x in out["vn-wrong"] if claims[(x["id"], AA.core(x["print"]))] > 1]:
        out["vn-wrong"].remove(x); out["john"].append(dict(x, print=None))
    for x in [x for x in out["vn-wrong"] if re.search(r"[^\w]", AA.whole(x, cmp_)["print"])]:
        out["vn-wrong"].remove(x); out["john"].append(dict(x, print=None))
    HIGH = "machine: kraken and Opus read the print otherwise (VN's word scored 0.5 or more in the ink check)"
    rows = [json.dumps(dict(AA.whole(x, cmp_), basis=BASIS, **{"class": "full-width"},
                            **({"verdict": HIGH} if x.get("high") else {})), ensure_ascii=False) + "\n"
            for x in out["vn-wrong"]]
    (ROOT / "docs/jst/rulings/machine-vn-wrong-7.jsonl").write_text("".join(rows))
    for k in ("vn-right", "vn-wrong", "john", "opus-alone", "print-only"):
        with open(FW / f"adj-{k}.jsonl", "w") as f:
            f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out[k]))
    with open(FW / "lines-read.jsonl", "w", encoding="utf-8") as f:
        f.write("".join(json.dumps(l, ensure_ascii=False) + "\n" for l in cmp_.values()))
    print(len(lines), "lines;", n_low, "low words;", {k: len(v) for k, v in out.items()},
          "; cards on", len({x["id"] for x in out["john"]}), "lines")


if __name__ == "__main__":
    main()
