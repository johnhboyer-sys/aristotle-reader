"""Figures for the process page's steps 11-13 (line check, unread lines, headings).

    uv run -q --with pillow python -I docs/jst/process/figures_linecheck.py OUT_DIR

  linecheck-status.png   bars: how many of tome 1's printed lines have each status
  linecheck-run.png      t1 pdf p. 713, left column, lines 13-16, with our words that sit on
                         no printed line set between lines 14 and 15 (red)
  unread-foot.png        t1 pdf p. 715, right column foot: Tesseract's boxes (blue), boxes the
                         finder found (green), boxes drawn by hand (orange)
  unread-foot-119.png    the same for t1 pdf p. 119 R (16 of its 17 boxes are by hand)
  heading-kept.png       t1 pdf p. 88, left column top: running head (grey, dropped),
                         heading (green, kept)
The counts print as the script runs; the page's text quotes them.
"""
import collections, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "docs/jst/review")); sys.path.insert(0, str(ROOT / "docs/jst/compare"))
from line_review import page_image  # noqa: E402

S = ROOT / "sources/john-of-st-thomas-vetera-novis/scan"
W = S / "work"
FONT = "/System/Library/Fonts/Supplemental/Times New Roman.ttf"
SANS = "/System/Library/Fonts/Supplemental/Arial.ttf"
SANSB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
INK, RED, GREEN, GREY = (30, 30, 30), (200, 30, 30), (30, 140, 60), (120, 120, 120)
BLUE, ORANGE = (40, 80, 200), (225, 120, 20)


def page(t, p):
    from PIL import Image
    pdf = next(f for f in S.glob("*.pdf") if re.search(rf"\]-{t[1]}-", f.name))
    return Image.open(page_image(pdf, p, W / "john-q/pages")).convert("RGB")


def lines():
    return {r["id"]: r for r in map(json.loads, open(W / "cmp-kraken/lines.jsonl"))}


def status_chart(out):
    from PIL import Image, ImageDraw, ImageFont
    c = collections.Counter(json.loads(l)["status"] for l in open(W / "line-status-t1.jsonl"))
    runs = [json.loads(l) for l in open(W / "line-status-t1-runs.jsonl")]
    order = [("same", "same", GREEN), ("punct", "punctuation only", (150, 170, 60)), ("differ", "differ", RED),
             ("heading", "heading (kept apart)", BLUE), ("empty", "no words either side", GREY)]
    k = 2; Wd, rowh, left = 760, 46, 190
    H = 30 + rowh * len(order) + 40
    im = Image.new("RGB", (Wd * k, H * k), "white"); d = ImageDraw.Draw(im)
    f, fb = ImageFont.truetype(SANS, 15 * k), ImageFont.truetype(SANSB, 15 * k)
    top = max(c.values()); bw = Wd - left - 110
    for i, (key, label, col) in enumerate(order):
        y = 20 + i * rowh
        d.text((10 * k, (y + 8) * k), label, font=f, fill=INK)
        w = max(2, c[key] / top * bw)
        d.rectangle([left * k, (y + 4) * k, (left + w) * k, (y + 34) * k], fill=col)
        d.text(((left + w + 8) * k, (y + 8) * k), f"{c[key]:,}", font=fb, fill=INK)
    d.text((10 * k, (H - 28) * k), f"{sum(c.values()):,} printed lines of tome 1; {len(runs)} runs of our words on no line",
           font=f, fill=GREY)
    im.save(out / "linecheck-status.png", optimize=True)
    print("status", dict(c), "total", sum(c.values()), "runs", len(runs))


def run_figure(out):
    from PIL import Image, ImageDraw, ImageFont
    L = lines(); runs = [json.loads(l) for l in open(W / "line-status-t1-runs.jsonl")]
    run = next(r for r in runs if r["after"] == "t1-p0713-L-14")
    ids = [f"t1-p0713-L-{n:02d}" for n in (13, 14, 15, 16)]
    im = page("t1", 713)
    bx = [L[i]["lbox"] for i in ids]
    x0, x1 = min(b[0] for b in bx) - 14, max(b[2] for b in bx) + 14
    k = 2; band = 74
    parts = []
    for i, b in enumerate(bx):
        parts.append(im.crop((x0, b[1] - 6, x1, b[3] + 6)))
    fn = ImageFont.truetype(FONT, 21 * k); fs = ImageFont.truetype(SANS, 12 * k)
    wpx = (x1 - x0) * k
    tall = sum(p.height * k for p in parts) + band * k
    fig = Image.new("RGB", (wpx, tall + 6 * k), "white"); d = ImageDraw.Draw(fig); y = 0
    for n, p in enumerate(parts):
        pp = p.resize((wpx, p.height * k), Image.LANCZOS); fig.paste(pp, (0, y))
        d.rectangle([0, y, wpx - 1, y + pp.height - 1], outline=(190, 190, 190))
        y += pp.height
        if n == 1:  # our words that sit on no printed line
            d.rectangle([0, y, wpx, y + band * k], fill=(253, 232, 235), outline=RED, width=2)
            words, lines_, cur = run["words"].split(), [], ""
            for w in words:
                t = (cur + " " + w).strip()
                if d.textlength(t, font=fn) > wpx - 24 * k: lines_.append(cur); cur = w
                else: cur = t
            lines_.append(cur)
            d.text((10 * k, y + 6 * k), "OUR TEXT HAS, ON NO PRINTED LINE:", font=fs, fill=RED)
            for j, t in enumerate(lines_):
                d.text((10 * k, y + 24 * k + j * 25 * k), t, font=fn, fill=RED)
            y += band * k
    fig = fig.crop((0, 0, wpx, y + 2))
    fig.quantize(96).save(out / "linecheck-run.png", optimize=True)
    print("run", run["n"], "words after", run["after"], fig.size)


