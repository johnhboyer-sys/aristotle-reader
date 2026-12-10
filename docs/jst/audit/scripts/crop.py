import sys, json, subprocess, glob
from pathlib import Path
from PIL import Image
SCR = Path("/private/tmp/claude-501/-Users-johnboyer-Developer-aristotle-reader/7651045c-d82a-4913-b41f-600727ddb95d/scratchpad/audit")
SCAN = Path("/Users/johnboyer/Developer/aristotle-reader/.claude/worktrees/jst-vn/sources/john-of-st-thomas-vetera-novis/scan")
PDF = {"t1": "Poinsot[1631-32]-1-ArtisLogicae.pdf", "t2": "Poinsot[1632-34]-2-PhilosophiaeNaturalis_PrimaTertia.pdf", "t3": "Poinsot[1634-35]-3-PhilosophiaeNaturalis_Quarta.pdf"}
def page_img(tome, page):
    d = SCR / "pages"; d.mkdir(exist_ok=True)
    pre = d / f"{tome}-p{page:04d}"
    got = sorted(glob.glob(str(pre) + "-*.png"))
    if not got:
        subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", str(SCAN / PDF[tome]), str(pre)], check=True)
        got = sorted(glob.glob(str(pre) + "-*.png"))
    return got[0]
def boxes(ids):
    want = set(ids); out = {}
    with open(SCAN / "work/cmp-kraken/lines.jsonl") as f:
        for l in f:
            if any(i in l[:40] for i in want):
                r = json.loads(l)
                if r["id"] in want: out[r["id"]] = r["lbox"]
    return out
if __name__ == "__main__":
    first, last, name = sys.argv[1], sys.argv[2], sys.argv[3]
    pad = int(sys.argv[4]) if len(sys.argv) > 4 else 50
    b = boxes([first, last])
    tome, pg = first.split("-")[0], int(first.split("-")[1][1:])
    im = Image.open(page_img(tome, pg))
    x0 = min(b[first][0], b[last][0]) - 30; x1 = max(b[first][2], b[last][2]) + 30
    y0 = b[first][1] - pad; y1 = b[last][3] + pad
    c = im.crop((max(x0,0), max(y0,0), min(x1, im.width), min(y1, im.height)))
    if c.width < 900: c = c.resize((c.width*2, c.height*2))
    out = SCR / "crops"; out.mkdir(exist_ok=True)
    c.save(out / f"{name}.png"); print(out / f"{name}.png", im.size, b)
