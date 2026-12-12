"""Cards for printed lines VN left out (eye-skip: t1 p. 496 R 8).

    python3 -I docs/jst/review/dropped_cards.py IDS.json OUT_DIR [--lines]

IDS.json: a list of line ids (cmp-kraken ids), or {id: note} where the note is given (a long
gap's lines have no VN words on either side; tome_align knows VN's text across it). Each card's top row is kraken's
reading of the printed line, the text to insert; row 1 is Tesseract's. The note
shows VN's running text across the gap (‖), so the card shows both the ink and
what VN joined. Accepting a card means: VN dropped this line, and it reads so.

--lines: cards for printed lines that hold VN's words but read otherwise (an error found on
the ink); the note gives VN's words for the line, and accepting means the print reads so.
Their rulings go in a vn-adj-p*.json file, which the ledger reads as line rulings.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import line_review as LR

W = Path("sources/john-of-st-thomas-vetera-novis/scan/work")
SCAN = Path("sources/john-of-st-thomas-vetera-novis/scan")


def load(path, pages):
    out = {}
    for l in open(path, encoding="utf-8"):
        r = json.loads(l)
        if (r["tome"], r["page"]) in pages:
            out[r["id"]] = r
    return out


def main(ids_path, out_dir, lines=False):
    from PIL import Image
    ids = json.load(open(ids_path))
    notes = ids if isinstance(ids, dict) else {}
    ids = list(ids)
    pages = {(i[:2], int(i[4:8])) for i in ids}
    kr = load(W / "cmp-kraken/lines.jsonl", pages)
    ts = load(W / "cmp/lines.jsonl", pages)
    # an unread line (`+uN`, `+tN`) has no Tesseract reading: its second row stays empty
    missing = [i for i in ids if i not in kr or (i not in ts and "+" not in i)]
    if missing:
        raise SystemExit(f"not in both line files: {missing}")
    pdfs = {f"t{p.name.split(']-')[1][0]}": p for p in SCAN.glob("*.pdf") if "]-" in p.name}
    if len(pdfs) != 3:
        raise SystemExit(f"{SCAN}: expected three tome PDFs, found {sorted(pdfs)}")
    cols = LR.column_edges(list(kr.values()))
    out = Path(out_dir); (out / "crops").mkdir(parents=True, exist_ok=True)
    cache = W / "john-q/pages"
    entries = []
    for i in ids:
        r = kr[i]
        if r["vn"] and not lines:
            raise SystemExit(f"{i}: VN places words on this line; not a dropped line")
        if i in notes:
            note = notes[i]
            label = "Accept: the print reads so" if lines else "Accept: VN dropped this line"
        elif lines:
            note = "VN on this line: " + " ".join(w for w, _ in r["vn"])
            label = "Accept: the print reads so"
        else:
            # neighbours by reading order: an unread line's number is fractional (39.4)
            col = sorted((x for x in kr.values() if (x["tome"], x["page"], x["col"]) ==
                          (r["tome"], r["page"], r["col"])), key=lambda x: x["line"])
            k = col.index(r)
            prev, nxt = (col[k - 1] if k else None), (col[k + 1] if k + 1 < len(col) else None)
            note = ("VN: … " + " ".join(w for w, _ in (prev or {}).get("vn", [])) + "  ‖  "
                    + " ".join(w for w, _ in (nxt or {}).get("vn", [])) + " …")
            label = "Accept: VN dropped this line"
        e = {**r, "base": " ".join(w for w, _ in r["ocr"]), "base_name": "kraken",
             "alt_name": "tesseract", "accept_label": label, "note": note}
        img = Image.open(LR.page_image(pdfs[r["tome"]], r["page"], cache))
        box = LR.ink_box(e, cols, img.width, img.height, 6)
        img.crop(box).save(out / "crops" / f"{i}.png")
        w = box[2] - box[0]
        frac = lambda b: None if not b else [max(0, (b[0] - box[0]) / w), min(1, (b[2] - box[0]) / w)]
        e.update(crop=[w, box[3] - box[1]], crop_box=list(box),
                 vn_x=[frac(b) for _, b in r["ocr"]],
                 ocr=[[raw, frac(b)] for raw, b in ts.get(i, {"ocr": []})["ocr"]])
        entries.append(e)
    q = {"group": "JST · lines VN dropped (top row: kraken's reading of the print)",
         "made_from": str(W / "cmp-kraken/lines.jsonl"), "seed": 0,
         "n_diff": len(entries), "n_agree": 0, "entries": entries}
    (out / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0))
    print(f"{len(entries)} cards -> {out / 'queue.json'}")


if __name__ == "__main__":
    main(*sys.argv[1:3], lines="--lines" in sys.argv[3:])
