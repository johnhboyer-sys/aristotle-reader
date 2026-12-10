import sys, crop
from PIL import Image, ImageDraw
from pathlib import Path
# args: name first:last[:pad] ...
name = sys.argv[1]; ims = []
for spec in sys.argv[2:]:
    a, b = spec.split(":")[:2]
    bx = crop.boxes([a, b]); t, pg = a.split("-")[0], int(a.split("-")[1][1:])
    im = Image.open(crop.page_img(t, pg))
    x0 = min(bx[a][0], bx[b][0]) - 40; x1 = max(bx[a][2], bx[b][2]) + 40
    c = im.crop((max(x0,0), bx[a][1]-6, min(x1, im.width), bx[b][3]+6)).convert("RGB")
    s = 900 / c.width; c = c.resize((900, int(c.height * s)))
    lab = Image.new("RGB", (900, 22), "white"); ImageDraw.Draw(lab).text((4, 4), spec, fill="red")
    ims += [lab, c]
H = sum(i.height for i in ims); out = Image.new("RGB", (900, H), "white"); y = 0
for i in ims: out.paste(i, (0, y)); y += i.height
p = crop.SCR / "crops" / f"{name}.png"; out.save(p); print(p)
