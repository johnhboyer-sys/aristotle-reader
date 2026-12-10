"""Take off the footnote page the cards on main-text lines Tesseract filed as notes, where
VN's row is a footnote set beside a line of the text (t2 p. 324 R 1: the print "sius
agentis, ut docet Philosophus", VN "Lu — ut explicatum"; John 2026-12-09: "is this for
part of a line or whole line?").

    python3 -I docs/jst/review/notes_misfiled.py QUEUE_DIR

A card goes when under SHARE of VN's words are in either reading AND neither reading opens
with a note number: a real note whose text VN has wrong ("4) Lu ergo." against VN's
"4) Lu — Tempus autem ...") keeps its card. A ruled card stays.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "docs/jst/sweeps"))
import notes_ink_adjudicate as N  # noqa: E402


def main():
    d = Path(sys.argv[1])
    q = json.loads((d / "queue.json").read_text())
    f = ROOT / "docs/jst/rulings" / f"vn-adj-{d.name}.json"
    ruled = json.loads(f.read_text()) if f.exists() else {}
    keep, drop = [], []
    for e in q["entries"]:
        vn = [w for w, _ in e["vn"]]
        reads = [" ".join(w for w, _ in e["ocr"]), " ".join(e.get("alt2", []))]
        numbered = any(r.split() and N.NUM.fullmatch(r.split()[0]) for r in reads)
        misfiled = max(N.share(vn, r) for r in reads) < N.SHARE and not numbered
        (drop if misfiled and e["id"] not in ruled else keep).append(e)
    for e in drop:
        print("dropped", e["id"], "| VN:", " ".join(w for w, _ in e["vn"])[:50], "| print:", " ".join(w for w, _ in e["ocr"])[:50])
    q["entries"] = keep
    (d / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0))
    print(len(keep), "cards kept,", len(drop), "dropped")


if __name__ == "__main__":
    main()
