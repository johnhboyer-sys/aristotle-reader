"""Review page for the lines no reader had seen whole whose column-wide Opus reading
differs from VN in wording (sweeps/inkbox-cards.json, from inkbox_sort.py), less the
cœl- lines John's rule already settles.

    uv run -q --with pillow python -I docs/jst/review/inkbox_cards.py OUT_DIR

Row 1 is Opus's reading of the column-wide crop.
"""
import glob, json, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"


def main():
    out = Path(sys.argv[1])
    op = {}
    for f in glob.glob(str(W / "opus-read/inkbox/chunk-*.jsonl")):
        for l in open(f, encoding="utf-8"):
            r = json.loads(l); op[r["id"]] = r["text"]
    by = {json.loads(l)["id"]: json.loads(l) for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8")}
    vn = lambda i: " ".join(w for w, _ in by[i]["vn"])
    coel = lambda i: re.sub(r"c(ae|æ)l", "cœl", vn(i)) == op[i] and vn(i) != op[i]
    ids = [i for i in json.loads((W / "sweeps/inkbox-cards.json").read_text()) if not coel(i)]
    if not ids:
        raise SystemExit("no cards")
    with tempfile.TemporaryDirectory() as td:
        lf, idf = Path(td) / "lines.jsonl", Path(td) / "ids.jsonl"
        with open(lf, "w") as f:
            for i in ids:
                f.write(json.dumps(dict(by[i], n_diff=1), ensure_ascii=False) + "\n")
        idf.write_text("".join(json.dumps({"id": i}) + "\n" for i in ids))
        subprocess.run([sys.executable, "-I", str(HERE / "line_review.py"), "build", "--lines", str(lf),
                        "--pdfs", str(S), "--out", str(out), "--ids", str(idf),
                        "--title", "JST · lines no reader had seen whole"], check=True)
    q = json.loads((out / "queue.json").read_text())
    for e in q["entries"]:
        e["ocr"] = [[w, None] for w in op[e["id"]].split()]
        e["alt_name"] = "Opus"
    (out / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0))
    print(len(q["entries"]), "cards ->", out / "queue.json")


if __name__ == "__main__":
    main()
