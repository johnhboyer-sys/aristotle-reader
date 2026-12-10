"""Decide the bad-box lines' low words with Opus's cold reading of each line, by
align_adjudicate.decide (the ink check's rule).

    python3 -I docs/jst/sweeps/badbox_adjudicate.py

Inputs: scan/work/badbox-out/lettered.json (lines with a lettered low word under both
boxes), the two align_check runs in badbox-out/run3 and run2, and
scan/work/opus-read/badbox/chunk-*.jsonl. kraken's line is the padded box's reading
(run 3), or run 2's when run 3 read nothing. Each lettered low word from either run is
one candidate. Lines John has ruled are left to his ruling.
Writes badbox-out/adj-{vn-right,vn-wrong,john}.jsonl and
docs/jst/rulings/machine-vn-wrong-5.jsonl, and prints the counts.
"""
import collections, glob, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import align_adjudicate as AA  # noqa: E402
import badbox_triage as BT  # noqa: E402

W = AA.W
ROOT = W.parents[3]
# The ink is clear on these, but the print's word may be Reiser's misprint that VN fixed: John's cards
# (review page 14), not machine verdicts.
CARDS = {"t2-p0353-R-17"}
BASIS = "machine: kraken and Opus against VN, on the bad-box lines' re-read (not spot-checked)"


def main():
    AA.selftest()
    ids = json.loads((W / "badbox-out/lettered.json").read_text())
    r3, r2 = BT.load(W / "badbox-out/run3"), BT.load(W / "badbox-out/run2")
    reads = {}
    for f in glob.glob(str(W / "opus-read/badbox/chunk-*.jsonl")):
        for r in map(json.loads, open(f)):
            reads[r["id"]] = r
    missing = [i for i in ids if i not in reads]
    if missing:
        raise SystemExit(f"{len(missing)} lines without an Opus reading, e.g. {missing[:3]}")
    ruled = set()
    for f in (ROOT / "docs/jst/rulings").glob("*.json"):
        ruled |= set(json.loads(f.read_text()))
    lines, cmp_ = {}, {}
    for l in map(json.loads, open(W / "cmp-kraken/lines.jsonl")):
        lines[l["id"]] = " ".join(w for w, _ in l["vn"])
        cmp_[l["id"]] = l
    out = collections.defaultdict(list)
    for i in ids:
        if i in ruled:
            out["ruled"].append({"id": i}); continue
        kr = r3[i].get("read") or r2[i].get("read") or ""
        seen = set()
        for r in (r3[i], r2[i]):
            for w in r.get("words") or []:
                if w["score"] is None or w["score"] >= 0.5 or not BT.AT.core(w["w"]) or w["w"] in seen:
                    continue
                seen.add(w["w"])
                c = {"id": i, "vn": w["w"], "kraken": kr, "vn_line": lines.get(i, "")}
                k, p = AA.decide(c, reads[i])
                out[k].append(dict(c, opus=reads[i]["text"], print=p))
    claims = collections.Counter((x["id"], AA.core(x["print"])) for x in out["vn-wrong"])
    for x in [x for x in out["vn-wrong"] if claims[(x["id"], AA.core(x["print"]))] > 1]:
        out["vn-wrong"].remove(x); out["john"].append(dict(x, print=None))
    for x in [x for x in out["vn-wrong"] if re.search(r"[^\w]", AA.whole(x, cmp_)["print"])]:
        out["vn-wrong"].remove(x); out["john"].append(dict(x, print=None))
    for x in [x for x in out["vn-wrong"] if x["id"] in CARDS]:
        out["vn-wrong"].remove(x); out["john"].append(x)
    rows = [json.dumps(dict(AA.whole(x, cmp_), basis=BASIS, **{"class": "bad-box"}), ensure_ascii=False) + "\n"
            for x in out["vn-wrong"]]
    (ROOT / "docs/jst/rulings/machine-vn-wrong-5.jsonl").write_text("".join(rows))
    for k in ("vn-right", "vn-wrong", "john"):
        with open(W / f"badbox-out/adj-{k}.jsonl", "w") as f:
            f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out[k]))
    print(len(ids), "lines;", len(reads), "Opus readings;", {k: len(v) for k, v in out.items()})


if __name__ == "__main__":
    main()
