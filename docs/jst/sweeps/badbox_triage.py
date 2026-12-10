"""Sort the bad-box lines' low words (align_check.py on badbox-align-lines.jsonl) as
align_triage.py sorts the ink check's, and list the candidates for an Opus cold read.

    python3 -I docs/jst/sweeps/badbox_triage.py RUN3_DIR RUN2_DIR

Two runs, two boxes: run 2 had column-width boxes without padding (it cut first
letters), run 3 padded boxes (at t2/t3's small scale, short lines read empty). A line
the ink supports under either box is supported; otherwise its low words, from every run
that scored it, are classed with align_triage.classify, kraken's line being that run's
own reading of the box ("read"), not the old short-box reading. Writes
scan/work/badbox-out/candidates.json and prints every count.
"""
import collections, glob, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import align_triage as AT  # noqa: E402
import split_placed as SP  # noqa: E402

W = AT.W


def load(d):
    out = {}
    for f in sorted(glob.glob(str(Path(d) / "t[123].jsonl"))):
        for r in map(json.loads, open(f)):
            out[r["id"]] = r
    return out


def ok(r):
    return bool(r.get("words")) and all(w["score"] is None or w["score"] >= 0.5 for w in r["words"])


def main():
    runs = [load(d) for d in sys.argv[1:3]]
    if not all(runs) or set(runs[0]) != set(runs[1]):
        raise SystemExit("runs missing or over different lines: examined nothing")
    flagged = SP.flagged_lines()
    ruled = set()
    for f in (AT.ROOT / "docs/jst/rulings").glob("*.json"):
        if f.name.startswith(("vn-", "spot-", "probe-")):
            ruled |= set(json.loads(f.read_text()))
    C, L = collections.Counter(), collections.Counter()
    keep = {}
    for i in sorted(runs[0]):
        rs = [r[i] for r in runs]
        if any(ok(r) for r in rs):
            L["supported by the ink"] += 1; continue
        scored = [r for r in rs if r.get("words")]
        if not scored:
            L["not scored by either run"] += 1; continue
        L["low word in every run that scored it"] += 1
        for r in scored:
            r = dict(r, kraken=r.get("read") or "")
            for j, w in enumerate(r["words"]):
                if w["score"] is None or w["score"] >= 0.5:
                    continue
                k = AT.classify(r, j, w, ruled, flagged); C[k] += 1
                if k == "candidate":
                    keep.setdefault(i, {"id": i, "vn": [], "reads": []})
                    if w["w"] not in keep[i]["vn"]:
                        keep[i]["vn"].append(w["w"])
                    if r["kraken"] not in keep[i]["reads"]:
                        keep[i]["reads"].append(r["kraken"])
    out = W / "badbox-out/candidates.json"
    out.write_text(json.dumps(list(keep.values()), ensure_ascii=False, indent=0))
    print(f"{len(runs[0])} lines:")
    for k, v in L.most_common():
        print(f"  {v:5d} {k}")
    print("low words (both runs counted) by class:")
    for k, v in C.most_common():
        print(f"  {v:5d} {k}")
    print(len(keep), "candidate lines ->", out.relative_to(AT.ROOT))


if __name__ == "__main__":
    main()
