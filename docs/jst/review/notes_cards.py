"""Review page for the footnote ink check's doubts (notes_ink_adjudicate.py).

    python3 -I docs/jst/review/notes_cards.py OUT_DIR
    python3 -I docs/jst/review/kraken_row.py OUT_DIR       (row 3; drops signature lines)
    python3 -I docs/jst/review/notes_misfiled.py OUT_DIR   (drops main-text lines filed as notes)

One card per note line with a doubt: a VN word the ink did not support and the readers
did not settle (adj-john), one Opus has not read from the page-wide crop (adj-need-opus),
or a place the earlier footnote comparison left for John (adj-earlier-card: VN lacks the
print's words, or VN's word is not on a line the ink check scored). Row 1 is Opus's
reading, from the page-wide crop where there is one (opus-read/notes4); the note gives
kraken's reading and the doubted words. Crops are the page-wide boxes of
notes-ink/align-lines.jsonl.
"""
import collections, glob, json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
NI = W / "notes-ink"
sys.path.insert(0, str(ROOT / "docs/jst/sweeps"))
import align_adjudicate as AA  # noqa: E402
import inkbox_sort as IS  # noqa: E402   (conv, run: VN's conventions aside, letters in a row)
from notes_ink_adjudicate import WIDE  # noqa: E402
import badbox_triage as BT  # noqa: E402


def main():
    out = Path(sys.argv[1])
    doubt = collections.defaultdict(list)
    for k in ("john", "need-opus"):
        for x in map(json.loads, open(NI / f"adj-{k}.jsonl")):
            doubt[x["id"]].append(f"VN {x['vn']}")
    for x in map(json.loads, open(NI / "adj-earlier-card.jsonl")):
        what = {"insert": f"print has {x['opus']}, VN lacks it", "delete": f"VN {x['vn']}, print lacks it"}.get(
            x["tag"], f"VN {x['vn']}, print {x['opus']}")
        doubt[x["lines"][0]].append(what)
    if not doubt:
        raise SystemExit("no doubts: no cards")
    reads = {}
    for f in sorted(glob.glob(str(W / "opus-read/notes*/chunk-*.jsonl"))):   # notes4 last: page-wide wins
        for l in open(f, encoding="utf-8"):
            try:
                r = json.loads(l); reads[r["id"]] = dict(r, wide=Path(f).parent.name in WIDE)
            except ValueError:
                pass
    run = BT.load(NI / "run")
    box = {r["id"]: r["lbox"] for r in map(json.loads, open(NI / "align-lines.jsonl"))}
    lines = {l["id"]: l for l in map(json.loads, open(NI / "lines.jsonl", encoding="utf-8"))}
    half = {l["joined"]: i for i, l in lines.items() if l.get("joined")}   # a right half now joined to its left
    for r, i in half.items():
        if r in doubt:
            doubt[i] += doubt.pop(r)
    missing = [i for i in doubt if i not in lines]
    if missing:
        raise SystemExit(f"{len(missing)} doubted lines not in lines.jsonl, e.g. {missing[:3]}")
    # a line Opus read from the page-wide crop whose letters VN has, on it or across the
    # note lines either side, needs no card (as on every page: Opus = VN, VN stands)
    vn = lambda i: " ".join(w for w, _ in lines[i]["vn"]) if i in lines else ""
    def nb(i, d):
        t, p, c, n = i.split("-")
        return f"{t}-{p}-{c}-n{int(n[1:]) + d:02d}"
    settled = [i for i in doubt if reads.get(i, {}).get("wide") and IS.run(reads[i]["text"])
               and IS.run(reads[i]["text"]) in IS.run(" ".join(vn(nb(i, d)) for d in (-1, 0, 1)))]
    for i in settled:
        del doubt[i]
    print(len(settled), "doubted lines settled: Opus's page-wide reading is VN's text")
    with tempfile.TemporaryDirectory() as td:
        lf, idf = Path(td) / "lines.jsonl", Path(td) / "ids.jsonl"
        with open(lf, "w") as f:
            for i in doubt:
                l = lines[i]
                f.write(json.dumps(dict(l, lbox=box[i], n_diff=1, ocr=[[w, box[i]] for w, _ in l["ocr"]],
                                        vn=[[w, box[i]] for w, _ in l["vn"]]), ensure_ascii=False) + "\n")
        idf.write_text("".join(json.dumps({"id": i}) + "\n" for i in sorted(doubt)))
        subprocess.run([sys.executable, "-I", str(HERE / "line_review.py"), "build", "--lines", str(lf),
                        "--pdfs", str(S), "--out", str(out), "--ids", str(idf),
                        "--title", "JST · footnotes against the ink"], check=True)
    q = json.loads((out / "queue.json").read_text())
    for e in q["entries"]:
        i = e["id"]
        kr = (run.get(i) or {}).get("read") or ""
        r = reads.get(i)
        if r:
            same = [AA.core(w) for w in r["text"].split()] == [AA.core(w) for w in kr.split()]
            e["ocr"] = [[w, None] for w in r["text"].split()]   # row 1: Opus's reading
            e["alt_name"] = "kraken, Opus" if same else "Opus"
        else:
            e["ocr"] = [[w, None] for w in kr.split()]
            e["alt_name"] = "kraken"
        e["note"] = "doubt: " + "; ".join(doubt[i]) + " · kraken: " + kr
    (out / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0))
    print(len(q["entries"]), "cards ->", out / "queue.json")


if __name__ == "__main__":
    main()
