"""Pack the input for align_check.py: one line per printed body line kraken read that has
VN words placed on it (read-ft2 for the box and kraken's text, cmp-kraken/lines.jsonl
for VN's words).

    python3 -I docs/jst/review/align_lines.py   -> scan/work/align-lines.jsonl.gz
"""
import collections, gzip, json
from pathlib import Path

W = Path(__file__).resolve().parents[3] / "sources/john-of-st-thomas-vetera-novis/scan/work"


def main():
    vn = {}
    for l in open(W / "cmp-kraken/lines.jsonl"):
        r = json.loads(l)
        if r["vn"]:
            vn[r["id"]] = [w for w, _ in r["vn"]]
    n = collections.Counter()
    with gzip.open(W / "align-lines.jsonl.gz", "wt") as f:
        for t in ("t1", "t2", "t3"):
            for l in open(W / f"read-ft2/{t}.jsonl"):
                r = json.loads(l)
                if r["kind"] == "body" and r["id"] in vn:
                    f.write(json.dumps({"id": r["id"], "lbox": r["lbox"], "text": r["text"], "vn": vn[r["id"]]},
                                       ensure_ascii=False) + "\n")
                    n[t] += 1
    if not n:
        raise SystemExit("no lines written: examined nothing")
    print(dict(n), sum(n.values()), "lines ->", W / "align-lines.jsonl.gz")


if __name__ == "__main__":
    main()
