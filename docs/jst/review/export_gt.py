"""Ruled lines -> kraken ground truth: one line image and one .gt.txt per line.

Usage: python export_gt.py OUT_DIR QDIR:RULINGS.json [QDIR:RULINGS.json ...]

The image is the review page's crop (full scan resolution); the text is John's ruling,
NFC. Only ruled lines are written, and none listed in docs/jst/rulings/bad-crops.txt
(a crop that holds two lines or cuts the line short). Train with `ketos train -f path OUT_DIR/*.png`.
"""
import json, shutil, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from line_review import guillemets  # noqa: E402


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    bad = set((Path(__file__).parent.parent / "rulings" / "bad-crops.txt").read_text().split())
    total = 0
    for pair in sys.argv[2:]:
        qdir, rulings = (Path(x) for x in pair.split(":", 1))
        ids = {e["id"] for e in json.loads((qdir / "queue.json").read_text())["entries"]}
        R = json.loads(rulings.read_text()) if rulings.exists() else {}
        n = 0
        for sid, r in R.items():
            if sid not in ids or sid in bad:   # a ruling from another queue on the same rulings file, or a bad crop
                continue
            crop = qdir / "crops" / f"{sid}.png"
            if not crop.exists():
                sys.exit(f"{crop}: missing")
            shutil.copyfile(crop, out / f"{sid}.png")
            text = guillemets(" ".join(unicodedata.normalize("NFC", r["detail"]).split()))   # one spacing for all
            (out / f"{sid}.gt.txt").write_text(text + "\n", encoding="utf-8")
            n += 1
        print(f"{rulings.name}: {n} of {len(ids)} queue lines ruled")
        total += n
    print(total, "lines ->", out)


if __name__ == "__main__":
    main()
