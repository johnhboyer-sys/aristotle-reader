"""Figures for the process page: the kraken alignment check (align_check.py).

    "<kraken venv>/bin/python" docs/jst/process/figures_align.py MODEL OUT_DIR

Draws from the scan and from the check itself (no hand-made values):
  align-line.png     printed lines from t2 p. 200 with VN's text under them, every letter
                     where the alignment put it, coloured by its score
  align-planted.png  a clean line, then the same line with one planted wrong letter
  align-column.png   a column of t2 p. 200 with every word tinted by its score (the overlay)
  align-broken.png   two low words that are broken type, not errors ("libro", "ut")
  align-scores.png   all 1,036,463 word scores of the full run, counted in bands
"""
import gzip, json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "docs/jst/review"))
import align_check as A  # noqa: E402

VN = ROOT / "sources/john-of-st-thomas-vetera-novis"
W = VN / "scan/work"
FONT = "/System/Library/Fonts/Supplemental/Times New Roman.ttf"
SANS = "/System/Library/Fonts/Supplemental/Arial.ttf"
INK, RED, GREEN, GREY = (30, 30, 30), (200, 30, 30), (40, 140, 70), (120, 120, 120)


def colour(p):
    if p is None:
        return GREY
    return RED if p < 0.5 else INK


def load(tome, page):
    rows = [r for r in map(json.loads, gzip.open(W / "align-lines.jsonl.gz", "rt"))
            if r["id"].startswith(f"{tome}-p{page:04d}-")]
    return {r["id"]: r for r in rows}


def page_image(tome, page):
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        im = Image.open(A.page_png(tome, page, td, VN / "scan")).convert("RGB"); im.load()
    return im


def scored(net, cfg, im, r, text=None):
    ws = [A.spell(w, r["text"]) for w in r["vn"]]
    t = text or " ".join(ws)
    return t, A.score_lines(net, cfg, im, [(r["id"], r["lbox"], t)])[0]


def strip(im, r, text, chars, label, scale=2):
    """The line's ink, and under it the text with each letter at its aligned x."""
    from PIL import Image, ImageDraw, ImageFont
    x0, y0, x1, y1 = r["lbox"]
    ink = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * scale, (y1 - y0) * scale))
    f = ImageFont.truetype(FONT, 15 * scale); fs = ImageFont.truetype(SANS, 11 * scale)
    h = ink.height + 34 * scale + 18 * scale
    wide = max(ink.width, int(fs.getlength(label)) + 8)   # the label never runs off the edge
    out = Image.new("RGB", (wide, h), "white"); out.paste(ink, (0, 0))
    d = ImageDraw.Draw(out)
    y = ink.height + 6 * scale
    for c, p, a, b in chars:
        if a is None:
            continue
        d.text(((a - x0) * scale, y), c, font=f, fill=colour(p))
    d.text((4, ink.height + 30 * scale), label, font=fs, fill=GREY)
    return out


def stack(imgs, pad=24):
    from PIL import Image
    w = max(i.width for i in imgs); h = sum(i.height for i in imgs) + pad * (len(imgs) - 1)
    out = Image.new("RGB", (w, h), "white"); y = 0
    for i in imgs:
        out.paste(i, (0, y)); y += i.height + pad
    return out


