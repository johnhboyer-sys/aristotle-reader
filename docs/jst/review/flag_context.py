"""A second look at flagged cards: the same card with a wide view of the page above it.

    uv run -q --with pillow python -I docs/jst/review/flag_context.py QDIR RULINGS.json OUT_DIR [--lines 4] [--scale 2]

Takes the cards of QDIR/queue.json that RULINGS.json marks "flag", and for each cuts the
column from LINES lines above to LINES lines below, enlarged SCALE times, with the words
the card doubts boxed in red (VN's word boxes on the line). Writes OUT_DIR/queue.json and
crops/ (the line crop and ID-ctx.png). Taking row 1 means the print reads so (a misprint,
kept as printed); "VN is right" means the ink is damaged and means VN's word.
"""
import argparse, json, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import line_review as LR

W = Path("sources/john-of-st-thomas-vetera-novis/scan/work")
SCAN = Path("sources/john-of-st-thomas-vetera-novis/scan")


def main():
    from PIL import Image, ImageDraw
    a = argparse.ArgumentParser(); a.add_argument("qdir"); a.add_argument("rulings"); a.add_argument("out")
    a.add_argument("--lines", type=int, default=4); a.add_argument("--scale", type=int, default=2)
    a = a.parse_args()
    q = json.load(open(Path(a.qdir) / "queue.json"))
    ruled = json.load(open(a.rulings))
    flagged = [e for e in q["entries"] if ruled.get(e["id"], {}).get("verdict") == "flag"]
    if not flagged:
        raise SystemExit(f"{a.rulings}: no flags among {len(q['entries'])} cards")
    pdfs = {f"t{p.name.split(']-')[1][0]}": p for p in SCAN.glob("*.pdf") if "]-" in p.name}
    pages = {(e["tome"], e["page"]) for e in flagged}
    lines = [json.loads(l) for l in open(W / "cmp-kraken/lines.jsonl") if (json.loads(l)["tome"], json.loads(l)["page"]) in pages]
    out = Path(a.out); (out / "crops").mkdir(parents=True, exist_ok=True)
    for e in flagged:
        col = sorted((l for l in lines if (l["tome"], l["page"], l["col"]) == (e["tome"], e["page"], e["col"])), key=lambda l: l["line"])
        near = [l for l in col if abs(l["line"] - e["line"]) <= a.lines]
        x0 = min(l["lbox"][0] for l in near) - 12; x1 = max(l["lbox"][2] for l in near) + 12
        y0 = min(l["lbox"][1] for l in near) - 8; y1 = max(l["lbox"][3] for l in near) + 8
        img = Image.open(LR.page_image(pdfs[e["tome"]], e["page"], W / "john-q/pages")).convert("RGB")
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, img.width), min(y1, img.height)
        d = ImageDraw.Draw(img)
        doubted = e["note"].split("doubts: ")[-1].split(", ") if "doubts: " in e["note"] else []
        boxed = 0
        for w, b in e["vn"]:
            if b and w.strip(".,;:") in [x.strip(".,;:") for x in doubted]:
                d.rectangle([b[0] - 3, b[1] - 3, b[2] + 3, b[3] + 3], outline=(220, 20, 40), width=2); boxed += 1
        if not boxed:
            print(f"{e['id']}: no doubted word found to box", file=sys.stderr)
        ctx = img.crop((x0, y0, x1, y1))
        ctx = ctx.resize((ctx.width * a.scale, ctx.height * a.scale), Image.LANCZOS)
        ctx.save(out / "crops" / f"{e['id']}-ctx.png")
        shutil.copy(Path(a.qdir) / "crops" / f"{e['id']}.png", out / "crops" / f"{e['id']}.png")
        e["context"] = True
        by_n = {l["line"]: l for l in col}
        txt = lambda n: " ".join(w for w, _ in by_n[n]["vn"]) if n in by_n and by_n[n]["vn"] else "(none)"
        e["above"], e["below"] = txt(e["line"] - 1), txt(e["line"] + 1)
        e["accept_label"] = "VN is right (damaged type)"
    q = dict(q, entries=flagged, n_diff=len(flagged), n_agree=0,
             group=q["group"].split(" · ink check")[0] + " · flags, a second look: row 1 if the print reads so (misprint), VN is right if the type is damaged")
    (out / "queue.json").write_text(json.dumps(q, ensure_ascii=False, indent=0))
    print(len(flagged), "flagged cards ->", out / "queue.json")


if __name__ == "__main__":
    main()
