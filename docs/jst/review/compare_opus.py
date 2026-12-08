"""Opus cold reads against the review queue's VN line (diplomatic), exactly, after NFC and space folding.

Usage: python compare_opus.py QDIR READ_DIR [--rulings R.json]
READ_DIR holds chunk-*.jsonl ({"id", "text", "unsure"}). Prints agreement, and writes
READ_DIR/differ.jsonl (lines where Opus and VN differ, or Opus was unsure) for John's queue.
With --rulings, also scores Opus and VN against John's rulings where he has ruled.
"""
import argparse, json, re, unicodedata
from pathlib import Path


def norm(s):
    """Spacing inside quotation marks is not counted: Reiser's is a thin space that
    readers see inconsistently, and export_gt sets one spacing for all."""
    s = " ".join(unicodedata.normalize("NFC", s).split())
    return re.sub(r"\s+(?=[»”])|(?<=[«„“])\s+", "", s)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("qdir"); ap.add_argument("read_dir"); ap.add_argument("--rulings")
    a = ap.parse_args()
    q = {e["id"]: e for e in json.loads((Path(a.qdir) / "queue.json").read_text())["entries"]}
    reads = {}
    for f in sorted(Path(a.read_dir).glob("chunk-*.jsonl")):
        for l in open(f, encoding="utf-8"):
            if l.strip():
                r = json.loads(l); reads[r["id"]] = r
    missing = set(q) - set(reads)
    same = [i for i in reads if i in q and norm(reads[i]["text"]) == norm(q[i]["base"]) and not reads[i].get("unsure")]
    differ = [i for i in reads if i in q and i not in same]
    print(f"{len(reads)} read of {len(q)} ({len(missing)} not read); agree exactly {len(same)}, differ or unsure {len(differ)}")
    with open(Path(a.read_dir) / "differ.jsonl", "w", encoding="utf-8") as out:
        for i in sorted(differ):
            out.write(json.dumps({"id": i, "vn": q[i]["base"], "opus": reads[i]["text"], "unsure": reads[i].get("unsure", [])}, ensure_ascii=False) + "\n")
    if a.rulings and Path(a.rulings).exists():
        R = json.loads(Path(a.rulings).read_text())
        ruled = [i for i in R if i in reads]
        ok_o = sum(norm(reads[i]["text"]) == norm(R[i]["detail"]) for i in ruled)
        ok_v = sum(norm(q[i]["base"]) == norm(R[i]["detail"]) for i in ruled)
        both = [i for i in ruled if i in same and norm(R[i]["detail"]) != norm(q[i]["base"])]
        print(f"against John's {len(ruled)} rulings: Opus right {ok_o}, VN right {ok_v}; Opus and VN agreed but John corrected: {len(both)} {both[:10]}")


if __name__ == "__main__":
    main()