def main():
    from PIL import Image, ImageDraw, ImageFont
    from kraken.configs import RecognitionInferenceConfig
    from kraken.tasks import RecognitionTaskModel
    model, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    net = RecognitionTaskModel.load_model(model).net
    cfg = RecognitionInferenceConfig(accelerator="cpu", device=1, batch_size=1, num_threads=2,
                                     return_logits=True, return_line_image=True)
    net.prepare_for_inference(cfg)
    rows = load("t2", 200); im = page_image("t2", 200)

    # 1. John's three known VN errors on this page
    parts = []
    for i, note in (("t2-p0200-R-20", "VN: videlicet · print: scilicet"),
                    ("t2-p0200-L-18", "VN: intrinsice · print: intrinsece"),
                    ("t2-p0200-R-34", "VN: NIHILMINUS · print: NIHILOMINUS")):
        t, ch = scored(net, cfg, im, rows[i])
        low = min(p for _, p, _, _ in ch if p is not None)
        parts.append(strip(im, rows[i], t, ch, f"{i}   {note}   lowest letter score {low:.3f}"))
    stack(parts).save(out / "align-line.png")

    # 2. a clean line, then one planted wrong letter
    r = rows["t2-p0200-L-12"]
    t, ch = scored(net, cfg, im, r)
    bad = t.replace("quidditas", "quidditns")
    t2, ch2 = scored(net, cfg, im, r, bad)
    stack([strip(im, r, t, ch, "VN's text as it stands: every letter fits the ink"),
           strip(im, r, t2, ch2, "the same line with one wrong letter planted (quidditns): that letter scores 0")]
          ).save(out / "align-planted.png")

    # 3. the overlay: a column with every word tinted by its score
    col = [r for i, r in sorted(rows.items()) if "-R-" in i]
    over = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(over)
    for r in col:
        t, ch = scored(net, cfg, im, r)
        pos = 0
        for w in t.split(" "):
            cs = ch[pos:pos + len(w)]; pos += len(w) + 1
            ps = [p for _, p, _, _ in cs if p is not None]; xs = [x for _, _, a, b in cs if a is not None for x in (a, b)]
            if not ps:
                continue
            fill = (200, 30, 30, 110) if min(ps) < 0.5 else (40, 160, 80, 55)
            d.rectangle((min(xs), r["lbox"][1] + 6, max(xs), r["lbox"][3] - 6), fill=fill)
    x0 = min(r["lbox"][0] for r in col) - 10; x1 = max(r["lbox"][2] for r in col) + 10
    y0 = min(r["lbox"][1] for r in col) - 10; y1 = max(r["lbox"][3] for r in col) + 10
    Image.alpha_composite(im.convert("RGBA"), over).crop((x0, y0, x1, y1)).convert("RGB").save(out / "align-column.png")

    # 4. broken type: low on the ink, VN right
    parts = []
    r = rows["t2-p0200-R-42"]; t, ch = scored(net, cfg, im, r)
    parts.append(strip(im, r, t, ch, "t2 p. 200 R 42: \"libro\": the i lost its dot; broken type, read as intended: VN stands"))
    rows1 = load("t1", 129); im1 = page_image("t1", 129)
    r = rows1["t1-p0129-R-47"]; t, ch = scored(net, cfg, im1, r)
    parts.append(strip(im1, r, t, ch, "t1 p. 129 R 47: \"ut\": the u's left stroke failed to ink; VN stands"))
    stack(parts).save(out / "align-broken.png")

    # 5. every word score of the full run, in bands
    bands = [(0, .01), (.01, .1), (.1, .5), (.5, .9), (.9, .98), (.98, 1.01)]
    n = [0] * len(bands)
    for f in (W / "align-out/align").glob("*/t*.jsonl"):
        for l in open(f):
            for w in json.loads(l)["words"] or []:
                if w["score"] is None:
                    continue
                for k, (a, b) in enumerate(bands):
                    if a <= w["score"] < b:
                        n[k] += 1; break
    import math
    Wd, H = 900, 380; img = Image.new("RGB", (Wd, H), "white"); d = ImageDraw.Draw(img)
    fs = ImageFont.truetype(SANS, 15); top = math.log10(max(n))
    bw = (Wd - 120) // len(bands)
    for k, ((a, b), c) in enumerate(zip(bands, n)):
        hgt = int((H - 110) * (math.log10(c) / top)) if c else 0
        x = 80 + k * bw
        d.rectangle((x, H - 60 - hgt, x + bw - 20, H - 60), fill=RED if b <= .5 else (GREEN if a >= .98 else GREY))
        d.text((x, H - 80 - hgt), f"{c:,}", font=fs, fill=INK)
        d.text((x, H - 50), f"{a:g}–{min(b, 1):g}", font=fs, fill=INK)
    d.text((80, 12), f"Word scores, all {sum(n):,} words VN has on the printed body lines (log scale)", font=fs, fill=INK)
    d.text((80, H - 26), "score = the lowest letter's probability; below 0.5 the ink does not support the word", font=fs, fill=GREY)
    img.save(out / "align-scores.png")
    print("figures ->", out, n)


if __name__ == "__main__":
    main()
