"""Recut every card on the review pages with line_review.ink_box and rescale
each card's vn_x from the crop box it records (crop_box).  Usage, from the
worktree root:  uv run --with pillow python docs/jst/review/recrop_cards.py DIR...
(each DIR holds queue.json and crops/)."""
import glob, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import line_review as LR
from PIL import Image
K = Path("sources/john-of-st-thomas-vetera-novis/scan/work")
pdfs = {f"t{m.group(1)}": p for p in Path("sources/john-of-st-thomas-vetera-novis/scan").glob("*.pdf")
        if (m := re.search(r"\]-(\d)-", p.name))}
cols = LR.column_edges([json.loads(l) for l in open(K / "cmp-kraken/lines.jsonl")])
n = 0
for d in sys.argv[1:]:
    q = json.load(open(f"{d}/queue.json"))
    for e in q["entries"]:
        if "crop_box" not in e:
            raise SystemExit(f"{e['id']}: no crop_box; cannot rescale vn_x")
        img = Image.open(LR.page_image(pdfs[e["tome"]], e["page"], K / "john-q/pages"))
        box = LR.ink_box(e, cols, img.width, img.height, 6)
        old = e["crop_box"]
        if list(box) == old:
            continue
        img.crop(box).save(f"{d}/crops/{e['id']}.png")
        ow, w = old[2] - old[0], box[2] - box[0]
        e["vn_x"] = [None if not f else [(old[0] + f[0] * ow - box[0]) / w, (old[0] + f[1] * ow - box[0]) / w]
                     for f in e["vn_x"]]
        e["crop"], e["crop_box"] = [w, box[3] - box[1]], list(box)
        n += 1
    json.dump(q, open(f"{d}/queue.json", "w"), ensure_ascii=False)
print(n, "crops recut")
