"""Add kraken's reading to review cards as a second choice, row 3 (John 2026-12-09: "show
kraken readings along opus as choices"), where it differs from row 1; and take off the
cards on the printer's signature line at a page's foot ("8 — Io. a S. Thoma, Cursus
Phil., I.": the sheet mark, not text; VN rightly leaves it out).

    python3 -I docs/jst/review/kraken_row.py QUEUE_DIR...

Body lines take kraken's reading from read-ft2 (the fine-tuned model's read of every
line); footnote lines (ids with -n) from the page-wide ink-check run (notes-ink/run).
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W = ROOT / "sources/john-of-st-thomas-vetera-novis/scan/work"
sys.path.insert(0, str(ROOT / "docs/jst/sweeps"))
import badbox_triage as BT  # noqa: E402

SIGNATURE = re.compile(r"Thoma,?\s+Cursus\s+Phil", re.I)


def main():
    kr = {}
    for t in ("t1", "t2", "t3"):
        for l in open(W / f"read-ft2/{t}.jsonl", encoding="utf-8"):
            r = json.loads(l); kr[r["id"]] = r.get("text") or ""
    kr.update({i: r.get("read") or "" for i, r in BT.load(W / "notes-ink/run").items()})
    for d in map(Path, sys.argv[1:]):
        q = json.loads((d / "queue.json").read_text())
        keep, added, sig = [], 0, 0
        for e in q["entries"]:
            row1 = " ".join(w for w, _ in e["ocr"])
            if SIGNATURE.search(row1) or SIGNATURE.search(kr.get(e["id"], "")):
                sig += 1; continue
            k = kr.get(e["id"], "").split()
            if k and k != row1.split():
                e["alt2"], e["alt2_name"] = k, "kraken"; added += 1
            keep.append(e)
        q["entries"] = keep
        (d / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0))
        print(f"{d.name}: {len(keep)} cards, kraken row on {added}, signature lines dropped {sig}")


if __name__ == "__main__":
    main()
