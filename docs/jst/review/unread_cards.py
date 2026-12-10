"""Review page for the lines Tesseract never read (unread_adjudicate.py's adj-john.jsonl)
and the machine verdicts a new line build made stale (build_ledger.py's
stale-verdicts.jsonl).

    uv run -q --with pillow python -I docs/jst/review/unread_cards.py OUT_DIR DROPPED_DIR

Each card's row 1 is Opus's cold reading of the line (for a stale verdict, the line Opus
read when the verdict was made), named with kraken when kraken has the same words; the
note gives kraken's reading.  An unread line is cut at the height read_unread.py fitted
("rbox"), not blla's taller box.  Run prune_queue.py and tall_crops.py on OUT_DIR after.

A line VN places no words on is a line VN dropped, or a heading.  Headings (all capitals)
are left out: the ledger does not edit VN's headings.  The others go to DROPPED_DIR as
page 21's cards are (dropped_cards.py): top row Opus's reading, the text to insert; row 1
kraken's; the note VN's text across the gap.  Serve it with rulings named
vn-dropped-lines-*.json, which the ledger reads as dropped lines.
"""
import glob, json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
sys.path.insert(0, str(ROOT / "docs/jst/sweeps"))
import align_adjudicate as AA  # noqa: E402


def all_caps(text):
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and all(c.isupper() for c in letters)


def dropped(ids, lines, rbox, opus, out):
    """Cards for lines VN places no words on, as dropped_cards.py makes them."""
    from PIL import Image
    import re
    sys.path.insert(0, str(HERE)); import line_review as LR
    if not ids:
        return
    pdfs = {f"t{m.group(1)}": p for p in S.glob("*.pdf") if (m := re.search(r"\]-(\d)-", p.name))}
    cols = LR.column_edges(lines)
    col = {}
    for l in lines:
        col.setdefault((l["tome"], l["page"], l["col"]), []).append(l)
    (out / "crops").mkdir(parents=True, exist_ok=True)
    entries = []
    for i in ids:
        r = next(l for l in lines if l["id"] == i)
        c = sorted(col[(r["tome"], r["page"], r["col"])], key=lambda l: float(l["line"]))
        k = [l["id"] for l in c].index(i)
        prev, nxt = (c[k - 1] if k else {}), (c[k + 1] if k + 1 < len(c) else {})
        note = ("VN: … " + " ".join(w for w, _ in prev.get("vn", [])) + "  ‖  "
                + " ".join(w for w, _ in nxt.get("vn", [])) + " …")
        b = [r["lbox"][0], rbox[i][1], r["lbox"][2], rbox[i][3]]
        e = {**r, "lbox": b, "base": opus[i], "base_name": "Opus", "alt_name": "kraken",
             "accept_label": "Accept: VN dropped this line", "note": note}
        img = Image.open(LR.page_image(pdfs[r["tome"]], int(r["page"]), W / "john-q/pages"))
        box = LR.ink_box(e, cols, img.width, img.height, 6)
        img.crop(box).save(out / "crops" / f"{i}.png")
        e.update(crop=[box[2] - box[0], box[3] - box[1]], crop_box=list(box),
                 vn_x=[None] * len(opus[i].split()), ocr=[[w, None] for w, _ in r["ocr"]])
        entries.append(e)
    q = {"group": "JST · lines VN dropped, among the lines Tesseract never read (top row: Opus's reading of the print)",
         "made_from": str(W / "cmp-kraken/lines.jsonl"), "seed": 0,
         "n_diff": len(entries), "n_agree": 0, "entries": entries}
    (out / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{len(entries)} dropped-line cards -> {out / 'queue.json'}")


def main():
    out = Path(sys.argv[1])
    opus = {}
    for f in glob.glob(str(W / "opus-read/unread/chunk-*.jsonl")):
        opus.update({r["id"]: r["text"] for r in map(json.loads, open(f, encoding="utf-8"))})
    for r in map(json.loads, open(W / "stale-verdicts.jsonl", encoding="utf-8")):
        opus[r["id"]] = r["opus_line"]
    ids = sorted({x["id"] for x in map(json.loads, open(W / "unread/adj-john.jsonl", encoding="utf-8"))}
                 | {x["id"] for x in map(json.loads, open(W / "stale-verdicts.jsonl", encoding="utf-8"))})
    if not ids:
        raise SystemExit("no cards: adj-john.jsonl and stale-verdicts.jsonl are empty")
    rbox = {r["id"]: r["rbox"] for r in map(json.loads, open(W / "unread/read.jsonl", encoding="utf-8"))}
    all_lines = [json.loads(l) for l in open(W / "cmp-kraken/lines.jsonl", encoding="utf-8")]
    bad = sorted(i for i in ids if not opus.get(i, "").strip())
    if bad:
        raise SystemExit(f"no Opus reading for {bad}")
    empty = {l["id"] for l in all_lines if l["id"] in ids and not l["vn"]}
    if any(i not in rbox for i in empty):    # a stale verdict's Tesseract line that VN's words all left
        raise SystemExit(f"lines with no VN words that are not unread lines: {sorted(i for i in empty if i not in rbox)}")
    dropped(sorted(i for i in empty if not all_caps(opus[i])), all_lines, rbox, opus, Path(sys.argv[2]))
    print("headings VN places no words on, left out:", sorted(i for i in empty if all_caps(opus[i])))
    ids = [i for i in ids if i not in empty]
    kr = {}
    with tempfile.TemporaryDirectory() as td:
        lines, idf = Path(td) / "lines.jsonl", Path(td) / "ids.jsonl"
        with open(lines, "w", encoding="utf-8") as f:
            for l in all_lines:
                l = dict(l)
                if l["id"] in rbox:
                    l["lbox"] = [l["lbox"][0], rbox[l["id"]][1], l["lbox"][2], rbox[l["id"]][3]]
                if l["id"] in ids:
                    kr[l["id"]] = " ".join(w for w, _ in l["ocr"])
                f.write(json.dumps(dict(l, n_diff=max(1, l.get("n_diff", 0))), ensure_ascii=False) + "\n")
        idf.write_text("".join(json.dumps({"id": i}) + "\n" for i in ids))
        subprocess.run([sys.executable, "-I", str(HERE / "line_review.py"), "build", "--lines", str(lines),
                        "--pdfs", str(S), "--out", str(out), "--ids", str(idf),
                        "--title", "JST · lines Tesseract never read"], check=True)
    q = json.loads((out / "queue.json").read_text(encoding="utf-8"))
    for e in q["entries"]:
        same = [AA.core(w) for w in opus[e["id"]].split()] == [AA.core(w) for w in kr[e["id"]].split()]
        e["ocr"] = [[w, None] for w in opus[e["id"]].split()]   # row 1: Opus's reading
        e["alt_name"] = "kraken, Opus" if same else "Opus"
        e["note"] = "kraken: " + kr[e["id"]]
    (out / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0), encoding="utf-8")
    print(len(q["entries"]), "cards ->", out / "queue.json")


if __name__ == "__main__":
    main()