def unread_figure(out, p, name):
    from PIL import Image, ImageDraw
    L = lines(); hand = json.load(open(ROOT / "docs/jst/sweeps/hand-boxes.json"))
    hb = {tuple(h["box"]) for h in hand if h["tome"] == "t1" and h["page"] == p and h["col"] == "R"}
    recs = [r for i, r in L.items() if i.startswith(f"t1-p{p:04d}-R-")]
    tess = [r for r in recs if r.get("kind") != "unread"]
    unr = [r for r in recs if r.get("kind") == "unread"]
    im = page("t1", p)
    allb = [r["lbox"] for r in unr]
    x0 = min(r["lbox"][0] for r in recs) - 16; x1 = max(r["lbox"][2] for r in recs) + 16
    y0 = max(tess[-1]["lbox"][1] - 70, 0); y1 = max(b[3] for b in allb) + 20
    k = 1 if p == 119 else 2
    fig = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS)
    d = ImageDraw.Draw(fig, "RGBA"); nh = nf = 0
    for r in tess:
        b = r["lbox"]
        if b[3] < y0: continue
        d.rectangle([(b[0] - x0) * k, (b[1] - y0) * k, (b[2] - x0) * k, (b[3] - y0) * k], outline=BLUE + (255,), width=2)
    for r in unr:
        b = r["lbox"]; ish = tuple(b) in hb; nh += ish; nf += not ish
        c = ORANGE if ish else GREEN
        d.rectangle([(b[0] - x0) * k, (b[1] - y0) * k, (b[2] - x0) * k, (b[3] - y0) * k], outline=c + (255,), width=3, fill=c + (40,))
    fig.quantize(96).save(out / name, optimize=True)
    print(name, fig.size, "tess shown", sum(1 for r in tess if r["lbox"][3] >= y0), "found", nf, "hand", nh)


def heading_figure(out, p=88, side="L"):
    from PIL import Image, ImageDraw
    import compare_vn_ocr as C
    d0 = W / "out/t1"; gx = next(r["gutter"] for r in json.load(open(d0 / "split.json")) if r["page"] == p)
    rec = next(r for r in json.load(open(d0 / "split.json")) if r["page"] == p)
    h = rec["h"]
    cols = {s: C.parse_hocr(d0 / f"p{p:04d}-{s}.hocr") for s in ("L", "R")}
    heads, bodies, running, lh = C.page_heads(cols, h, rec["w"])
    off = gx if side == "R" else 0
    every = [ln for s in cols for ln in cols[s]]
    kept = {id(ln) for s in heads for _, ln in heads[s]}
    body0 = {id(b[0]) for b in bodies.values() if b}
    drop = [(s, ln) for s in cols for ln in cols[s] if id(ln) not in kept and id(ln) not in {id(x) for b in bodies.values() for x in b}
            and ln["bbox"][1] < 0.2 * h]
    im = page("t1", p)
    shown = [(s, ln, GREY) for s, ln in drop] + [(s, ln, GREEN) for s in heads for _, ln in heads[s]]
    x0 = 60; x1 = im.width - 60
    ymax = max(ln["bbox"][3] for _, ln, _ in shown) + 30 + 3 * 34
    y0 = max(min(ln["bbox"][1] for _, ln, _ in shown) - 24, 0)
    k = 1 if p == 119 else 2
    fig = im.crop((x0, y0, x1, ymax)).convert("RGB"); d = ImageDraw.Draw(fig, "RGBA")
    for s, ln, c in shown:
        b = ln["bbox"]; o = gx if s == "R" else 0
        d.rectangle([b[0] + o - x0, b[1] - y0, b[2] + o - x0, b[3] - y0], outline=c + (255,), width=3, fill=c + (45,))
    fig.quantize(96).save(out / "heading-kept.png", optimize=True)
    print("heading", fig.size, "dropped", len(drop), "kept", sum(len(v) for v in heads.values()), "running", running)


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    status_chart(out); run_figure(out)
    unread_figure(out, 715, "unread-foot.png"); unread_figure(out, 119, "unread-foot-119.png")
    heading_figure(out)


if __name__ == "__main__":
    main()
