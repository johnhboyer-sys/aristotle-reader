"""Review page for the full-width step's cards (fullwidth_adjudicate.py's adj-john.jsonl).

    python3 -I docs/jst/review/fullwidth_cards.py OUT_DIR

Each card's row 1 is Opus's cold reading of the line, named with kraken when kraken's
reading has the same words. Builds with line_review.py from the joined lines
(scan/work/fullwidth/lines.jsonl), cropped as every card is.
"""
import glob, json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
FW = W / "fullwidth"
sys.path.insert(0, str(ROOT / "docs/jst/sweeps"))
import align_adjudicate as AA  # noqa: E402


def main():
    out = Path(sys.argv[1])
    ids = sorted({x["id"] for x in map(json.loads, open(FW / "adj-john.jsonl"))})
    if not ids:
        raise SystemExit("adj-john.jsonl is empty: no cards")
    reads = {}
    for f in glob.glob(str(W / "opus-read/fullwidth/chunk-*.jsonl")) + glob.glob(str(W / "opus-read/p405*/chunk-*.jsonl")):
        reads.update({r["id"]: r for r in map(json.loads, open(f))})
    kr = {i: l for i, l in ((l["id"], l) for l in map(json.loads, open(FW / "lines-read.jsonl")))}
    with tempfile.TemporaryDirectory() as td:
        lines, idf = Path(td) / "lines.jsonl", Path(td) / "ids.jsonl"
        with open(lines, "w") as f:
            for l in map(json.loads, open(FW / "lines.jsonl")):
                f.write(json.dumps(dict(l, n_diff=1), ensure_ascii=False) + "\n")
        idf.write_text("".join(json.dumps({"id": i}) + "\n" for i in ids))
        subprocess.run([sys.executable, "-I", str(HERE / "line_review.py"), "build", "--lines", str(lines),
                        "--pdfs", str(S), "--out", str(out), "--ids", str(idf),
                        "--title", "JST · full-width and re-cut pages"], check=True)
    q = json.loads((out / "queue.json").read_text())
    for e in q["entries"]:
        same = [AA.core(w) for w in reads[e["id"]]["text"].split()] == [AA.core(w) for w, _ in kr[e["id"]]["ocr"]]
        e["ocr"] = [[w, None] for w in reads[e["id"]]["text"].split()]   # row 1: Opus's reading
        e["alt_name"] = "kraken, Opus" if same else "Opus"
        e["note"] = "kraken: " + " ".join(w for w, _ in kr[e["id"]]["ocr"])
    (out / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0))
    print(len(q["entries"]), "cards ->", out / "queue.json")


if __name__ == "__main__":
    main()
